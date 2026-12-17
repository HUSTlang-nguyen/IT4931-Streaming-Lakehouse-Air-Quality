"""Seeded hourly events for isolated Kafka benchmarks and replay rehearsals."""
import random
from datetime import datetime, timedelta, timezone
from typing import Iterator

from air_quality.config.settings import Sensor, SENSORS
from air_quality.contracts.events import make_event, iso_utc


def generate(records: int, sensors: int, seed: int, duplicates: float = 0,
             late: float = 0, *, rehearsal: bool = False) -> Iterator[dict]:
    """Duplicates repeat the preceding envelope. Late records shift event time by five hours."""
    if not 1 <= records <= 100000 or not 1 <= sensors <= 10000 or not (0 <= duplicates <= 1 and 0 <= late <= 1):
        raise ValueError('Invalid benchmark bounds')
    if rehearsal and sensors != len(SENSORS):
        raise ValueError('Replay rehearsal requires the four registered sensors')
    rng = random.Random(seed)
    base = datetime(2026, 1, 1, tzinfo=timezone.utc)
    previous = None
    for index in range(records):
        if previous and rng.random() < duplicates:
            yield previous
            continue
        i = index % sensors
        sensor = SENSORS[i] if rehearsal else Sensor(9000000 + i, 8000000 + i, 'pm25', f'virtual-{i}')
        issued = base + timedelta(hours=index // sensors)
        end = issued - timedelta(hours=5 if rng.random() < late else 0)
        start = end - timedelta(hours=1)
        raw = {'value': round(rng.uniform(5, 65), 3), 'parameter': {'name': sensor.parameter, 'units': 'µg/m³'},
               'period': {'interval': '01:00:00', 'datetimeFrom': {'utc': iso_utc(start)},
                          'datetimeTo': {'utc': iso_utc(end)}}, 'flagInfo': {'hasFlags': False}}
        previous = make_event(sensor, 'hours', raw, {'provider': {'name': 'synthetic'}},
                              f'synthetic-{seed}', 1, index, issued, 'replay' if rehearsal else 'benchmark', start, end)
        yield previous
