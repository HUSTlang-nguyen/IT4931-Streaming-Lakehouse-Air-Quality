"""Drive event time with separate files and inspect real Spark state and Redis."""
import json
from uuid import uuid4

import pytest

pytest.importorskip('pyspark')
import redis
from air_quality.processing.session import spark_session
from air_quality.processing.streaming_agg import start_serving, windows
from air_quality.serving.redis_sink import publish
from test_lakehouse import event

pytestmark = pytest.mark.integration


def test_streaming_state(tmp_path):
    spark = spark_session('window-proof')
    client = redis.Redis(host='redis', decode_responses=True)
    ns = 'replay_' + uuid4().hex[:10]
    src = tmp_path / 'input'
    src.mkdir()
    root = tmp_path / 'serving'
    stream = spark.readStream.schema('value string,topic string,partition int,offset long').json(str(src))
    queries = start_serving(stream, ns, root, True, '1 second')
    evidence = []

    def feed(rows):
        index = len(evidence)
        (src / f'{index}.json').write_text('\n'.join(json.dumps(dict(value=json.dumps(row),
            topic='air-quality.replay.test', partition=0, offset=i)) for i, row in enumerate(rows)))
        for query in queries:
            query.processAllAvailable()
        evidence.append([q.lastProgress for q in queries])

    try:
        feed([event(10, 10), event(10, 10), event(11, 20)])
        feed([event(14, 40)])
        feed([event(15, 50)])
        assert any(p.get('eventTime', {}).get('watermark', '') >= '2026-01-01T12'
                   for p in queries[0].recentProgress)
        feed([event(13, 30), event(7, 999)])
        feed([event(13, 35, 1), event(13, 30)])
        keys = list(client.scan_iter(f'aq:v1:{ns}:*'))
        key = next(k for k in keys if k.endswith('T10:00:00+00:00'))
        saved = client.hgetall(key)
        assert int(saved['valid_hours']) == 5 and float(saved['avg_value']) == 31
        assert all('T02:00:00' not in k for k in keys)
        assert 0 < client.ttl(key) <= 172800
        assert any(s['numRowsDroppedByWatermark'] for p in queries[0].recentProgress
                   for s in p.get('stateOperators', []))
        state = [q.recentProgress for q in queries]
        for q in queries:
            q.stop()
        staged = spark.read.parquet(str(root / 'events'))
        assert staged.count() == 6
        publish(windows(staged), int(saved['batch_id']), ns, saved['generation'])
        assert client.hgetall(key) == saved
        queries = start_serving(stream, ns, root, False)
        queries[-1].awaitTermination()
        assert client.hgetall(key) == saved
        closed = []
        def collect(df, bid):
            closed.extend(r.asDict() for r in df.collect())
        source = spark.readStream.schema(staged.schema).option('maxFilesPerTrigger', 1).parquet(str(root / 'events'))
        (windows(source).writeStream.outputMode('append').foreachBatch(collect)
         .option('checkpointLocation', str(tmp_path / 'append')).trigger(availableNow=True).start().awaitTermination())
        assert closed and all(r['window_end'].hour <= 12 for r in closed)
        from pathlib import Path
        Path('artifacts/local/stream-proof.json').write_text(json.dumps(
            dict(key=key, value=saved, ttl=client.ttl(key), append_rows=len(closed), progress=state)))
    finally:
        for q in queries:
            if q.isActive:
                q.stop()
        spark.stop()


def test_quality_and_expiry_guards(monkeypatch):
    from test_lakehouse import frame
    from air_quality.processing.transforms import normalize
    spark = spark_session('correction-proof')
    ns = 'replay_' + uuid4().hex[:10]
    client = redis.Redis(host='redis', decode_responses=True)
    try:
        events = [event(8, 10), event(8, None, 1), event(9, 20), event(9, 20, 2)]
        summary = windows(normalize(frame(spark, events)))
        row = summary.filter("window_start=timestamp '2026-01-01 08:00:00'").first()
        assert row.valid_hours == 1 and row.avg_value == 20
        publish(summary, 3, ns, 'original')
        key = next(k for k in client.scan_iter(f'aq:v1:{ns}:*') if k.endswith('T08:00:00+00:00'))
        saved = client.hgetall(key)
        old = windows(normalize(frame(spark, [event(8, 999)])))
        publish(old, 2, ns, 'original')
        assert client.hgetall(key) == saved
        with pytest.raises(redis.ResponseError, match='generation conflict'):
            publish(old, 4, ns, 'other')
        monkeypatch.setenv('REDIS_HOST', '127.0.0.1')
        with pytest.raises(redis.ConnectionError):
            publish(old, 4, ns, 'original')
        assert client.hgetall(key) == saved
    finally:
        spark.stop()
