"""Kiểm khả năng tái lập layout mà không cần Docker, Superset hoặc cache ID Mac."""
import copy
import json
from typing import Any

import pytest

from air_quality import cli, intelligence


class NamespaceReader:
    """Fixture metadata: thiếu ML/telemetry hoặc có một lần train mới tùy case."""

    def __init__(self, namespace: str, *, full: bool = False, empty: bool = False):
        self.namespace, self.full, self.empty = namespace, full, empty
        self.queries: list[str] = []

    def __call__(self, sql: str) -> dict[str, Any]:
        self.queries.append(sql)
        if sql == 'SHOW SCHEMAS FROM iceberg':
            rows = [[self.namespace]]
        elif sql.startswith('SHOW TABLES'):
            rows = [[name] for name in (['hourly', 'forecast_actual', 'model_metrics', 'ops_metrics'] if self.full else ['hourly'])]
        elif sql.startswith('SELECT min(period_end)'):
            rows = [[None, None, 0, 0]] if self.empty else [['2026-12-01 00:00:00', '2026-12-04 23:00:00', 384, 380]]
        elif sql.startswith('SELECT station_name,count(DISTINCT sensor_id)'):
            rows = [['ĐHBK', 2, 2, 192, 188, '2026-12-04 23:00:00'],
                    ['Công viên Nhân Chính', 2, 2, 192, 192, '2026-12-04 23:00:00']]
        elif sql.startswith('SELECT model_version'):
            rows = [["rf-new-model"]]
        elif sql.startswith('SELECT min(target_time)'):
            rows = [['2026-12-04 00:00:00', '2026-12-04 23:00:00', 48]]
        elif 'max(input_rows_per_second)' in sql:
            rows = [[12.5, None]]
        elif "mode='operational'" in sql:
            rows = [[0]]
        elif '.model_metrics' in sql:
            rows = [[4]]
        else:
            raise AssertionError(f'Query ngoài hợp đồng fixture: {sql}')
        return {'data': rows}


class MemorySuperset:
    """Mô phỏng API lưu object; client mới không cung cấp bất kỳ local state nào."""

    def __init__(self):
        self.objects: dict[str, dict[int, dict[str, Any]]] = {
            kind: {} for kind in ('database', 'dataset', 'dashboard', 'chart')}

    def find(self, resource: str, field: str, value: str) -> dict[str, Any] | None:
        return next((dict(row) for row in self.objects[resource].values() if row.get(field) == value), None)

    def request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        parts = path.strip('/').split('/')
        resource = parts[2]
        identifier = int(parts[3]) if len(parts) > 3 else None
        if parts[-1] == 'refresh':
            return {}
        payload = copy.deepcopy(kwargs.get('json', {}))
        if method == 'POST':
            identifier = len(self.objects[resource]) + 1
            self.objects[resource][identifier] = {'id': identifier, **payload}
            return {'id': identifier}
        stored = self.objects[resource][identifier]
        if method == 'PUT':
            stored.update(payload)
            return {}
        if method == 'GET':
            result = copy.deepcopy(stored)
            if resource == 'dataset':
                result['database'] = {'id': result['database']}
            if resource == 'chart':
                result['dashboards'] = [{'id': n} for n in result['dashboards']]
            return {'result': result}
        raise AssertionError(method)


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(intelligence, 'chart_uuids', lambda _client, ids: {i: f'uuid-{i}' for i in ids})
    return MemorySuperset()


@pytest.mark.parametrize('namespace', ['live;DROP TABLE x', '../live', 'benchmark_test', 'replay_UPPER'])
def test_reject_namespace_before_any_query(namespace):
    with pytest.raises(ValueError, match='Namespace'):
        intelligence.inspect_namespace(namespace, lambda _sql: pytest.fail('Không được gọi query'))


def test_missing_or_empty_source_explains_required_step():
    with pytest.raises(ValueError, match='Git không chứa volumes'):
        intelligence.inspect_namespace('live', lambda _sql: {'data': []})
    with pytest.raises(ValueError, match='chưa có mốc giờ'):
        intelligence.inspect_namespace('live', NamespaceReader('live', empty=True))


def test_observation_only_build_keeps_useful_sections_without_fake_metrics(client):
    reader = NamespaceReader('live')
    summary = intelligence.inspect_namespace('live', reader)
    assert (summary['total'], summary['valid']) == (384, 380)
    result = intelligence.build(client, summary)
    assert 'forecast0' not in result['charts'] and 'rate' not in result['charts']
    layout = json.dumps(json.loads(client.objects['dashboard'][result['dashboard_id']]['position_json']), ensure_ascii=False)
    assert 'Chưa có backtest' in layout and 'Chưa có bảng telemetry' in layout
    assert '1,200' not in layout and '3,543' not in layout
    assert all('replay_mac01' not in sql for sql in reader.queries)


def test_repeat_and_second_namespace_do_not_need_cache_or_overwrite_first(client):
    live = intelligence.inspect_namespace('live', NamespaceReader('live'))
    first = intelligence.build(client, live)
    before = copy.deepcopy(client.objects)
    second = intelligence.build(client, live)
    assert second['chart_ids'] == first['chart_ids']
    assert {k: len(v) for k, v in client.objects.items()} == {k: len(v) for k, v in before.items()}
    replay = intelligence.inspect_namespace('replay_new_run', NamespaceReader('replay_new_run', full=True))
    third = intelligence.build(client, replay)
    assert third['dashboard_id'] != first['dashboard_id']
    assert set(third['chart_ids']).isdisjoint(first['chart_ids'])
    assert client.objects['dashboard'][first['dashboard_id']] == before['dashboard'][first['dashboard_id']]
    assert third['url'].endswith('hanoi-environmental-intelligence-replay-new-run/')
    assert {'forecast0', 'forecast1', 'mae', 'rmse', 'raw'} <= set(third['charts'])
    queries = intelligence.dataset_queries(replay)
    assert all('iceberg.live.' not in sql for sql in queries.values())
    assert "model_version='rf-new-model'" in queries['forecast_comparison']


def test_shared_chart_cannot_be_detached_by_repeat(client):
    summary = intelligence.inspect_namespace('live', NamespaceReader('live'))
    result = intelligence.build(client, summary)
    chart = client.objects['chart'][result['chart_ids'][0]]
    chart['dashboards'].append(99)
    with pytest.raises(ValueError, match='dashboard khác'):
        intelligence.build(client, summary)
    assert chart['dashboards'] == [result['dashboard_id'], 99]


def test_sql_values_are_quoted_and_wrong_source_dataset_is_rejected(client):
    assert intelligence.sql_string("model'a") == "'model''a'"
    summary = intelligence.inspect_namespace('live', NamespaceReader('live'))
    result = intelligence.build(client, summary)
    client.objects['dataset'][result['dataset_ids']['hourly_local']]['schema'] = 'replay_elsewhere'
    with pytest.raises(ValueError, match='nguồn khác'):
        intelligence.build(client, summary)


def test_operational_without_backtest_still_has_its_own_panel(client):
    reader = NamespaceReader('live', full=True)

    def query(sql):
        if sql.startswith('SELECT model_version'):
            return {'data': []}
        if "mode='operational'" in sql:
            return {'data': [[2]]}
        return reader(sql)

    summary = intelligence.inspect_namespace('live', query)
    result = intelligence.build(client, summary)
    assert 'operational' in result['charts'] and 'forecast0' not in result['charts']
    assert 'model_metrics' not in result['dataset_ids']
    assert "FROM iceberg.live.forecast_actual" in intelligence.dataset_queries(summary)['operational_forecasts']


def test_metadata_failure_is_not_treated_as_missing_optional_data():
    def denied(_sql):
        raise RuntimeError('Access Denied')

    with pytest.raises(RuntimeError, match='Access Denied'):
        intelligence.inspect_namespace('live', denied)


def test_null_station_is_reported_and_never_counted_as_having_measurements(client):
    reader = NamespaceReader('live')

    def query(sql):
        if sql.startswith('SELECT station_name,count(DISTINCT sensor_id)'):
            return {'data': [['ĐHBK', 2, 0, 192, 0, None],
                             ['Công viên Nhân Chính', 2, 2, 192, 192, '2026-12-04 23:00:00']]}
        if sql.startswith('SELECT min(period_end)'):
            return {'data': [['2026-12-01 00:00:00', '2026-12-04 23:00:00', 384, 192]]}
        return reader(sql)

    summary = intelligence.inspect_namespace('live', query)
    assert summary['availability'][0]['valid'] == 0
    assert summary['availability'][0]['last_valid'] is None
    result = intelligence.build(client, summary)
    layout = json.dumps(json.loads(client.objects['dashboard'][result['dashboard_id']]['position_json']), ensure_ascii=False)
    assert 'Chưa có số đo hợp lệ: ĐHBK' in layout and '0/192' in layout
    stations = client.objects['chart'][result['charts']['stations']]
    form = json.loads(stations['params'])
    assert 'CASE WHEN value IS NOT NULL' in form['metric']['sqlExpression']
    assert form['subheader'] == 'Trong 2 trạm theo dõi'
    # Registry/grid giữ nguyên hai trạm; không điền 0 hoặc tạo điểm đo giả.
    assert summary['stations'] == ['ĐHBK', 'Công viên Nhân Chính']


def test_display_titles_override_internal_names_and_single_points_are_visible(client):
    summary = intelligence.inspect_namespace('live', NamespaceReader('live'))
    result = intelligence.build(client, summary)
    layout = json.loads(client.objects['dashboard'][result['dashboard_id']]['position_json'])
    for identifier, title in result['display_titles'].items():
        assert layout[f'CHART-{identifier}']['meta']['sliceNameOverride'] == title
        assert ' · Intelligence' not in title
    for key in ('pm25', 'pm10', 'hourly'):
        form = json.loads(client.objects['chart'][result['charts'][key]]['params'])
        assert form['markerEnabled'] is True and form['markerSize'] == 4
        assert form['connect_nulls'] is False
    internal = client.objects['chart'][result['charts']['stations']]['slice_name']
    assert internal == 'Trạm quan trắc — live · Intelligence'


def test_cli_uses_one_dashboard_even_with_legacy_style_alias(monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(intelligence, 'provision_intelligence', lambda env_file, namespace: calls.append(('intelligence', namespace)) or {})
    from air_quality import dashboard
    monkeypatch.setattr(dashboard, 'provision', lambda env_file, namespace: calls.append(('basic', namespace)) or {})
    monkeypatch.setenv('AQ_DASHBOARD_NAMESPACE', 'replay_env')
    assert cli.main(['dashboard']) == 0
    assert cli.main(['dashboard', '--style', 'basic', '--namespace', 'live']) == 0
    assert cli.main(['dashboard', '--style', 'intelligence', '--namespace', 'live']) == 0
    assert calls == [('basic', 'replay_env'), ('basic', 'live'), ('basic', 'live')]
