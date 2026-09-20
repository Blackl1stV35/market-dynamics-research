# -*- coding: utf-8 -*-
"""Playwright verification of the dashboard: screenshots + console/CSP errors + interaction checks.

  python shoot_dashboard.py --base http://127.0.0.1:8766 --out <dir>
Runs one browser at a time (this laptop has little free RAM).
"""
import os
import sys
import json
import argparse
from playwright.sync_api import sync_playwright


def run(base, out):
    os.makedirs(out, exist_ok=True)
    report = dict(errors=[], checks=[])

    def check(name, ok, detail=""):
        report["checks"].append(dict(name=name, ok=bool(ok), detail=detail))
        print(f"  [{'PASS' if ok else 'FAIL'}] {name} {detail}", flush=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        shots = [
            ("desktop_light_preview", dict(viewport=dict(width=1440, height=900), color_scheme="light"), "dryrun_20260910", True),
            ("desktop_dark_preview", dict(viewport=dict(width=1440, height=900), color_scheme="dark"), "dryrun_20260910", True),
            ("mobile_light_preview", dict(viewport=dict(width=390, height=844), color_scheme="light", device_scale_factor=2, is_mobile=True, has_touch=True), "dryrun_20260910", True),
            ("desktop_light_live_waiting", dict(viewport=dict(width=1440, height=900), color_scheme="light"), "live", False),
        ]
        for name, ctxargs, run_name, full in shots:
            ctx = browser.new_context(**ctxargs)
            page = ctx.new_page()
            msgs = []
            page.on("console", lambda m, msgs=msgs: msgs.append((m.type, m.text)) if m.type in ("error", "warning") else None)
            page.on("pageerror", lambda e, msgs=msgs: msgs.append(("pageerror", str(e))))
            page.goto(f"{base}/?run={run_name}", wait_until="networkidle")
            page.wait_for_selector("#banner .pill", timeout=15000)
            page.wait_for_timeout(600)
            path = os.path.join(out, name + ".png")
            page.screenshot(path=path, full_page=full)
            bad = [m for m in msgs]
            check(f"{name}: no console errors/warnings/CSP violations", not bad, json.dumps(bad)[:300])
            hs = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            check(f"{name}: no horizontal page scroll", hs <= 1, f"overflow {hs}px")
            ctx.close()

        # interaction checks on the desktop preview
        ctx = browser.new_context(viewport=dict(width=1440, height=900), color_scheme="light")
        page = ctx.new_page()
        msgs = []
        page.on("console", lambda m: msgs.append((m.type, m.text)) if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: msgs.append(("pageerror", str(e))))
        page.goto(f"{base}/?run=dryrun_20260910", wait_until="networkidle")
        page.wait_for_selector("#eq1 svg.chart", timeout=15000)
        page.locator("#eq1 svg.chart").scroll_into_view_if_needed()
        page.wait_for_timeout(200)
        box = page.locator("#eq1 svg.chart").bounding_box()
        page.mouse.move(box["x"] + box["width"] * 0.55, box["y"] + box["height"] * 0.4)
        page.wait_for_timeout(200)
        tip_visible = page.locator("#eq1 .tip").is_visible()
        check("hover shows tooltip on equity chart", tip_visible)
        if tip_visible:
            page.screenshot(path=os.path.join(out, "interaction_tooltip.png"), clip=dict(x=max(0, box["x"] - 10), y=max(0, box["y"] - 70), width=box["width"] + 20, height=box["height"] + 100))
        page.mouse.move(5, 5)
        n_series = page.locator("#eq1 path.line").count()
        page.locator("#eq1 .legend button").nth(1).click()
        page.wait_for_timeout(150)
        check("legend click hides a series", page.locator("#eq1 path.line").count() == n_series - 1, f"{n_series} -> {page.locator('#eq1 path.line').count()}")
        page.locator("[data-toggle=eq1]").click()
        page.wait_for_timeout(150)
        check("table toggle shows an accessible data table", page.locator("#eq1 table").count() == 1 and page.locator("#eq1 table[aria-label]").count() == 1)
        page.locator("[data-toggle=eq1]").click()
        page.locator("#btn-theme").click()
        page.wait_for_timeout(150)
        check("theme toggle sets data-theme", page.evaluate("document.documentElement.getAttribute('data-theme')") == "dark")
        page.locator("#run-select").select_option("live")
        page.wait_for_selector("#banner .pill", timeout=10000)
        page.wait_for_timeout(600)
        check("switching run to live shows WAITING", "WAITING" in page.locator("#banner .txt").inner_text().upper(), page.locator("#banner .txt").inner_text())
        check("interaction session had no console errors", not msgs, json.dumps(msgs)[:300])
        ctx.close()
        browser.close()
    with open(os.path.join(out, "shoot_report.json"), "w") as f:
        json.dump(report, f, indent=1)
    return all(c["ok"] for c in report["checks"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8766")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    sys.exit(0 if run(a.base, a.out) else 1)
