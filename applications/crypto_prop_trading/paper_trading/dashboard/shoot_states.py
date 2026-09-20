# -*- coding: utf-8 -*-
"""Renders the dashboard in the states a real week produces (running, in progress, overdue, failing checks,
rotation, complete-with-failures, stale server, cold-load failure, bad ?run=) from fixtures derived from the
dry run, drives a real browser, asserts on the DOM and saves screenshots.

  python shoot_states.py --out <dir>
Uses a private server on a free 127.0.0.1 port and a temporary data root; it never touches live/.
"""
import os
import sys
import copy
import json
import shutil
import argparse
import tempfile
import threading
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
PT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import dash_data  # noqa: E402
import server as srv  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name} {detail}", flush=True)


def load_dry():
    with open(os.path.join(PT, "dryrun_20260910", "state.json"), encoding="utf-8") as f:
        return json.load(f)


def truncate(state, k):
    s = copy.deepcopy(state)
    s["processed"] = s["processed"][:k + 1]
    dates = {x["date"] for x in s["arms"]["primary"]["eq"][:k + 1]}
    for a in s["arms"].values():
        a["eq"] = a["eq"][:k + 1]
    for key in ("rows", "exec", "meta"):
        s[key] = [r for r in s[key] if r["date"] in dates]
    s["finished"] = False
    s["liquidation"] = {}
    s["alerts"] = []
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    tmp = tempfile.mkdtemp()
    dash_data.ROOT = tmp
    full = load_dry()
    start = dash_data._start_ts(full)
    clock = {"now": start + 3 * 86400 + 600}
    dash_data.time = types.SimpleNamespace(time=lambda: clock["now"])
    task = {"v": dict(available=True, state="Ready", last_run="2026-09-13T00:05:10Z", next_run="2026-09-14T00:05:00Z", last_result=0)}
    dash_data.task_info = lambda: task["v"]
    srv.LOG_PATH["path"] = None

    def put(state, name="live"):
        d = os.path.join(tmp, name)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "state.json"), "w", encoding="utf-8") as f:
            json.dump(state, f)
        with open(os.path.join(d, "run_log.txt"), "w", encoding="utf-8") as f:
            f.write("[fixture] run log line 1\n[fixture] run log line 2\n")
        srv._OV_CACHE.clear()

    httpd = srv.Server(("127.0.0.1", 0), srv.Handler)
    port = httpd.server_address[1]
    th = threading.Thread(target=httpd.serve_forever, daemon=True)
    th.start()
    base = f"http://127.0.0.1:{port}"
    print("fixture server on", base)

    with sync_playwright() as p:
        browser = p.chromium.launch()

        def shot(name, url="/?run=live", w=1440, hgt=900, scheme="light", full_page=True):
            ctx = browser.new_context(viewport=dict(width=w, height=hgt), color_scheme=scheme)
            page = ctx.new_page()
            errs = []
            page.on("console", lambda m: errs.append(m.text) if m.type in ("error", "warning") else None)
            page.on("pageerror", lambda e: errs.append(str(e)))
            page.goto(base + url, wait_until="networkidle")
            page.wait_for_selector("#banner .pill", timeout=15000)
            page.wait_for_timeout(500)
            page.screenshot(path=os.path.join(a.out, name + ".png"), full_page=full_page)
            return ctx, page, errs

        # 1. running, 3 settled days
        put(truncate(full, 3))
        ctx, page, errs = shot("state_running")
        check("running: pill says Running", "Running" in page.locator("#banner .pill").inner_text())
        check("running: 3 of 10 settled", "3 of 10" in page.locator("#cards").inner_text())
        check("running: scheduler OK", "OK" in page.locator("#cards").inner_text())
        check("running: no console errors", not errs, str(errs)[:200])
        check("running: arms table shows a net-vs-$250k column", "Net vs $250k now" in page.locator("#arms").inner_text())
        ctx.close()

        # 2. a run is in progress (00:10 UTC, snapshot not yet published)
        clock["now"] = start + 4 * 86400 + 600
        srv._OV_CACHE.clear()
        task["v"] = dict(available=True, state="Running", last_run="2026-09-14T00:05:00Z", next_run="2026-09-14T02:05:00Z", last_result=267009)
        ctx, page, errs = shot("state_in_progress", full_page=False)
        check("in progress: countdown card says In progress", page.locator("#countdown").inner_text() == "In progress", page.locator("#countdown").inner_text())
        check("in progress: banner still Running (not Attention)", "Running" in page.locator("#banner .pill").inner_text())
        check("in progress: scheduler check is not a failure", "Fail" not in page.locator("#health").inner_text().split("Scheduler task")[0][-40:] and "Error" not in page.locator("#cards").inner_text())
        ctx.close()

        # 3. overdue: three hours after the snapshot with no data
        clock["now"] = start + 4 * 86400 + 3 * 3600
        srv._OV_CACHE.clear()
        task["v"] = dict(available=True, state="Ready", last_run="2026-09-14T00:05:00Z", next_run="2026-09-14T06:05:00Z", last_result=3)
        ctx, page, errs = shot("state_overdue", full_page=False)
        check("overdue: pill says Attention", "Attention" in page.locator("#banner .pill").inner_text())
        check("overdue: banner names the overdue snapshot", "overdue" in page.locator("#banner .txt").inner_text().lower())
        check("overdue: scheduler exit code 3 is explained", "unavailable" in page.locator("#health").inner_text())
        check("overdue: countdown shows the next retry, not a negative overdue counter", ":" in page.locator("#countdown").inner_text() and "Overdue" not in page.locator("#countdown").inner_text(), page.locator("#countdown").inner_text())
        ctx.close()

        # 4. failing checks + rotation event
        s = truncate(full, 3)
        s["alerts"] = ["2026-09-12 ETH: pool delta 0.900 outside [0.25,0.75]"]
        s["latency_misses"] = ["2026-09-12"]
        s["arms"]["primary"]["n_tx"] = 1
        s["arms"]["primary"]["minpre_ratio"] = 0.31
        for r in s["rows"]:
            if r["arm"] == "primary" and r["date"] == "2026-09-12":
                r["rotated"] = True
                r["coverage_pre"] = 0.31
        put(s)
        clock["now"] = start + 3 * 86400 + 600
        task["v"] = dict(available=True, state="Ready", last_run="2026-09-13T00:05:10Z", next_run="2026-09-14T00:05:00Z", last_result=0)
        ctx, page, errs = shot("state_failing_and_rotation")
        check("failing: banner is Attention with the failing-check count", "Attention" in page.locator("#banner .pill").inner_text() and "health check" in page.locator("#banner .txt").inner_text())
        check("failing: a Fail pill is listed", "Fail" in page.locator("#health").inner_text())
        check("failing: the alert is listed", "pool delta" in page.locator("#alerts").inner_text())
        check("failing: rotation is visible in the arms table", ">0" not in page.locator("#arms").inner_text() and "1" in page.locator("#arms").inner_text())
        ctx.close()

        # 5. complete with a failing check
        done = load_dry()
        done["finished"] = True
        done["alerts"] += ["2026-09-12 ETH: pool delta 0.900 outside [0.25,0.75]"]
        put(done)
        clock["now"] = start + 20 * 86400
        ctx, page, errs = shot("state_complete_with_failures", full_page=False)
        check("complete+failures: not a green Complete", "Complete" not in page.locator("#banner .pill").inner_text() and "COMPLETE with" in page.locator("#banner .txt").inner_text())
        check("complete: net-after-exit column is populated", "-$150" in page.locator("#arms").inner_text().replace("−", "-"))
        ctx.close()

        # 5b. waiting for the opening snapshot while the scheduler task has already crashed: must not read WAITING
        import datetime as _dt
        live_start = int(_dt.datetime.strptime(dash_data.LIVE_START, "%Y-%m-%d").replace(tzinfo=_dt.timezone.utc).timestamp())
        shutil.rmtree(os.path.join(tmp, "live"))
        srv._OV_CACHE.clear()
        clock["now"] = live_start + 20 * 60
        task["v"] = dict(available=True, state="Ready", last_run=dash_data._iso(live_start + 300), next_run="2026-09-21T02:05:00Z", last_result=1)
        ctx, page, errs = shot("state_waiting_but_crashed", full_page=False)
        check("waiting+crashed: banner is Attention, not Waiting", "Attention" in page.locator("#banner .pill").inner_text(), page.locator("#banner").inner_text()[:80])
        check("waiting+crashed: the card does not claim a run is in progress", page.locator("#countdown").inner_text() != "In progress")
        ctx.close()
        task["v"] = dict(available=True, state="Ready", last_run="2026-09-13T00:05:10Z", next_run="2026-09-14T00:05:00Z", last_result=0)
        clock["now"] = start + 3 * 86400 + 600
        put(truncate(full, 3))

        # 5c. a run change made while a refresh is still in flight must win
        put(full, "dryrun_x")
        ctx = browser.new_context(viewport=dict(width=1440, height=900))
        page = ctx.new_page()
        page.goto(base + "/?run=live", wait_until="networkidle")
        page.wait_for_selector("#banner .pill")
        def slow(route):
            time.sleep(1.5)
            route.continue_()
        page.route("**/api/overview?run=live*", slow)
        page.evaluate("document.querySelector('#btn-refresh').click()")
        page.locator("#run-select").select_option("dryrun_x")
        page.wait_for_timeout(3500)
        check("run change during an in-flight refresh is not reverted", page.locator("#run-select").input_value() == "dryrun_x" and "PREVIEW" in page.locator("#banner .txt").inner_text().upper(),
              page.locator("#banner .txt").inner_text()[:60])
        check("run change: the URL matches what is shown", "run=dryrun_x" in page.url, page.url)
        ctx.close()

        # 6. mobile view of a running state and touch tooltip persistence
        put(truncate(full, 3))
        clock["now"] = start + 3 * 86400 + 600
        ctx, page, errs = shot("state_running_mobile", w=390, hgt=844, full_page=False)
        hs = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        check("mobile: no horizontal page scroll", hs <= 1, f"{hs}px")
        ctx.close()
        ctx = browser.new_context(viewport=dict(width=320, height=700), color_scheme="light")
        page = ctx.new_page()
        page.goto(base + "/?run=live", wait_until="networkidle")
        page.wait_for_selector("#banner .pill")
        hs = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        check("320 px reflow: no horizontal page scroll", hs <= 1, f"{hs}px")
        ctx.close()

        # 7. refresh does not destroy chart interaction state when nothing changed
        ctx = browser.new_context(viewport=dict(width=1440, height=900))
        page = ctx.new_page()
        page.goto(base + "/?run=live", wait_until="networkidle")
        page.wait_for_selector("#eq1 svg.chart")
        page.locator("#eq1 svg.chart").scroll_into_view_if_needed()
        box = page.locator("#eq1 svg.chart").bounding_box()
        page.mouse.move(box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.4)
        page.wait_for_timeout(150)
        before = page.locator("#eq1 .tip").is_visible()
        page.evaluate("document.querySelector('#btn-refresh').click()")
        page.wait_for_timeout(900)
        same_node = page.evaluate("!!document.querySelector('#eq1 svg.chart')")
        check("auto-refresh with unchanged data keeps the chart tooltip", before and page.locator("#eq1 .tip").is_visible() and same_node)
        # legend button keeps keyboard focus after a toggle
        page.locator("#eq1 .legend button").nth(0).focus()
        page.keyboard.press("Enter")
        page.wait_for_timeout(200)
        focused = page.evaluate("document.activeElement && document.activeElement.tagName + ':' + (document.activeElement.textContent || '').trim()")
        check("legend toggle keeps keyboard focus", focused and focused.startswith("BUTTON"), str(focused))
        ctx.close()

        # 8. stale server: the page must say so loudly
        ctx = browser.new_context(viewport=dict(width=1440, height=900))
        page = ctx.new_page()
        page.goto(base + "/?run=live", wait_until="networkidle")
        page.wait_for_selector("#banner .pill")
        page.route("**/api/overview*", lambda route: route.abort())      # what the browser sees when the server is gone
        page.evaluate("document.querySelector('#btn-refresh').click()")
        page.wait_for_timeout(1500)
        alert_visible = page.locator("#alertbar").is_visible()
        check("server down: a visible alert says the data is stale", alert_visible and "stale" in page.locator("#alertbar").inner_text().lower(), page.locator("#alertbar").inner_text()[:120])
        page.screenshot(path=os.path.join(a.out, "state_server_down.png"), full_page=False)
        ctx.close()

        # 9. cold-load failure (malformed state -> 500) and a bad ?run=
        bad = truncate(full, 3)
        del bad["arms"]
        put(bad)
        httpd2 = srv.Server(("127.0.0.1", 0), srv.Handler)
        port2 = httpd2.server_address[1]
        threading.Thread(target=httpd2.serve_forever, daemon=True).start()
        base2 = f"http://127.0.0.1:{port2}"
        ctx = browser.new_context(viewport=dict(width=1440, height=900))
        page = ctx.new_page()
        page.goto(base2 + "/?run=live", wait_until="load", timeout=20000)
        page.wait_for_selector("#banner .pill", timeout=15000)
        page.wait_for_timeout(500)
        txt = page.locator("#banner").inner_text()
        check("cold load with a broken state: an explicit error, not an empty shell", "Could not load" in txt, txt[:120])
        page.screenshot(path=os.path.join(a.out, "state_cold_failure.png"), full_page=False)
        put(truncate(full, 3))
        page.goto(base2 + "/?run=does_not_exist", wait_until="load", timeout=20000)
        page.wait_for_timeout(2500)
        check("unknown ?run= falls back to the live run", "Running" in page.locator("#banner").inner_text() or "Attention" in page.locator("#banner").inner_text(), page.locator("#banner").inner_text()[:80])
        ctx.close()
        httpd2.shutdown()
        browser.close()
    shutil.rmtree(tmp, ignore_errors=True)
    bad = [n for n, ok in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(bad)} passed, {len(bad)} failed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
