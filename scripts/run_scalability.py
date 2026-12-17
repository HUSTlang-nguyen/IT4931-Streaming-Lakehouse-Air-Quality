"""Run sequential cold Spark trials and sample only their own container resources."""
import json
from pathlib import Path
import subprocess
import time
from uuid import uuid4

from air_quality.operations import compose_args, ROOT


def trial(records: int, partitions: int, cores: int) -> dict:
    name = 'air-quality-bench-' + uuid4().hex[:10]
    command = compose_args(ROOT / '.env', 'run', '--rm', '--no-deps', '--name', name, 'spark',
                           'python', '-m', 'air_quality.observability.scalability', '--records', str(records),
                           '--partitions', str(partitions), '--cores', str(cores), '--sensors', '100')
    samples = []
    log = ROOT / 'artifacts/local' / (name + '.log')
    with log.open('w') as output:
        proc = subprocess.Popen(command, cwd=ROOT, stdout=output, stderr=subprocess.STDOUT)
        while proc.poll() is None:
            time.sleep(1)
            sample = subprocess.run(['docker', 'stats', '--no-stream', '--format',
                                     '{{.CPUPerc}} {{.MemUsage}}', name], text=True, capture_output=True)
            if sample.returncode == 0 and sample.stdout.strip():
                samples.append(sample.stdout.strip())
    if proc.returncode:
        raise RuntimeError(f'Failed trial, see {log}')
    report = json.loads(log.read_text().strip().splitlines()[-1])
    report['container_samples'] = samples
    return report


if __name__ == '__main__':
    results = []
    (ROOT / 'artifacts/local').mkdir(parents=True, exist_ok=True)
    for config in [(1000, 1, 1), (10000, 1, 1), (10000, 2, 1), (10000, 1, 2), (10000, 2, 2),
                   (50000, 2, 2), (50000, 4, 2)]:
        results.append(trial(*config))
        print(config, results[-1]['drain_per_second'], flush=True)
        (ROOT / 'artifacts/local/trials.json').write_text(json.dumps(results, indent=2))
