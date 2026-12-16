from datetime import datetime

from air_quality.observability.streaming_metrics import metric
from air_quality.serving.redis_sink import snapshot


def test_snapshot_isolated_and_stable():
    row = dict(location_id=1, sensor_id=2, parameter_name='pm25', series_kind='hours',
               unit='µg/m³', window_start=datetime(2026, 1, 1), avg_value=None)
    key, fields = snapshot('live', row)
    assert fields['avg_value'] == '' and fields['window_start'].endswith('+00:00')
    assert key != snapshot('replay', row)[0]
    assert key != snapshot('live', {**row, 'unit': 'ppm'})[0]
    assert key == snapshot('live', {**row, 'avg_value': 2})[0]


def test_progress_never_invents_lag():
    p = dict(id='q', runId='r', name='history', batchId=3, timestamp='t', numInputRows=5,
             inputRowsPerSecond=1, processedRowsPerSecond=2, stateOperators=[{'numRowsTotal': 6}])
    assert metric(p, 'live')[-1] is None
    p['sources'] = [dict(description='Kafka', latestOffset={'t': {'0': 8}}, endOffset={'t': {'0': 6}})]
    assert metric(p, 'live')[-5:] == (6, 0, 0, 0, 2)
