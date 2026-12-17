"""Opt-in end-to-end check for a fully populated four-sensor synthetic rehearsal."""
import json
import os
from pathlib import Path

import pytest

pytest.importorskip('pyspark')
import redis
from pyspark.sql import functions as F

from air_quality.processing.session import spark_session
from air_quality.processing.tables import namespace_name

pytestmark = pytest.mark.integration


@pytest.mark.skipif(not os.getenv('AQ_REHEARSAL'), reason='Requires an explicit synthetic replay namespace')
def test_reconcile():
    ns = namespace_name(os.environ['AQ_REHEARSAL'])
    assert ns.startswith('replay_')
    expected = int(os.environ.get('AQ_RECORDS', '1200'))
    spark = spark_session('reconcile-' + ns)
    client = redis.Redis(host='redis', decode_responses=True)
    try:
        def table(name):
            return spark.table(f'lake.{ns}.{name}')
        counts = {name: table(name).count() for name in ('bronze', 'silver', 'hourly', 'daily', 'ops_metrics')}
        assert counts['bronze'] == counts['silver'] == counts['hourly'] == expected
        assert table('bronze').select('event_id').distinct().count() == expected
        assert table('silver').select('sensor_id', 'period_end').distinct().count() == expected
        assert table('hourly').filter('not has_data').count() == 0
        metrics = [r.asDict() for r in table('ops_metrics').collect()]
        assert {r['query_name'] for r in metrics} >= {'history_' + ns, 'dedup_' + ns, 'windows_' + ns}
        keys = set(client.scan_iter(f'aq:v1:{ns}:window:*'))
        # Independent mean over Gold for full, aligned six-hour windows.
        gold = table('hourly').groupBy('sensor_id', F.window('period_end', '6 hours', '1 hour')).agg(
            F.avg('value').alias('mean'), F.count('value').alias('hours'))
        reference = {(str(r.sensor_id), r.window.start.isoformat() + '+00:00'): (r.mean, r.hours)
                     for r in gold.collect()}
        assert len(reference) == len(keys)
        pipe = client.pipeline(transaction=False)
        for key in keys:
            pipe.hgetall(key)
        for row in pipe.execute():
            mean, hours = reference.pop((row['sensor_id'], row['window_start']))
            assert int(row['valid_hours']) == hours and float(row['avg_value']) == pytest.approx(mean)
        assert not reference
        Path(f'artifacts/local/reconcile-{ns}.json').write_text(json.dumps(
            dict(namespace=ns, counts=counts, windows=len(keys), mismatches=0, metrics=metrics), indent=2))
    finally:
        spark.stop()
