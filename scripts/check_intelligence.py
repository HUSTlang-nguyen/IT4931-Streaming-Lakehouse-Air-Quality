"""Kiểm render Intelligence theo namespace; chỉ chạy khi người dùng yêu cầu.

Cần Chrome/Playwright và viewer được cấp quyền qua verify_dashboard.py --state.
Không giả định model Mac, khoảng ngày cố định hoặc số lượng chart cố định.
"""
import argparse
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from dotenv import dotenv_values
from air_quality.intelligence import validate_namespace
from air_quality.operations import ROOT


def run() -> None:
    """Đọc API chart khi render và lưu screenshot theo namespace."""
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description="Kiểm browser cho Environmental Intelligence")
    parser.add_argument("--namespace", default="live")
    parser.add_argument("--state", type=Path)
    args = parser.parse_args()
    namespace = validate_namespace(args.namespace)
    state = args.state or ROOT / "artifacts/local/intelligence" / f"{namespace}.json"
    spec = json.loads(state.read_text(encoding="utf-8"))
    base = "http://localhost:18088"
    if spec["namespace"] != namespace or not spec["url"].startswith(base + "/superset/dashboard/"):
        raise ValueError("State không khớp namespace hoặc Superset local.")
    # Import sau argparse để --help chạy được khi chưa cài browser tùy chọn.
    from playwright.sync_api import sync_playwright

    expected = set(spec["chart_ids"])
    results = {}
    out = ROOT / "output/playwright"
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as api:
        browser = api.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1366, "height": 820})
        page.goto(base + "/login/")
        if urlsplit(page.url).netloc != "localhost:18088":
            raise RuntimeError("Trang đăng nhập chuyển tới host ngoài dự án.")
        page.locator("#username").fill("aq_viewer")
        page.locator("#password").fill(dotenv_values(ROOT / ".env")["AQ_VIEWER_PASSWORD"])
        page.locator("input[type=submit],button[type=submit]").first.click()

        def capture(response):
            if "/api/v1/chart/data" not in response.url or response.request.method != "POST":
                return
            form = json.loads(parse_qs(urlsplit(response.url).query).get("form_data", ["{}"])[0])
            payload = response.request.post_data_json or {}
            identifier = form.get("slice_id") or (payload.get("form_data") or {}).get("slice_id")
            if identifier is None or int(identifier) not in expected:
                return
            body = response.json()
            blocks = body.get("result", [])
            results[int(identifier)] = {
                "status": response.status,
                "rows": sum(len(item.get("data", [])) for item in blocks),
                "error": bool(body.get("message") or body.get("error") or any(item.get("error") for item in blocks)),
            }

        page.on("response", capture)
        page.goto(spec["url"])
        page.wait_for_selector(".dashboard-component-chart-holder", timeout=60000)
        for chart in page.locator(".dashboard-component-chart-holder").all():
            chart.scroll_into_view_if_needed()
            page.wait_for_timeout(200)
        for _ in range(240):
            if expected <= set(results):
                break
            page.wait_for_timeout(250)
        page.evaluate("window.scrollTo(0,0)")
        screenshot = out / f"intelligence-{namespace}.png"
        page.screenshot(path=str(screenshot), full_page=True)
        width = page.locator("body").evaluate("e=>[e.scrollWidth,innerWidth]")
        alerts = page.locator(".alert-danger,.ant-alert-error,.alert-error").count()
        missing_titles = [title for title in spec.get('display_titles', {}).values()
                          if not page.get_by_role('link', name=title, exact=True).count()]
        banner = page.locator('h1').filter(has_text='Hanoi Air Quality').first.evaluate('''h => {
            const holder = h.closest('.dashboard-component-chart-holder');
            const box = holder.getBoundingClientRect();
            return {height: box.height, clipped: [h, ...holder.querySelectorAll('p')].some(e => {
                const r = e.getBoundingClientRect();
                return r.top < box.top - 1 || r.bottom > box.bottom + 1;
            })};
        }''')
        availability = spec.get('summary', {}).get('availability', [])
        missing_station_names = [item['station_name'] for item in availability if not item['valid']]
        availability_notice = (not missing_station_names or page.get_by_text(
            'Chưa có số đo hợp lệ: ' + ', '.join(missing_station_names), exact=True).count() > 0)
        evidence = {"namespace": namespace, "charts": results, "viewport": width,
                    "alerts": alerts, "missing_titles": missing_titles, "banner": banner,
                    "station_availability": availability, "availability_notice": availability_notice,
                    "screenshot": str(screenshot.relative_to(ROOT))}
        browser.close()
    # Bảng không có hàng có thể hợp lệ; không ép n/model của lần nghiệm thu Mac.
    if set(results) != expected or alerts or width[0] > width[1] or missing_titles or banner['clipped'] or not availability_notice or any(
            item["status"] != 200 or item["error"] for item in results.values()):
        raise RuntimeError(f"Kiểm render chưa đạt: {evidence}")
    target = ROOT / "artifacts/local/intelligence" / f"{namespace}-browser-check.json"
    target.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(evidence, ensure_ascii=False))


if __name__ == "__main__":
    run()
