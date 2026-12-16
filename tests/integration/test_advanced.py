"""Verify physical strategies and hourly analytics on a bounded synthetic grid."""
from datetime import datetime, timedelta
from pathlib import Path
import json
import time
import os
import httpx
from uuid import uuid4

import pytest
pytest.importorskip('pyspark')
from pyspark import StorageLevel
from pyspark.sql import functions as F

from air_quality.config.settings import SENSORS
from air_quality.processing.advanced import comparison, join_studies, missing_streaks, coverage_labels
from air_quality.processing.session import spark_session, ensure_bucket

pytestmark = pytest.mark.integration


def test_analytics():
    spark = spark_session('advanced-proof')
    try:
        start = datetime(2026, 1, 1)
        rows = [(s.sensor_id, s.station_name, s.parameter, start + timedelta(hours=h), float(h), True)
                for s, hours in zip(SENSORS, [range(6), [0, 2, 3, 4, 5], [0, 4, 5], []]) for h in hours]
        hourly = spark.createDataFrame(rows, 'sensor_id int,station_name string,parameter_name string,'
                                        'period_end timestamp,value double,has_data boolean')
        gaps = missing_streaks(hourly, start, start + timedelta(hours=5)).collect()
        lengths = {row.sensor_id: row.longest_missing_hours for row in gaps}
        assert [lengths[s.sensor_id] for s in SENSORS] == [0, 1, 3, 6]
        internal = {r.sensor_id: r.internal_gap_hours for r in coverage_labels(hourly).collect()}
        assert [internal[s.sensor_id] for s in SENSORS[:3]] == [0, 1, 3]
        wide, long = comparison(hourly)
        assert wide.count() == 11
        assert long.filter('value is not null').exceptAll(hourly.select(*long.columns)).count() == 0
        assert long.filter('value is not null').count() == len(rows)
        plans = {}
        for df, strategy in zip(join_studies(hourly), ['BroadcastHashJoin', 'SortMergeJoin']):
            result = df.collect()
            assert len(result) == (14 if strategy == 'BroadcastHashJoin' else 9)
            plan = spark._jvm.PythonSQLUtils.explainString(df._jdf.queryExecution(), 'formatted')
            assert strategy in plan.split('== Initial Plan ==')[0]
            plans[strategy] = plan
        timings = {}
        for level in [None, StorageLevel.MEMORY_ONLY, StorageLevel.MEMORY_AND_DISK, StorageLevel.DISK_ONLY]:
            frame = spark.range(50000).selectExpr('id % 4 AS sensor', 'sqrt(id) AS value')
            if level:
                frame.persist(level)
            elapsed = []
            try:
                for _ in range(4):
                    before = time.perf_counter()
                    assert len(frame.groupBy('sensor').sum('value').collect()) == 4
                    elapsed.append(time.perf_counter() - before)
                timings[str(level)] = elapsed
            finally:
                frame.unpersist(blocking=True)
        Path('artifacts/local/advanced.json').write_text(json.dumps(dict(plans=plans, gaps=lengths, timings=timings)))
    finally:
        spark.stop()


def test_bucket_and_restore():
    ensure_bucket()
    spark = spark_session('isolated-storage')
    try:
        ns = 'lake.experiment_' + uuid4().hex[:10]
        spark.sql(f'CREATE NAMESPACE {ns}')
        frame = spark.range(1000).selectExpr('cast(id % 4 as int) sensor_id', 'id',
                                             "timestamp '2026-01-01' + id * INTERVAL 1 HOUR period_end")
        report = {'namespace': ns}
        for name, extra in [('monthly', []), ('bucketed', [F.bucket(4, 'sensor_id')])]:
            table = ns + '.' + name
            frame.writeTo(table).using('iceberg').partitionedBy(F.months('period_end'), *extra).create()
            ddl = spark.sql('SHOW CREATE TABLE ' + table).first()[0]
            url = os.environ['ICEBERG_CATALOG_URI'] + '/v1/namespaces/' + ns.split('.')[1] + '/tables/' + name
            response = httpx.get(url, timeout=15)
            response.raise_for_status()
            metadata = response.json()['metadata']
            spec = next(s for s in metadata['partition-specs'] if s['spec-id'] == metadata['default-spec-id'])
            schema = next(s for s in metadata['schemas'] if s['schema-id'] == metadata['current-schema-id'])
            fields = {f['id']: f['name'] for f in schema['fields']}
            transforms = {fields[f['source-id']]: f['transform'] for f in spec['fields']}
            expected = {'period_end': 'month'}
            if extra:
                expected['sensor_id'] = 'bucket[4]'
            assert transforms == expected
            files = spark.table(table + '.files')
            report[name] = dict(ddl=ddl, transforms=transforms, files=files.count(), bytes=files.agg(F.sum('file_size_in_bytes')).first()[0],
                                partitions=[str(r.partition) for r in files.select('partition').distinct().collect()],
                                selected=spark.table(table).filter('sensor_id=1').select('_file').distinct().count())
            assert spark.table(table).exceptAll(frame).count() == frame.exceptAll(spark.table(table)).count() == 0
        source = ns + '.bucketed'
        snapshot = spark.table(source + '.snapshots').first().snapshot_id
        original = spark.read.option('snapshot-id', str(snapshot)).table(source)
        original.writeTo(ns + '.backup').using('iceberg').create()
        spark.table(ns + '.backup').writeTo(ns + '.restored').using('iceberg').create()
        restored = spark.table(ns + '.restored')
        assert restored.dtypes == original.dtypes and restored.count() == 1000
        assert original.exceptAll(restored).count() == restored.exceptAll(original).count() == 0
        report.update(snapshot=snapshot, restored=1000, differences=0)
        Path('artifacts/local/storage.json').write_text(json.dumps(report))
    finally:
        spark.stop()
