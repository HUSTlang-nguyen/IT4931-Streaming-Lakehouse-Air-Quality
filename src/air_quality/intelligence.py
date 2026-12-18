"""Environmental Intelligence: metadata Trino → dataset/chart/layout Superset.

CLI chỉ đọc namespace được chọn, rồi upsert dashboard có tên riêng cho namespace.
Không yêu cầu snapshot Mac, file ID cũ, model binary hoặc báo cáo benchmark cũ.
Không tự khởi động Docker, thu dữ liệu hoặc train model.
"""
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from air_quality.dashboard import SupersetClient, chart_uuids, dashboard_spec, sql_metric
from air_quality.operations import ROOT, query_trino

TITLE = 'Hanoi Air Quality — Environmental Intelligence'
DIR = ROOT / 'dashboards/intelligence'
COLORS = {'ĐHBK': '#0D9488', 'Công viên Nhân Chính': '#4267AC',
          'Thực tế': '#102D40', 'Random Forest': '#0D9488', 'Persistence': '#4267AC'}
SqlReader = Callable[[str], dict[str, Any]]


def validate_namespace(namespace: str) -> str:
    """Chặn identifier ngoài live/replay trước khi đưa vào SQL hoặc đường dẫn."""
    if not re.fullmatch(r'live|replay_[a-z0-9_]{1,33}', namespace):
        raise ValueError('Namespace phải là live hoặc replay_<tên chữ thường/số/gạch dưới>.')
    return namespace


def dashboard_identity(namespace: str) -> tuple[str, str]:
    """Mỗi namespace có dashboard riêng; giữ nguyên dashboard Mac cũ."""
    validate_namespace(namespace)
    return f'{TITLE} — {namespace}', 'hanoi-environmental-intelligence-' + namespace.replace('_', '-')


def sql_string(value: str) -> str:
    """Quote giá trị đọc từ metadata; tên namespace được validate riêng."""
    return "'" + value.replace("'", "''") + "'"


def inspect_namespace(namespace: str, query: SqlReader = query_trino) -> dict[str, Any]:
    """Đọc điều kiện đầu vào và số liệu thực trước khi ghi bất kỳ object Superset.

    Thiếu model/telemetry là trạng thái hợp lệ. Thiếu hourly hoặc không có hàng
    cần người chạy ingest/replay trước. Lỗi query/quyền thực sự được truyền ra.
    """
    validate_namespace(namespace)
    schemas = {row[0] for row in query('SHOW SCHEMAS FROM iceberg')['data']}
    if namespace not in schemas:
        raise ValueError(f'Chưa có schema iceberg.{namespace}. Chạy ingest/replay theo README trước; Git không chứa volumes dữ liệu.')
    tables = {row[0] for row in query(f'SHOW TABLES FROM iceberg.{namespace}')['data']}
    if 'hourly' not in tables:
        raise ValueError(f'Chưa có iceberg.{namespace}.hourly. Hoàn tất process cho namespace này trước.')
    prefix = f'iceberg.{namespace}'
    begin, end, total, valid = query(f'SELECT min(period_end), max(period_end), count(*), count(value) FROM {prefix}.hourly')['data'][0]
    if not total or begin is None or end is None:
        raise ValueError(f'Bảng {prefix}.hourly chưa có mốc giờ. Chạy ingest/process rồi tạo lại dashboard.')
    # Gold giữ cả sensor/giờ không có observation. Đếm riêng hàng có value để
    # không báo "đủ hai trạm" khi một trạm chỉ có các ô null trong lưới giờ.
    availability_rows = query(f"""SELECT station_name,count(DISTINCT sensor_id),
        count(DISTINCT CASE WHEN value IS NOT NULL THEN sensor_id END),count(*),count(value),
        max(CASE WHEN value IS NOT NULL THEN period_end END)
        FROM {prefix}.hourly WHERE station_name IS NOT NULL GROUP BY station_name ORDER BY station_name""")['data']
    availability = [dict(zip(('station_name', 'sensors', 'active_sensors', 'slots', 'valid', 'last_valid'), row))
                    for row in availability_rows]
    stations = [row['station_name'] for row in availability]
    summary = dict(namespace=namespace, tables=sorted(tables), begin=begin, end=end, total=total, valid=valid,
                   stations=stations, availability=availability, first=None, last=None, samples=0, version=None, issued=0,
                   input_peak=None, backlog=None, metrics=False,
                   mode_label='LIVE · Quan trắc' if namespace == 'live' else 'REPLAY · Dữ liệu diễn tập',
                   generated_at=datetime.now(timezone.utc).isoformat())
    if 'forecast_actual' in tables:
        latest = query(f"SELECT model_version FROM {prefix}.forecast_actual WHERE mode='backtest' ORDER BY issued_at DESC, model_version DESC LIMIT 1")['data']
        if latest:
            version = latest[0][0]
            selected = sql_string(version)
            # Chỉ mô tả cùng model và lần phát hành mới nhất, tránh trộn các lần train.
            cohort = f"mode='backtest' AND model_version={selected} AND issued_at=(SELECT max(issued_at) FROM {prefix}.forecast_actual WHERE mode='backtest' AND model_version={selected})"
            first, last, samples = query(f'SELECT min(target_time), max(target_time), count(*) FROM {prefix}.forecast_actual WHERE {cohort}')['data'][0]
            summary.update(first=first, last=last, samples=samples, version=version)
            if 'model_metrics' in tables:
                summary['metrics'] = bool(query(f'SELECT count(*) FROM {prefix}.model_metrics WHERE model_version={selected}')['data'][0][0])
        summary['issued'] = query(f"SELECT count(*) FROM {prefix}.forecast_actual WHERE mode='operational'")['data'][0][0]
    if 'ops_metrics' in tables:
        summary['input_peak'], summary['backlog'] = query(f'SELECT max(input_rows_per_second), max(kafka_backlog) FROM {prefix}.ops_metrics')['data'][0]
    return summary


def dataset_queries(summary: dict[str, Any]) -> dict[str, str]:
    """Tạo SQL cho các dataset thực sự sẵn có, cùng namespace và model đã chọn."""
    namespace = validate_namespace(summary['namespace'])
    prefix = f'iceberg.{namespace}'
    queries = {'hourly_local': dashboard_spec()['datasets']['hourly_local']['sql'].replace('iceberg.live.', prefix + '.')}
    if summary['samples']:
        version = sql_string(summary['version'])
        queries['forecast_comparison'] = f"""SELECT h.sensor_id,h.station_name,h.period_end AS target_time,
            format_datetime(h.period_end AT TIME ZONE 'UTC' AT TIME ZONE 'Asia/Ho_Chi_Minh',
            'yyyy-MM-dd HH:mm') AS local_time,u.curve,u.chart_value
            FROM {prefix}.hourly h LEFT JOIN {prefix}.forecast_actual f
              ON h.sensor_id=f.sensor_id AND h.period_end=f.target_time AND f.mode='backtest'
              AND f.model_version={version} AND f.issued_at=(SELECT max(issued_at)
              FROM {prefix}.forecast_actual WHERE mode='backtest' AND model_version={version})
            CROSS JOIN UNNEST(ARRAY['Thực tế','Random Forest','Persistence'],
              ARRAY[h.value,f.predicted_value,f.baseline_value]) AS u(curve,chart_value)
            WHERE h.parameter_name='pm25'"""
        if summary['metrics']:
            queries['model_metrics'] = f'SELECT * FROM {prefix}.model_metrics WHERE model_version={version}'
    if 'ops_metrics' in summary['tables']:
        queries['health'] = (ROOT / 'sql/pipeline-health.sql').read_text(encoding='utf-8').replace('iceberg.live.', prefix + '.')
    if summary['issued']:
        queries['operational_forecasts'] = dashboard_spec()['datasets']['operational_forecasts']['sql'].replace('iceberg.live.', prefix + '.')
    return queries


def prepare_datasets(client: SupersetClient, summary: dict[str, Any]) -> dict[str, int]:
    """Upsert dataset riêng theo namespace; kiểm database/schema trước khi update."""
    namespace = summary['namespace']
    database = client.find('database', 'database_name', 'Air Quality Lakehouse')
    if database is None:
        database = client.request('POST', '/api/v1/database/', json={
            'database_name': 'Air Quality Lakehouse', 'sqlalchemy_uri': 'trino://airquality@trino:8080/iceberg/live',
            'expose_in_sqllab': True, 'allow_run_async': False})
    datasets = {}
    for key, sql in dataset_queries(summary).items():
        name = f'ei_{namespace}_{key}'
        dataset = client.find('dataset', 'table_name', name)
        if dataset is None:
            dataset = client.request('POST', '/api/v1/dataset/', json={
                'database': database['id'], 'schema': namespace, 'table_name': name, 'sql': sql})
        else:
            detail = client.request('GET', f"/api/v1/dataset/{dataset['id']}")['result']
            if detail['schema'] != namespace or detail['database']['id'] != database['id']:
                raise ValueError(f'Dataset trùng tên {name} nằm ở nguồn khác; giữ nguyên để kiểm tra.')
            client.request('PUT', f"/api/v1/dataset/{dataset['id']}", json={'sql': sql})
        client.request('PUT', f"/api/v1/dataset/{dataset['id']}/refresh")
        datasets[key] = dataset['id']
    return datasets


def condition(field: str, value: str) -> dict[str, Any]:
    """Filter theo giá trị, để Superset sinh SQL theo dialect thay vì nội suy chuỗi."""
    return dict(expressionType='SIMPLE', subject=field, operator='==', comparator=value,
                clause='WHERE', filterOptionName=field)


def build(client: SupersetClient, summary: dict[str, Any]) -> dict[str, Any]:
    """Tạo layout và upsert chart theo tên ổn định, không cần ID từ máy khác."""
    namespace = summary['namespace']
    datasets = prepare_datasets(client, summary)
    title, slug = dashboard_identity(namespace)
    begin, end = summary['begin'], summary['end']
    first, last = summary['first'], summary['last']
    samples, version, issued = summary['samples'], summary['version'], summary['issued']
    input_peak, backlog = summary['input_peak'], summary['backlog']
    colors = dict(COLORS)
    def display(n: float | None) -> str:
        return 'N/A' if n is None else f'{n:,.1f}'
    dash = client.find('dashboard', 'slug', slug)
    if not dash:
        dash = client.request('POST', '/api/v1/dashboard/', json=dict(dashboard_title=title, slug=slug, published=True))
    did = dash['id']
    grid = dict(id='GRID_ID', type='GRID', parents=['ROOT_ID'], children=[])
    layout = {'DASHBOARD_VERSION_KEY': 'v2', 'GRID_ID': grid,
              'ROOT_ID': dict(id='ROOT_ID', type='ROOT', children=['GRID_ID']),
              'HEADER_ID': dict(id='HEADER_ID', type='HEADER', meta={'text': title})}
    charts, groups, display_titles = {}, {}, {}
    def row(*items: tuple[Any, ...]) -> None:
        rid = 'ROW-' + str(len(grid['children']))
        grid['children'].append(rid)
        layout[rid] = dict(id=rid, type='ROW', parents=['ROOT_ID','GRID_ID'], children=[], meta={'background':'BACKGROUND_TRANSPARENT'})
        for i, (width, height, meta) in enumerate(items):
            kind = 'CHART' if 'chartId' in meta else 'MARKDOWN'
            key = 'CHART-' + str(meta['chartId']) if kind == 'CHART' else f'MARKDOWN-{rid}-{i}'
            layout[rid]['children'].append(key)
            layout[key] = dict(id=key, type=kind, parents=['ROOT_ID','GRID_ID',rid], children=[],
                               meta=dict(width=width, height=height, **meta))
    def note(code: str, height: int = 6, width: int = 12) -> tuple[Any, ...]:
        return width, height, dict(code=code, background='BACKGROUND_TRANSPARENT')

    def chart(key: str, title: str, dataset: str, kind: str, width: int, height: int, **opts: Any) -> tuple[Any, ...]:
        ds = datasets[dataset]
        form = dict(datasource=f'{ds}__table', viz_type=kind, time_range='No filter', adhoc_filters=[],
                    row_limit=10000, annotation_layers=[], color_scheme='supersetColors',
                    show_legend=True, legendOrientation='top', legendType='scroll', rich_tooltip=True,
                    x_axis_sort_asc=True, y_axis_format=',.1f', tooltipTimeFormat='%d/%m %H:%M',
                    markerEnabled=False, markerSize=4, connect_nulls=False, truncateYAxis=False)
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
        # Giữ tên định danh của hai KPI cũ để cập nhật đúng chart đã tồn tại.
        # Tiêu đề ngắn cho người xem được đặt riêng bằng sliceNameOverride.
        identity_title = {'stations': 'Trạm quan trắc', 'sensors': 'Cảm biến'}.get(key, title)
        unique_name = f'{identity_title} — {namespace} · Intelligence'
        payload = dict(slice_name=unique_name, viz_type=kind, datasource_id=ds, datasource_type='table',
                       params=json.dumps(form, ensure_ascii=False), dashboards=[did])
        saved = client.find('chart', 'slice_name', unique_name)
        cid = saved['id'] if saved else None
        if cid:
            detail = client.request('GET', f'/api/v1/chart/{cid}')['result']
            if {d['id'] for d in detail['dashboards']} != {did}:
                raise ValueError('Chart Intelligence đang được dùng ở dashboard khác; giữ nguyên để kiểm tra.')
            client.request('PUT', f'/api/v1/chart/{cid}', json=payload)
        else:
            cid = client.request('POST', '/api/v1/chart/', json=payload)['id']
        charts[key] = cid
        groups[key] = dataset
        display_titles[cid] = title
        return width, height, dict(chartId=cid, sliceName=title, sliceNameOverride=title)
    def kpi(key: str, title: str, expr: str, fmt: str = ',d', subheader: str = '') -> tuple[Any, ...]:
        return chart(key, title, 'hourly_local', 'big_number_total', 3, 18, metric=sql_metric(expr,title),
                     y_axis_format=fmt, subheader=subheader, header_font_size=0.65, granularity_sqla='period_end')
    def plot(key: str, title: str, x: str | dict[str, Any], expr: str, label: str, by: list[str], width: int = 6,
             dataset: str = 'hourly_local', line: bool = False, filters: list[dict[str, Any]] | None = None, **opts: Any) -> tuple[Any, ...]:
        return chart(key,title,dataset,'echarts_timeseries_' + ('line' if line else 'bar'),width,37,
                     x_axis=x,metrics=[sql_metric(expr,label)],groupby=by,adhoc_filters=filters or [],
                     time_grain_sqla='P1D' if key in ('pm25','pm10') else None, x_axis_time_format='%d/%m',
                     markerEnabled=line, **opts)

    row(note(f'# Hanoi Air Quality\n\n**Environmental Intelligence Platform**　 /　 Streaming Lakehouse & Predictive Analytics\n\n**{summary["mode_label"]}**　 ·　 {namespace}　 ·　 {begin[:16]} → {end[:16]} UTC', 22))
    row(note('## 01　 Network Overview'))
    row(kpi('stations','Trạm có dữ liệu','COUNT(DISTINCT CASE WHEN value IS NOT NULL THEN location_id END)',
            subheader=f"Trong {len(summary['availability'])} trạm theo dõi"),
        kpi('sensors','Cảm biến có dữ liệu','COUNT(DISTINCT CASE WHEN value IS NOT NULL THEN sensor_id END)',
            subheader=f"Trong {sum(item['sensors'] for item in summary['availability'])} cảm biến theo dõi"),
        note(f"#### Ô giờ Gold\n\n### {summary['total']:,}\n\nToàn namespace · gồm giờ thiếu",18,3),
        kpi('coverage','Độ phủ dữ liệu','CAST(COUNT(value) AS DOUBLE)/NULLIF(COUNT(*),0)', '.1%'))
    missing_stations = [item for item in summary['availability'] if not item['valid']]
    if missing_stations:
        names = ', '.join(item['station_name'] for item in missing_stations)
        details = ' · '.join(f"{item['station_name']}: 0/{item['slots']:,} ô giờ hợp lệ" for item in missing_stations)
        row(note(f'### Chưa có số đo hợp lệ: {names}\n\n{details}.\n\n'
                 f'Toàn kỳ {begin[:16]} → {end[:16]} UTC, tại lần tạo dashboard. '
                 'Đường trống thể hiện dữ liệu thiếu hoặc chưa đạt kiểm tra chất lượng; không thay bằng 0.', 18))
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
    if samples:
        row(note(f"**PM2.5 · Backtest**　 {first[:16]} → {last[:16]} UTC　 ·　 {samples} mẫu test tổng cộng　 ·　 {version}　 ·　 " +
                 ('Chưa có dự báo operational đã phát hành.' if not issued else f'{issued} dự báo đã phát hành.'),8))
        row(*(plot(f'forecast{i}', station+' · PM2.5 (µg/m³)','target_time','AVG(chart_value)','µg/m³',['curve'],
                   dataset='forecast_comparison',line=True,granularity_sqla='target_time',
                   filters=[condition('station_name',station),dict(expressionType='SQL',clause='WHERE',
                   sqlExpression=f"curve IN ('Thực tế','Random Forest') AND target_time BETWEEN TIMESTAMP '{first[:19].replace('T', ' ')}' AND TIMESTAMP '{last[:19].replace('T', ' ')}'")])
              for i,station in enumerate(summary['stations'])))
        if 'model_metrics' in datasets:
            row(*(plot(metric,metric.upper()+' · µg/m³','station_name',f'AVG({metric})',metric.upper(),['algorithm'],
                       dataset='model_metrics',show_value=True,filters=[condition('model_version',version)])
                  for metric in ['mae','rmse']))
    else:
        row(note('Chưa có backtest trong namespace này. Khi đã có đủ lịch sử, chạy train với cùng namespace rồi tạo lại dashboard. Phần quan trắc vẫn sử dụng dữ liệu hiện có.', 10))
    if issued:
        row(chart('operational', 'Dự báo operational đã phát hành', 'operational_forecasts', 'table', 12, 32,
                  query_mode='raw', all_columns=['station_name', 'issued_local', 'target_local',
                  'predicted_value', 'baseline_value', 'actual_value', 'model_version'], metrics=[], groupby=[],
                  adhoc_filters=[condition('mode', 'operational')], page_length=10))
    row(note('## 04　 Data Quality'))
    row(plot('quality','Độ phủ theo sensor · %',dimension("CAST(sensor_id AS VARCHAR)",'Sensor'),'100.0*COUNT(value)/COUNT(*)','Độ phủ',['station_name'],5,
             show_value=True,granularity_sqla='period_end'),
        chart('gaps','Số giờ và lần đo cuối · UTC','hourly_local','table',7,37,query_mode='aggregate',
              groupby=['station_name','sensor_id','parameter_name'],granularity_sqla='period_end',all_columns=[],
              metrics=[sql_metric(e,l) for e,l in [('COUNT(value)','Hợp lệ'),('COUNT(*)','Kỳ vọng'),
              ('COUNT(*)-COUNT(value)','Thiếu'),("MAX(CASE WHEN has_data THEN date_format(period_end,'%d/%m %H:%i') END)",'Đo cuối')]],
              show_cell_bars=False,page_length=5))
    row(note('## 05　 Pipeline Observability'))
    if 'health' in datasets:
        row(note(f'**Input đỉnh　{display(input_peak)} hàng/s**　　 **Kafka backlog đỉnh　{display(backlog)} offsets**　　 Chỉ số micro-batch · không phải độ trễ toàn tuyến.',8))
        row(*(plot(key,title,dimension("split_part(query_name,'_',1)",'Query'),f'MAX({field})',label,[],4,dataset='health',show_value=True,
                   xAxisLabelRotation=0) for key,title,field,label in [
                   ('rate','Xử lý · hàng/s','processed_rows_per_second','Hàng/s'),
                   ('duration','Micro-batch · ms','batch_duration_ms','ms'),
                   ('state','State · số hàng','state_rows_total','Hàng')]))
        row(chart('raw','Chi tiết micro-batch · backlog trống khi nguồn không phải Kafka','health','table',12,32,
                  query_mode='raw',all_columns=['query_name','batch_id','input_rows_per_second','processed_rows_per_second',
                  'batch_duration_ms','kafka_backlog','state_rows_total'],metrics=[],groupby=[],show_cell_bars=False,page_length=10))
    else:
        row(note('Chưa có bảng telemetry ops_metrics cho namespace này. Các biểu đồ quan trắc và chất lượng vẫn hoạt động.', 10))
    row(note('Số liệu trên trang lấy từ namespace đã chọn. Kết quả thử Redis, khôi phục sự cố và benchmark thuộc từng lần thử riêng; không ghép số liệu từ máy khác vào lần chạy này.', 9))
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
            keys.extend(k for k in ('mae','rmse') if k in charts)
        native.append(dict(id='NATIVE_FILTER-'+col, name=label,filterType='filter_time' if col=='time' else 'filter_select',
            targets=[{}] if col=='time' else [dict(datasetId=datasets['hourly_local'],column=dict(name=col))],
            defaultDataMask={},cascadeParentIds=[],controlValues={'multiSelect':True,'enableEmptyFilter':False},
            scope=dict(rootPath=['ROOT_ID'],excluded=[charts[k] for k in charts if k not in keys]),
            chartsInScope=[charts[k] for k in keys], type='NATIVE_FILTER'))
    for station, palette in [('ĐHBK', ('#0D9488','#115E59')), ('Công viên Nhân Chính', ('#4267AC','#83A5DC'))]:
        for param, color in zip(('pm25','pm10'),palette):
            colors[f'{station}, {param}'] = color
    colors.update({'Hàng/s':'#0D9488','ms':'#4267AC','Hàng':'#102D40'})
    metadata=dict(native_filter_configuration=native,label_colors=colors,color_scheme='supersetColors',
                  refresh_frequency=0,expanded_slices={})
    client.request('PUT',f'/api/v1/dashboard/{did}',json=dict(position_json=json.dumps(layout),
                   json_metadata=json.dumps(metadata),css=(DIR/'style.css').read_text(encoding='utf-8'),published=True))
    return dict(namespace=namespace, dashboard_id=did, charts=charts, chart_ids=ids, display_titles=display_titles,
                dataset_ids=datasets, url=f'http://localhost:18088/superset/dashboard/{slug}/',
                summary=summary)


def provision_intelligence(env_file: Path, namespace: str = 'live') -> dict[str, Any]:
    """Kiểm đầu vào rồi tạo dashboard; chỉ ghi state sau khi API hoàn tất.

    State là kết quả để viewer/check-browser đọc, không phải dependency đầu vào.
    Khi mất state local, tên dashboard/chart/dataset ổn định cho phép upsert lại.
    """
    summary = inspect_namespace(namespace)
    client = SupersetClient(env_file)
    try:
        result = build(client, summary)
    finally:
        client.close()
    folder = ROOT / 'artifacts/local/intelligence'
    folder.mkdir(parents=True, exist_ok=True)
    state = folder / f'{namespace}.json'
    result['state_file'] = str(state.relative_to(ROOT))
    state.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return result
