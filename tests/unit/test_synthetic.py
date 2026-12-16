import pytest
from air_quality.collector.synthetic import generate


def test_reproducible_and_isolated():
    events = list(generate(100, 10, 42, .1, .2))
    assert events == list(generate(100, 10, 42, .1, .2))
    assert len({e['event_id'] for e in events}) < 100
    assert all(e['ingest_mode'] == 'benchmark' and e['job_id'].startswith('synthetic-') for e in events)
    with pytest.raises(ValueError):
        list(generate(10, 5, 42, rehearsal=True))
