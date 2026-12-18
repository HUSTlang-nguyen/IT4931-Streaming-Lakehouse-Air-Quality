"""The operational panel must have a schema even on backtest-only replays."""
import pytest

from air_quality import dashboard
from air_quality.config.settings import LEGACY_SENSORS, SENSORS
from air_quality.dashboard import dashboard_spec, form_data


def test_operational_panel_filters_after_schema_discovery():
    spec = dashboard_spec()
    sql = spec['datasets']['operational_forecasts']['sql']
    assert 'forecast_actual' in sql and "mode='operational'" not in sql
    chart = next(c for c in spec['charts'] if c['dataset'] == 'operational_forecasts')
    form = form_data({**chart, 'replay': True}, 6)
    rule, = form['adhoc_filters']
    assert (rule['subject'], rule['operator'], rule['comparator']) == ('mode', '==', 'operational')
    assert form['time_range'] == 'No filter'


def test_live_filters_active_registry_without_relabelling_legacy_replays():
    assert {s.sensor_id for s in SENSORS} == {7772032, 7772048, 13502151, 13502153}
    assert {s.station_name for s in LEGACY_SENSORS} == {'ĐHBK'}
    for source in dashboard_spec()['datasets'].values():
        assert '7772032' in source['sql'] and '13502154' not in source['sql']
    assert '13502154' in dashboard_spec(active_only=False)['datasets']['hourly_local']['sql']


class RetirementClient:
    """Chỉ mô phỏng dashboard được phép bỏ; ghi nhận xóa để kiểm thứ tự an toàn."""

    def __init__(self):
        self.retired = {'id': 2, 'slug': 'hanoi-environmental-intelligence-live',
                        'dashboard_title': 'Hanoi Air Quality — Environmental Intelligence — live'}
        self.deleted = []

    def find(self, *_):
        return self.retired

    def request(self, method, path):
        assert method == 'DELETE'
        self.deleted.append(path)
        self.retired = None


def test_retirement_requires_exact_target_and_successful_backup(monkeypatch, tmp_path):
    client = RetirementClient()
    with pytest.raises(ValueError, match='không khớp'):
        dashboard.retire_intelligence(client, 2, tmp_path)
    title = client.retired['dashboard_title']
    client.retired['dashboard_title'] = 'Dashboard do người dùng đổi tên'
    with pytest.raises(ValueError, match='không khớp'):
        dashboard.retire_intelligence(client, 1, tmp_path)
    client.retired['dashboard_title'] = title
    monkeypatch.setattr(dashboard, 'export_native', lambda *_: [])
    with pytest.raises(ValueError, match='Chưa có backup'):
        dashboard.retire_intelligence(client, 1, tmp_path)
    assert not client.deleted

    def backup(_client, identifier, destination):
        assert identifier == 2
        destination.parent.mkdir(parents=True)
        (destination.parent / 'dashboard-native.zip').write_bytes(b'fixture export')
        return ['dashboard.yaml']

    monkeypatch.setattr(dashboard, 'export_native', backup)
    result = dashboard.retire_intelligence(client, 1, tmp_path)
    assert result['dashboard_id'] == 2 and client.deleted == ['/api/v1/dashboard/2']
    assert dashboard.retire_intelligence(client, 1, tmp_path) is None
