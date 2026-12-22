"""Phone screenshots of the site: python3 shots.py <site folder> <out folder> [YYYY-MM-DDTHH:MM]

The optional time fakes the phone's clock, to see what the page shows during the trip.
Also fails on page errors, sideways overflow, and a day swipe that does not land.
"""
import functools, http.server, pathlib, sys, threading
from playwright.sync_api import sync_playwright

site, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=site))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_port}/index.html"
errors = []
with sync_playwright() as p:
    try:
        b = p.chromium.launch()
    except Exception:
        b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=True, is_mobile=True, locale="zh-TW")
    ctx.route(lambda u: "127.0.0.1" not in u, lambda r: r.abort())
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errors.append(str(e)))
    if len(sys.argv) > 3:
        pg.clock.install(time=sys.argv[3])
    pg.goto(url); pg.wait_for_timeout(400)
    n = pg.locator("#days button").count()
    pg.screenshot(path=out / "open.png")
    for i in range(n):
        pg.evaluate(f"location.hash='d{i+1}'"); pg.wait_for_timeout(200)
        if pg.locator("#days [aria-current=true]").get_attribute("data-day") != str(i): errors.append(f"day {i+1} did not open")
        if pg.evaluate(f"document.querySelector('#day{i}').scrollWidth > innerWidth"): errors.append(f"day {i+1} is wider than the screen")
        pg.screenshot(path=out / f"d{i+1}.png")
    pg.evaluate("location.hash='d1'"); pg.wait_for_timeout(200)
    pg.locator("#day0 [data-step]").first.click(); pg.wait_for_timeout(500); pg.screenshot(path=out / "sheet.png")
    pg.locator("#sheet [data-close]").click(); pg.wait_for_timeout(400)
    for h in ("stay", "prep"):
        pg.evaluate(f"location.hash='{h}'"); pg.wait_for_timeout(200); pg.screenshot(path=out / f"{h}.png")
    b.close()
print("\n".join(errors) or f"ok: {n} days, screenshots in {out}")
sys.exit(bool(errors))
