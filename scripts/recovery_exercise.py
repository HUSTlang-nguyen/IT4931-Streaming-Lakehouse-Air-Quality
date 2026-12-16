"""Inject faults only into a fresh, port-free test project with private volumes."""
from pathlib import Path
import json
import subprocess
import time
from uuid import uuid4

from air_quality.operations import ROOT

PROJECT = 'air-quality-recovery-' + uuid4().hex[:10]
BASE = ['docker', 'compose', '--project-name', PROJECT, '--env-file', '.env', '-f', 'infra/compose.yaml',
        '-f', 'infra/compose.recovery.yaml', '--profile', 'pipeline']


def dc(*args: str, check: bool = True) -> str:
    result = subprocess.run([*BASE, *args], capture_output=True, text=True, cwd=ROOT, timeout=250)
    if check and result.returncode:
        raise RuntimeError(f'{args[0]} failed: {result.stderr[-500:]}')
    return result.stdout.strip()


def send(batch: int) -> None:
    # Use a new job identity for the same four business keys.
    code = f"""from air_quality.collector.synthetic import generate
from air_quality.collector.publisher import KafkaPublisher
events = list(generate(4, 4, {batch}, rehearsal=True))
assert KafkaPublisher('kafka:9092','air-quality.replay.fault').publish(events) == 4"""
    dc('run', '--rm', '--no-deps', 'spark', 'python', '-c', code)


def wait_batch(batch: int) -> None:
    deadline = time.monotonic() + 160
    while time.monotonic() < deadline:
        if 'processor' not in dc('ps', '--services', '--status', 'running').splitlines():
            dc('start', 'processor')
        if dc('exec', '-T', 'processor', 'python', '-c',
              f"from pathlib import Path; print(Path('checkpoints/spark/replay_fault/commits/{batch}').exists())",
              check=False) == 'True':
            return
        time.sleep(2)
    raise TimeoutError(f'{PROJECT}: batch {batch} was not committed')


def exercise() -> None:
    report = {'project': PROJECT, 'seconds_until_next_commit': {}}
    output = ROOT / 'artifacts/local' / (PROJECT + '.json')
    output.parent.mkdir(exist_ok=True, parents=True)
    output.write_text(json.dumps(report))
    try:
        dc('up', '--no-build', '--wait', '-d', 'kafka', 'catalog', 'redis')
        send(0)
        dc('up', '--no-build', '-d', '--no-deps', 'processor')
        wait_batch(0)
        for batch, service in enumerate(['processor', 'kafka', 'minio'], start=1):
            start = time.monotonic()
            dc('kill', '-s', 'SIGKILL', service)
            dc('start', service)
            send(batch)
            wait_batch(batch)
            report['seconds_until_next_commit'][service] = time.monotonic() - start
            output.write_text(json.dumps(report, indent=2))
        dc('stop', 'processor')
        code = """from air_quality.processing.session import spark_session
from air_quality.collector.synthetic import generate
s = spark_session('recovery-check')
bronze = s.table('lake.replay_fault.bronze').select('event_id').collect()
expected = {row['event_id'] for i in range(4) for row in generate(4, 4, i, rehearsal=True)}
assert len(bronze) == 16 and {r.event_id for r in bronze} == expected
silver = s.table('lake.replay_fault.silver')
assert silver.count() == silver.select('sensor_id','period_end').distinct().count() == 4
assert s.table('lake.replay_fault.hourly').filter('has_data').count() == 4
s.stop()"""
        dc('run', '--rm', '--no-deps', 'spark', 'python', '-c', code)
        report.update(bronze=16, missing=0, duplicate_ids=0, silver=4, valid_hours=4)
        output.write_text(json.dumps(report, indent=2))
    finally:
        dc('stop', check=False)


if __name__ == '__main__':
    exercise()
