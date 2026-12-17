"""Provision an independent Superset 4.1 dashboard over the verified replay datasets."""
import json
from pathlib import Path

from air_quality.dashboard import SupersetClient, chart_uuids, sql_metric
from air_quality.operations import ROOT, query_trino

TITLE = 'Hanoi Air Quality — Environmental Intelligence'
SLUG = 'hanoi-environmental-intelligence'
DIR = ROOT / 'dashboards/intelligence'
REPORTS = ROOT / 'artifacts/reports'
COLORS = {'ĐHBK': '#0D9488', 'Công viên Nhân Chính': '#4267AC',
          'Thực tế': '#102D40', 'Random Forest': '#0D9488', 'Persistence': '#4267AC'}
NS = 'replay_mac01'


def read(name: str) -> dict:
    return json.loads((REPORTS / name).read_text())


def condition(field: str, value: str) -> dict:
    return dict(expressionType='SIMPLE', subject=field, operator='==', comparator=value,
                clause='WHERE', filterOptionName=field)


def build(client: SupersetClient) -> dict:
    original = json.loads((ROOT / 'artifacts/local/dashboard-provision.json').read_text())
    datasets = original['dataset_ids']
    for name in ['hourly_local', 'forecast_comparison', 'model_metrics', 'health']:
        source = client.request('GET', f"/api/v1/dataset/{datasets[name]}")['result']
        if source['schema'] != NS:
            raise ValueError('Expected replay_mac01. Provision its source dashboard first.')
    def sql(statement: str) -> list:
        return query_trino(statement.replace('@ns', 'iceberg.' + NS))['data']

    begin, end, count = sql('SELECT min(period_end),max(period_end),count(value) FROM @ns.hourly')[0]
    first, last, samples, version = sql("""SELECT min(target_time),max(target_time),count(*),max(model_version)
        FROM @ns.forecast_actual WHERE mode='backtest'""")[0]
    issued = sql("SELECT count(*) FROM @ns.forecast_actual WHERE mode='operational'")[0][0]
    proof = read('monitoring.json')
    if proof['namespace'] != NS or count != proof['counts']['bronze'] or version != read('synthetic-rehearsal-ml.json')['model_version']:
        raise ValueError('Replay snapshot differs from the evidence bundle')
    input_peak, backlog = sql('SELECT max(input_rows_per_second),max(kafka_backlog) FROM @ns.ops_metrics')[0]
    def display(n: float | None) -> str:
        return 'N/A' if n is None else f'{n:,.1f}'
    dash = client.find('dashboard', 'slug', SLUG)
    if not dash:
        dash = client.request('POST', '/api/v1/dashboard/', json=dict(dashboard_title=TITLE, slug=SLUG, published=True))
    did = dash['id']
    if did == original['dashboard_id']:
        raise ValueError('Refusing to edit the source dashboard')
    state = ROOT / 'artifacts/local/intelligence.json'
    old = json.loads(state.read_text()) if state.exists() else {}
    previous = old.get('charts', {}) if old.get('dashboard_id') == did else {}
    grid = dict(id='GRID_ID', type='GRID', parents=['ROOT_ID'], children=[])
    layout = {'DASHBOARD_VERSION_KEY': 'v2', 'GRID_ID': grid,
              'ROOT_ID': dict(id='ROOT_ID', type='ROOT', children=['GRID_ID']),
              'HEADER_ID': dict(id='HEADER_ID', type='HEADER', meta={'text': TITLE})}
    charts, groups = {}, {}
    def row(*items: tuple) -> None:
        rid = 'ROW-' + str(len(grid['children']))
        grid['children'].append(rid)
        layout[rid] = dict(id=rid, type='ROW', parents=['ROOT_ID','GRID_ID'], children=[], meta={'background':'BACKGROUND_TRANSPARENT'})
        for i, (width, height, meta) in enumerate(items):
            kind = 'CHART' if 'chartId' in meta else 'MARKDOWN'
            key = 'CHART-' + str(meta['chartId']) if kind == 'CHART' else f'MARKDOWN-{rid}-{i}'
            layout[rid]['children'].append(key)
            layout[key] = dict(id=key, type=kind, parents=['ROOT_ID','GRID_ID',rid], children=[],
                               meta=dict(width=width, height=height, **meta))
    def note(code: str, height: int = 6, width: int = 12) -> tuple:
        return width, height, dict(code=code, background='BACKGROUND_TRANSPARENT')

    def chart(key: str, title: str, dataset: str, kind: str, width: int, height: int, **opts) -> tuple:
        ds = datasets[dataset]
        form = dict(datasource=f'{ds}__table', viz_type=kind, time_range='No filter', adhoc_filters=[],
                    row_limit=10000, annotation_layers=[], color_scheme='supersetColors',
                    show_legend=True, legendOrientation='top', legendType='scroll', rich_tooltip=True,
                    x_axis_sort_asc=True, y_axis_format=',.1f', tooltipTimeFormat='%d/%m %H:%M',
                    show_markers=False, connect_nulls=False, truncateYAxis=False)
        form.update(opts)
        if key in ('rate','state','duration'):
            form['show_legend'] = False
            form['color_scheme'] = 'bnbColors'
        if key in ('rate','state','duration'):
            form['x_axis_label_rotation'] = 0
        if key == 'hourly':
            form['x_axis_label_interval'] = 2
        if key in ('forecast0','forecast1'):
            form['x_axis_time_format'] = '%d/%m %Hh'
        if key == 'quality':
            form['x_axis_label_rotation'] = 0
        payload = dict(slice_name=title, viz_type=kind, datasource_id=ds, datasource_type='table',
                       params=json.dumps(form, ensure_ascii=False), dashboards=[did])
        cid = previous.get(key)
        if cid:
            detail = client.request('GET', f'/api/v1/chart/{cid}')['result']
            if {d['id'] for d in detail['dashboards']} != {did} or cid in original['chart_ids']:
                raise ValueError('Refusing to update shared chart')
            client.request('PUT', f'/api/v1/chart/{cid}', json=payload)
        else:
            cid = client.request('POST', '/api/v1/chart/', json=payload)['id']
        charts[key] = cid
        groups[key] = dataset
        return width, height, dict(chartId=cid, sliceName=title)
    def kpi(key: str, title: str, expr: str, fmt: str = ',d') -> tuple:
        return chart(key, title, 'hourly_local', 'big_number_total', 3, 15, metric=sql_metric(expr,title),
                     y_axis_format=fmt, header_font_size=0.65, granularity_sqla='period_end')
    def plot(key: str, title: str, x: str, expr: str, label: str, by: list, width: int = 6,
             dataset: str = 'hourly_local', line: bool = False, filters: list | None = None, **opts) -> tuple:
        return chart(key,title,dataset,'echarts_timeseries_' + ('line' if line else 'bar'),width,37,
                     x_axis=x,metrics=[sql_metric(expr,label)],groupby=by,adhoc_filters=filters or [],
                     time_grain_sqla='P1D' if key in ('pm25','pm10') else None, x_axis_time_format='%d/%m', **opts)

    row(note(f'# Hanoi Air Quality\n\n**Environmental Intelligence Platform**　 /　 Streaming Lakehouse & Predictive Analytics\n\n**Replay Mode**　 ·　 Dữ liệu sinh　 ·　 {begin[:16]} → {end[:16]} UTC', 17))
    row(note('## 01　 Network Overview'))
    row(kpi('stations','Trạm quan trắc','COUNT(DISTINCT location_id)'), kpi('sensors','Cảm biến','COUNT(DISTINCT sensor_id)'),
        note(f"#### Sự kiện đã xử lý\n\n### {proof['counts']['bronze']:,}\n\nBronze · toàn lần replay",15,3),
        kpi('coverage','Độ phủ dữ liệu','CAST(COUNT(value) AS DOUBLE)/NULLIF(COUNT(*),0)', '.1%'))
    row(note('## 02　 Air Quality Analytics'))
    daily = []
    for parameter, label in [('pm25','PM2.5'), ('pm10','PM10')]:
        item = plot(parameter,label+' · trung bình ngày (µg/m³)','period_end','AVG(value)','µg/m³',['station_name'],
                    line=True,filters=[condition('parameter_name',parameter)],granularity_sqla='period_end')
        daily.append(item)
    row(*daily)
    def dimension(expr: str, label: str) -> dict:
        return {'expressionType':'SQL', 'sqlExpression':expr, 'label':label}
    row(plot('compare','Trung bình theo chất · µg/m³',dimension("IF(parameter_name='pm25','PM2.5','PM10')",'Chất'),'AVG(value)','µg/m³',['station_name'],5,show_value=True),
        plot('hourly','Nhịp trong ngày · trung bình theo giờ VN (µg/m³)',dimension("substr(local_time,12,2)",'Giờ VN'),
             'AVG(value)','µg/m³',['station_name','parameter_name'],7,
             line=True,granularity_sqla='period_end',zoomable=False))
    row(note('## 03　 Predictive Analytics'))
    row(note(f"**PM2.5 · Backtest**　 {first[:16]} → {last[:16]} UTC　 ·　 {samples} mẫu test tổng cộng　 ·　 {version}　 ·　 " +
             ('Chưa có dự báo operational đã phát hành.' if not issued else f'{issued} dự báo đã phát hành.'),8))
    row(*(plot(f'forecast{i}', station+' · PM2.5 (µg/m³)','target_time','AVG(chart_value)','µg/m³',['curve'],
               dataset='forecast_comparison',line=True,granularity_sqla='target_time',
               filters=[condition('station_name',station),dict(expressionType='SQL',clause='WHERE',
               sqlExpression=f"curve IN ('Thực tế','Random Forest') AND target_time BETWEEN TIMESTAMP '{first[:19]}' AND TIMESTAMP '{last[:19]}'")])
          for i,station in enumerate(list(COLORS)[:2])))
    row(*(plot(metric,metric.upper()+' · µg/m³','station_name',f'AVG({metric})',metric.upper(),['algorithm'],
               dataset='model_metrics',show_value=True,filters=[condition('model_version',version)])
          for metric in ['mae','rmse']))
    row(note('## 04　 Data Quality'))
    row(plot('quality','Độ phủ theo sensor · %',dimension("CAST(sensor_id AS VARCHAR)",'Sensor'),'100.0*COUNT(value)/COUNT(*)','Độ phủ',['station_name'],5,
             show_value=True,granularity_sqla='period_end'),
        chart('gaps','Số giờ và lần đo cuối · UTC','hourly_local','table',7,37,query_mode='aggregate',
              groupby=['sensor_id','parameter_name'],granularity_sqla='period_end',all_columns=[],
              metrics=[sql_metric(e,l) for e,l in [('COUNT(value)','Hợp lệ'),('COUNT(*)','Kỳ vọng'),
              ('COUNT(*)-COUNT(value)','Thiếu'),("MAX(CASE WHEN has_data THEN date_format(period_end,'%d/%m %H:%i') END)",'Đo cuối')]],
              show_cell_bars=False,page_length=5))
    row(note('## 05　 Pipeline Observability'))
    row(note(f'**Input đỉnh　{display(input_peak)} hàng/s**　　 **Kafka backlog đỉnh　{display(backlog)} offsets**　　 Replay nạp sẵn · thời gian mỗi batch, không phải độ trễ toàn tuyến.',8))
    row(*(plot(key,title,dimension("split_part(query_name,'_',1)",'Query'),f'MAX({field})',label,[],4,dataset='health',show_value=True,
               xAxisLabelRotation=0) for key,title,field,label in [
               ('rate','Xử lý · hàng/s','processed_rows_per_second','Hàng/s'),
               ('duration','Micro-batch · ms','batch_duration_ms','ms'),
               ('state','State · số hàng','state_rows_total','Hàng')]))
    row(chart('raw','Chi tiết micro-batch · backlog trống khi nguồn không phải Kafka','health','table',12,32,
              query_mode='raw',all_columns=['query_name','batch_id','input_rows_per_second','processed_rows_per_second',
              'batch_duration_ms','kafka_backlog','state_rows_total'],metrics=[],groupby=[],show_cell_bars=False,page_length=10))
    recover = read('recovery-metrics.json')['seconds_until_next_commit']
    best = max(read('scalability-benchmark.json'),key=lambda r:r['drain_per_second'])
    row(note(f"#### Redis · đối soát Gold\n\n### {proof['windows']:,} cửa sổ\n\n{proof['mismatches']} sai khác về mean và count",17,4),
        note(f"#### SIGKILL · đến commit kế\n\n### {recover['processor']:.1f} s · Spark\n\nKafka {recover['kafka']:.1f} s　 MinIO {recover['minio']:.1f} s",17,4),
        note(f"#### Benchmark · Kafka → Spark\n\n### {best['drain_per_second']:,.0f} hàng/s\n\nĐỉnh thử nghiệm · {best['records']:,} hàng · {best['partitions']} partitions",17,4))
    row(note('> IT4931 — Big Data Storage and Processing　 ·　 Hanoi University of Science and Technology',7))
    ids = list(charts.values())
    uuids = chart_uuids(client,ids)
    for obj in layout.values():
        if isinstance(obj,dict) and obj.get('type')=='CHART':
            obj['meta']['uuid'] = uuids[obj['meta']['chartId']]
    native = []
    for col, label in [('time','Thời gian · UTC'),('station_name','Trạm'),('parameter_name','Chất ô nhiễm')]:
        keys = [k for k,v in groups.items() if v=='hourly_local' and (col!='parameter_name' or k not in ('pm25','pm10'))]
        if col == 'station_name':
            keys.extend(['mae','rmse'])
        native.append(dict(id='NATIVE_FILTER-'+col, name=label,filterType='filter_time' if col=='time' else 'filter_select',
            targets=[{}] if col=='time' else [dict(datasetId=datasets['hourly_local'],column=dict(name=col))],
            defaultDataMask={},cascadeParentIds=[],controlValues={'multiSelect':True,'enableEmptyFilter':False},
            scope=dict(rootPath=['ROOT_ID'],excluded=[charts[k] for k in charts if k not in keys]),
            chartsInScope=[charts[k] for k in keys], type='NATIVE_FILTER'))
    for station, palette in [('ĐHBK', ('#0D9488','#115E59')), ('Công viên Nhân Chính', ('#4267AC','#83A5DC'))]:
        for param, color in zip(('pm25','pm10'),palette):
            COLORS[f'{station}, {param}'] = color
    COLORS.update({'Hàng/s':'#0D9488','ms':'#4267AC','Hàng':'#102D40'})
    metadata=dict(native_filter_configuration=native,label_colors=COLORS,color_scheme='supersetColors',
                  refresh_frequency=0,expanded_slices={})
    client.request('PUT',f'/api/v1/dashboard/{did}',json=dict(position_json=json.dumps(layout),
                   json_metadata=json.dumps(metadata),css=(DIR/'style.css').read_text(),published=True))
    result=dict(dashboard_id=did,charts=charts,url=f'http://localhost:18088/superset/dashboard/{SLUG}/')
    state.write_text(json.dumps(result,indent=2))
    return result


if __name__ == '__main__':
    client = SupersetClient(ROOT/'.env')
    try:
        print(build(client))
    finally:
        client.close()
