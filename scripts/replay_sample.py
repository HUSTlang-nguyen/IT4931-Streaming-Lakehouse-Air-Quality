"""Rehearse the real Collector replay path using four attributed OpenAQ samples."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from air_quality.collector.publisher import KafkaPublisher
from air_quality.collector.service import replay_archives
from air_quality.config.settings import KNOWN_SENSORS
from air_quality.contracts.events import make_event, utc_datetime
from air_quality.operations import ROOT, run_spark_job


def main() -> None:
    run = uuid4().hex[:10]
    topic, namespace = 'air-quality.replay.sample.' + run, 'replay_sample_' + run
    events = []
    for sample in json.loads((ROOT / 'tests/fixtures/openaq-hourly-sample.json').read_text())['samples']:
        sensor = next(s for s in KNOWN_SENSORS if s.sensor_id == sample['sensor_id'])
        raw = sample['row']
        period = raw['period']
        events.append(make_event(sensor, 'hours', raw, {'provider': sample['provider']}, 'public-sample',
                                 1, 0, utc_datetime(sample['captured_at']), 'backfill',
                                 utc_datetime(period['datetimeFrom']['utc']), utc_datetime(period['datetimeTo']['utc'])))
    with TemporaryDirectory() as folder:
        archive = Path(folder) / 'sample'
        archive.mkdir()
        (archive / 'page-1.json').write_text(json.dumps({'events': events}))
        count = replay_archives(Path(folder), KafkaPublisher('localhost:19092', topic))
    print(json.dumps(dict(namespace=namespace, topic=topic, acknowledged=count)), flush=True)
    run_spark_job(ROOT / '.env', 'ingest', ['--namespace', namespace, '--topic', topic, '--checkpoint',
                                            'checkpoints/spark/' + namespace])


if __name__ == '__main__':
    main()
