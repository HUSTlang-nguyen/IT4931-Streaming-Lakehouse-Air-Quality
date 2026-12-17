"""The operational panel must have a schema even on backtest-only replays."""
from air_quality.dashboard import dashboard_spec, form_data


def test_operational_panel_filters_after_schema_discovery():
    spec = dashboard_spec()
    sql = spec['datasets']['operational_forecasts']['sql']
    assert 'forecast_actual' in sql and 'WHERE' not in sql.upper()
    chart = next(c for c in spec['charts'] if c['dataset'] == 'operational_forecasts')
    form = form_data({**chart, 'replay': True}, 6)
    rule, = form['adhoc_filters']
    assert (rule['subject'], rule['operator'], rule['comparator']) == ('mode', '==', 'operational')
    assert form['time_range'] == 'No filter'
