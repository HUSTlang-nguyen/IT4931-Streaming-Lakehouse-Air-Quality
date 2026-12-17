"""Verify chart payloads and laptop rendering as a Superset viewer."""
import json
from urllib.parse import parse_qs, urlsplit

from dotenv import dotenv_values
from playwright.sync_api import sync_playwright
from air_quality.operations import ROOT


def run() -> None:
    spec = json.loads((ROOT / 'artifacts/local/intelligence.json').read_text())
    base = 'http://localhost:18088'
    assert spec['url'].startswith(base + '/superset/dashboard/')
    out = ROOT / 'output/playwright'
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as api:
        browser = api.chromium.launch(channel='chrome',headless=True)
        page = browser.new_page(viewport={'width':1366,'height':820})
        page.goto(base + '/login/')
        assert urlsplit(page.url).netloc == 'localhost:18088'
        page.locator('#username').fill('aq_viewer')
        page.locator('#password').fill(dotenv_values(ROOT/'.env')['AQ_VIEWER_PASSWORD'])
        page.locator('input[type=submit],button[type=submit]').first.click()
        responses = []
        def capture(response):
            if '/api/v1/chart/data' in response.url and response.request.method=='POST':
                responses.append(response)
        page.on('response', capture)
        page.goto(spec['url'])
        page.wait_for_selector('.dashboard-component-chart-holder')
        for chart in page.locator('.dashboard-component-chart-holder').all():
            chart.scroll_into_view_if_needed()
            page.wait_for_timeout(150)
        page.wait_for_load_state('networkidle',timeout=90000)
        page.wait_for_timeout(1200)
        page.evaluate('window.scrollTo(0,0)')
        page.screenshot(path=str(out/'intelligence.png'),full_page=True)
        results = {}
        for r in responses:
            params = parse_qs(urlsplit(r.url).query)
            cid = json.loads(params.get('form_data',['{}'])[0]).get('slice_id')
            if cid is None:
                assert r.status == 200
                continue
            payload = r.json()
            rows = payload.get('result',[{}])[0].get('data',[])
            results[cid]=[r.status,len(rows)]
            if not rows:
                print(cid,str(payload)[:230])
        ids = spec['charts']
        print('Chart status and rows', results, flush=True)
        assert set(results)==set(ids.values()) and all(status==200 and n for status,n in results.values())
        width = page.locator('body').evaluate('e=>[e.scrollWidth,innerWidth]')
        evidence = dict(viewport=width, charts=results, canvases=page.locator('canvas').count())
        print(width, evidence['canvases'], flush=True)
        responses.clear()
        for index,option in enumerate(['ĐHBK','pm25']):
            page.locator('.ant-select-selector').nth(index).click()
            page.locator('.ant-select-item-option:visible').filter(has_text=option).first.click(timeout=5000)
            page.keyboard.press('Escape')
        page.get_by_role('button',name='Apply filters',exact=False).first.click(timeout=5000)
        page.wait_for_load_state('networkidle',timeout=60000)
        page.wait_for_timeout(1200)
        page.wait_for_timeout(1200)
        page.screenshot(path=str(out/'intelligence-filter.png'))
        def await_charts(keys: tuple) -> None:
            expected = {ids[k] for k in keys}
            for _ in range(160):
                received = {json.loads(parse_qs(urlsplit(r.url).query).get('form_data',['{}'])[0]).get('slice_id')
                            for r in responses}
                if expected <= received:
                    return
                page.wait_for_timeout(250)
            raise TimeoutError(f'Missing chart responses: {expected - received}')

        scoped = ('stations','sensors','coverage','pm25','pm10','compare','hourly','quality','gaps')
        await_charts((*scoped,'mae','rmse'))
        applied = {}
        for r in list(responses):
            fid = json.loads(parse_qs(urlsplit(r.url).query).get('form_data',['{}'])[0]).get('slice_id')
            if fid:
                query = r.request.post_data_json['queries'][0]
                applied[fid] = [(f.get('col'),f.get('val')) for f in query.get('filters',[])]
                assert r.status == 200
        assert width[0] == width[1] and evidence['canvases'] == 12
        assert ('parameter_name', ['pm25']) in applied[ids['sensors']]
        assert ('station_name', ['ĐHBK']) in applied[ids['pm10']]
        assert ('parameter_name','pm10') in applied[ids['pm10']]
        assert ('parameter_name',['pm25']) not in applied[ids['pm10']]
        assert not set(applied).intersection(ids[k] for k in ('raw','state','rate','forecast0','forecast1'))
        evidence['applied'] = applied
        print(applied,flush=True)
        responses.clear()
        page.get_by_text('No filter',exact=True).first.click()
        page.locator('.ant-popover .ant-select-selector').first.click(timeout=4000)
        page.locator('.ant-select-item-option:visible').filter(has_text='Advanced').first.click(timeout=4000)
        pop = page.locator('.ant-popover:visible').last
        fields = pop.locator('input[type=text]')
        for i,date in enumerate(['2026-01-02','2026-01-05']):
            fields.nth(i).fill(date)
            fields.nth(i).press('Tab')
        page.wait_for_timeout(1200)
        print(pop.inner_text()[-150:],flush=True)
        pop.locator('button').filter(has_text='Apply').last.click(timeout=6000)
        page.get_by_role('button',name='Apply filters').first.click(timeout=5000)
        page.wait_for_timeout(1200)
        page.wait_for_load_state('networkidle',timeout=60000)
        await_charts(scoped)
        evidence['time_rows'] = {}
        for r in list(responses):
            fid = json.loads(parse_qs(urlsplit(r.url).query).get('form_data',['{}'])[0]).get('slice_id')
            if fid:
                evidence['time_rows'][fid] = [r.status,len(r.json()['result'][0]['data'])]
        print(evidence['time_rows'],flush=True)
        assert evidence['time_rows'][ids['pm25']] == [200,3]
        assert evidence['time_rows'][ids['pm10']] == [200,3]
        assert not set(evidence['time_rows']).intersection(ids[k] for k in ('mae','rmse','raw','forecast0','forecast1'))
        (ROOT/'artifacts/local/intelligence-check.json').write_text(json.dumps(evidence,indent=2))

        browser.close()


if __name__ == '__main__':
    run()
