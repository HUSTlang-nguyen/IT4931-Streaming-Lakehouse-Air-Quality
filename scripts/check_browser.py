"""Optional end-to-end rendering check with installed Chrome and a fresh browser profile."""
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from dotenv import dotenv_values
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    spec = json.loads((ROOT / 'artifacts/local/dashboard-provision.json').read_text())
    base = 'http://localhost:18088'
    if not spec['url'].startswith(base + '/superset/dashboard/'):
        raise ValueError('Expected local Superset')
    evidence = ROOT / 'output/playwright'
    evidence.mkdir(parents=True, exist_ok=True)
    results = []
    seen = set()
    with sync_playwright() as api:
        browser = api.chromium.launch(channel='chrome', headless=True)
        page = browser.new_page(viewport={'width': 1540, 'height': 1080})
        page.goto(base + '/login/')
        if urlsplit(page.url).netloc != 'localhost:18088':
            raise RuntimeError('Unexpected login origin')
        page.locator('#username').fill('aq_viewer')
        page.locator('#password').fill(dotenv_values(ROOT / '.env')['AQ_VIEWER_PASSWORD'])
        page.locator('input[type=submit],button[type=submit]').first.click()
        def capture(response):
            if '/api/v1/chart/data' in response.url and response.request.method == 'POST':
                params = parse_qs(urlsplit(response.url).query)
                data = response.request.post_data_json or {}
                form = json.loads(params.get('form_data', ['{}'])[0])
                chart_id = form.get('slice_id') or (data.get('form_data') or {}).get('slice_id')
                if chart_id:
                    seen.add(int(chart_id))
                results.append(dict(chart=chart_id, status=response.status))
        page.on('response', capture)
        page.goto(spec['url'])
        page.wait_for_selector('.dashboard-component-chart-holder', timeout=60000)
        for chart in page.locator('.dashboard-component-chart-holder').all():
            chart.scroll_into_view_if_needed()
            page.wait_for_timeout(550)
        page.wait_for_load_state('networkidle', timeout=60000)
        path = evidence / 'kappa-verified.png'
        page.screenshot(path=str(path), full_page=True)
        errors = page.locator('.alert-danger, .ant-alert-error, .alert-error').count()
        print(json.dumps(dict(chart_requests=results, holders=page.locator('.dashboard-component-chart-holder').count(),
                              alerts=errors)))
        browser.close()
    if errors or set(spec['chart_ids']) != seen or any(r['status'] != 200 for r in results):
        raise RuntimeError('Incomplete dashboard queries')


if __name__ == '__main__':
    main()
