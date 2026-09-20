# -*- coding: utf-8 -*-
"""Tests for the paper-test dashboard (stdlib unittest).

  D:\\Python\\Python312\\python.exe -m unittest test_dashboard -v

Covers: health-check parity with the harness, data correctness against state.json, status logic
for waiting / running / attention / complete, and the HTTP security surface (Host validation,
methods, path traversal, run-name validation, CSP, optional login allow-list).
"""
import os
import sys
import json
import copy
import http.client
import shutil
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, PT)
sys.path.insert(0, os.path.dirname(PT))

import dash_data  # noqa: E402
import server as srv  # noqa: E402

DRY = os.path.join(PT, "dryrun_20260910", "state.json")
HAVE_DRY = os.path.isfile(DRY)


def load_dry():
    with open(DRY, encoding="utf-8") as f:
        return json.load(f)


def truncate(state, k):
    """First k+1 snapshots of a state (k settled days), not finished."""
    s = copy.deepcopy(state)
    s["processed"] = s["processed"][:k + 1]
    dates = {x["date"] for x in s["arms"]["primary"]["eq"][:k + 1]}
    for a in s["arms"].values():
        a["eq"] = a["eq"][:k + 1]
    s["rows"] = [r for r in s["rows"] if r["date"] in dates]
    s["exec"] = [e for e in s["exec"] if e["date"] in dates]
    s["meta"] = [m for m in s["meta"] if m["date"] in dates]
    s["finished"] = False
    s["liquidation"] = {}
    return s


@unittest.skipUnless(HAVE_DRY, "dry-run state not present")
class HealthParity(unittest.TestCase):
    """The dashboard's checks must agree with the harness's own health_checks()."""

    @classmethod
    def setUpClass(cls):
        try:
            import paper_trade_naive_hedge as h
        except Exception as e:  # noqa: BLE001
            raise unittest.SkipTest(f"harness import failed: {e}")
        cls.h = h

    def _cmp(self, state):
        harness = {n: ("na" if ok is None else "pass" if ok else "fail") for n, ok, _ in self.h.health_checks(state)}
        now = state["processed"][-1] + 86400 * 30
        dash, _ = dash_data.compute_health(state, now, {})
        dd = {c["name"]: c["status"] for c in dash}
        for name, st in harness.items():
            self.assertIn(name, dd, f"dashboard lacks check: {name}")
            self.assertEqual(dd[name], st, f"status differs for: {name}")
        for name in dd:
            if name not in harness:
                self.assertEqual(name, "Snapshots on schedule")

    def test_thresholds_match(self):
        a = self.h.ALERT
        self.assertEqual((dash_data.DELTA_LO, dash_data.DELTA_HI), (a["delta_lo"], a["delta_hi"]))
        self.assertEqual(dash_data.PV_RECON_ABS, a["pv_recon_abs"])
        self.assertEqual(dash_data.MAX_ABS_DAILY_RET, a["max_abs_daily_ret"])
        self.assertEqual(dash_data.SNAPSHOT_LATENCY_MIN, a["snapshot_latency_min"])
        self.assertEqual(dash_data.MIN_COVERAGE, a["min_coverage"])
        self.assertEqual((dash_data.ROT_LO, dash_data.ROT_HI), (self.h.BAND_LO, self.h.BAND_HI))

    def test_finished_dry_run(self):
        self._cmp(load_dry())

    def test_synthetic_live_and_failing_state(self):
        s = load_dry()
        for m in s["meta"][-2:]:
            m["live_diag"] = True
            m["on_time"] = True
            m["latency_min"] = 12.0
        s["exec"][-1].update(slip_bp=0.8, modeled_slip_bp=0.15, book_exhausted=False, live_book_attempted=True)
        self._cmp(s)
        s2 = copy.deepcopy(s)
        s2["meta"][-1]["latency_min"] = 61.0
        s2["exec"][-1]["slip_bp"] = 3.5
        s2["exec"][0]["track_err_bp"] = 80.0
        s2["alerts"] += ["2026-09-12 ETH: pool delta 0.900 outside [0.25,0.75]", "2026-09-12 primary: |daily return| 3.000% > 2%",
                         "2026-09-12 primary: margin coverage 0.10 < 0.25"]
        s2["arms"]["primary"]["minpre_ratio"] = 0.10
        self._cmp(s2)
        s3 = copy.deepcopy(s)
        s3["latency_misses"] = ["2026-09-19"]
        s3["exec"][-1].pop("slip_bp")
        s3["exec"][0]["first_day"] = True
        s3["exec"][0].pop("executable", None)
        self._cmp(s3)


@unittest.skipUnless(HAVE_DRY, "dry-run state not present")
class DataCorrectness(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self._root = dash_data.ROOT
        dash_data.ROOT = self.tmp
        dash_data._TASK_CACHE.update(t=1e18, v=dict(available=True, state="Ready", last_run=None, next_run=None, last_result=267011))

    def tearDown(self):
        dash_data.ROOT = self._root
        dash_data._TASK_CACHE.update(t=0.0, v=None)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _put(self, name, state, log=None):
        d = os.path.join(self.tmp, name)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "state.json"), "w", encoding="utf-8") as f:
            json.dump(state, f)
        if log is not None:
            with open(os.path.join(d, "run_log.txt"), "w", encoding="utf-8") as f:
                f.write(log)

    def test_numbers_match_state(self):
        s = load_dry()
        self._put("dryrun_x", s)
        o = dash_data.overview("dryrun_x", now_ts=s["processed"][-1] + 60)
        for name, arm in s["arms"].items():
            eq = [x["eq"] for x in arm["eq"]]
            self.assertEqual(o["arms"][name]["equity"], eq)
            self.assertAlmostEqual(o["arms"][name]["summary"]["total_return"], eq[-1] / eq[0] - 1.0, places=12)
            self.assertEqual(o["arms"][name]["summary"]["rotations"], arm["n_tx"])
        prim = [x["eq"] for x in s["arms"]["primary"]["eq"]]
        self.assertEqual(len(o["pnl"]), len(prim) - 1)
        for i, row in enumerate(o["pnl"]):
            self.assertAlmostEqual(row["net"], prim[i + 1] - prim[i], places=6, msg=f"net P&L must equal equity change on {row['date']}")
        self.assertEqual(o["status"], "preview")
        self.assertEqual(len(o["delta_dates"]), len(prim))
        json.dumps(o, allow_nan=False)

    def test_status_progression(self):
        full = load_dry()
        start = dash_data._start_ts(full)
        # waiting: live has no state yet
        import datetime as dt
        live_start = int(dt.datetime.strptime(dash_data.LIVE_START, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp())
        o = dash_data.overview("live", now_ts=live_start - 3600)
        self.assertEqual(o["status"], "waiting")
        self.assertGreater(o["schedule"]["seconds_to_next"], 0)
        o = dash_data.overview("live", now_ts=live_start + 40 * 60)
        self.assertEqual(o["status"], "waiting", "inside the 45-minute grace period the opening snapshot is not overdue")
        o = dash_data.overview("live", now_ts=live_start + 46 * 60)
        self.assertEqual(o["status"], "attention", "opening snapshot 46 minutes late must raise attention")
        # running with 3 settled days, next snapshot not yet due
        s3 = truncate(full, 3)
        self._put("live", s3, log="a\nb\n")
        now = start + 3 * 86400 + 600
        o = dash_data.overview("live", now_ts=now)
        self.assertEqual(o["status"], "running")
        self.assertIn("3 of", o["status_text"])
        self.assertTrue(all(c["status"] != "fail" for c in o["health"] if c["name"] == "Snapshots on schedule"))
        self.assertEqual(o["schedule"]["next_snapshot_utc"][:10], dash_data._date(start + 4 * 86400))
        self.assertEqual(o["log_tail"], ["a", "b"])
        # attention: the day-4 snapshot is now 50 minutes overdue
        o = dash_data.overview("live", now_ts=start + 4 * 86400 + 50 * 60)
        self.assertEqual(o["status"], "attention")
        self.assertTrue(any("overdue" in a for a in o["alerts"]))
        # just inside the grace period: not yet overdue
        o = dash_data.overview("live", now_ts=start + 4 * 86400 + 40 * 60)
        self.assertEqual(o["status"], "running")
        # complete
        done = load_dry()
        done["finished"] = True
        self._put("live", done)
        o = dash_data.overview("live", now_ts=start + 20 * 86400)
        self.assertEqual(o["status"], "complete")
        self.assertIsNone(o["schedule"]["next_run_utc"])

    def test_scheduler_check_semantics(self):
        f = dash_data._task_check
        nxt = "2026-09-21T00:05:00Z"
        self.assertEqual(f(dict(available=True, state="Running", last_result=267009, next_run=nxt), True)["status"], "na", "a running task is not a failure")
        self.assertEqual(f(dict(available=True, state="Ready", last_result=267009, next_run=nxt), True)["status"], "na")
        self.assertEqual(f(dict(available=True, state="Ready", last_result=267011, next_run=nxt), True)["status"], "na")
        self.assertEqual(f(dict(available=True, state="Ready", last_result=None, next_run=nxt), True)["status"], "na")
        self.assertEqual(f(dict(available=True, state="Ready", last_result=0, next_run=nxt), True)["status"], "pass")
        r = f(dict(available=True, state="Ready", last_result=3, next_run=nxt), True)
        self.assertEqual(r["status"], "fail")
        self.assertIn("unavailable", r["detail"])
        r = f(dict(available=True, state="Ready", last_result=267014, next_run=nxt), True)
        self.assertEqual((r["status"], "time limit" in r["detail"]), ("fail", True))
        self.assertEqual(f(dict(available=True, state="Disabled", last_result=0, next_run=nxt), True)["status"], "fail", "a disabled task must not pass")
        r = f(dict(available=True, state="Ready", last_result=0, next_run=None), True)
        self.assertEqual(r["status"], "fail", "no trigger left while the test is unfinished must fail")
        self.assertEqual(f(dict(available=True, state="Ready", last_result=0, next_run=None), True, finished=True)["status"], "pass")
        self.assertIsNone(f(dict(available=True), False))

    def test_banner_status_reflects_failing_checks_and_alerts(self):
        full = load_dry()
        start = dash_data._start_ts(full)
        s3 = truncate(full, 3)
        self._put("live", s3)
        now = start + 3 * 86400 + 600
        o = dash_data.overview("live", now_ts=now)
        self.assertEqual(o["status"], "running")
        s3["alerts"] += ["2026-09-12 ETH: pool delta 0.900 outside [0.25,0.75]"]
        self._put("live", s3)
        o = dash_data.overview("live", now_ts=now)
        self.assertEqual(o["status"], "attention", "a failing check must not leave a green RUNNING banner")
        self.assertIn("1 health check", o["status_text"])
        s3["alerts"] = ["market params rejected: GM entry/exit cost 20.0000% outside (0.0001, 0.005); kept the previous params"]
        self._put("live", s3)
        o = dash_data.overview("live", now_ts=now)
        self.assertEqual(o["status"], "running_alerts", "an alert that is not tied to a check must not leave a plain green pill")
        self.assertIn("1 alert", o["status_text"])
        done = load_dry()
        done["finished"] = True
        done["alerts"] += ["2026-09-12 ETH: pool delta 0.900 outside [0.25,0.75]"]
        self._put("live", done)
        o = dash_data.overview("live", now_ts=start + 20 * 86400)
        self.assertEqual(o["status"], "attention")
        self.assertIn("COMPLETE with", o["status_text"])

    def test_attempt_windows_and_next_attempt(self):
        full = load_dry()
        start = dash_data._start_ts(full)
        s3 = truncate(full, 3)
        self._put("live", s3)
        nxt = start + 4 * 86400                     # the unprocessed snapshot
        ready = dict(available=True, state="Ready", last_run="2026-09-13T00:05:10Z", next_run="2026-09-14T00:05:00Z", last_result=0)
        running = dict(available=True, state="Running", last_run=dash_data._iso(nxt + 305), next_run="2026-09-14T02:05:00Z", last_result=267009)

        def sched(now, task):
            dash_data._TASK_CACHE.update(t=1e18, v=task)
            return dash_data.overview("live", now_ts=now)["schedule"]
        # task Ready: never 'in progress'; the next attempt walks through the four triggers and then the next day
        for now, nxt_att in [(nxt + 60, nxt + 300), (nxt + 600, nxt + 7500), (nxt + 7800, nxt + 21900),
                             (nxt + 30000, nxt + 43500), (nxt + 50000, nxt + 86400 + 300)]:
            o = sched(now, ready)
            self.assertEqual(o["next_attempt_utc"], dash_data._iso(nxt_att), f"now={now - nxt}")
            self.assertIsNone(o["in_progress_since"], f"a Ready task is not in progress (now={now - nxt})")
        # task Running: in progress since the run's own start, whatever the trigger (06:05 and 12:05 included)
        for now in (nxt + 600, nxt + 21900 + 30, nxt + 43500 + 30):
            o = sched(now, dict(running, last_run=dash_data._iso(now - 25)))
            self.assertEqual(o["in_progress_since"], dash_data._iso(now - 25))
        # scheduler unavailable: fallback window, but only for the 00:05 and 02:05 runs
        gone = dict(available=False)
        self.assertEqual(sched(nxt + 600, gone)["in_progress_since"], dash_data._iso(nxt + 300))
        self.assertEqual(sched(nxt + 7800, gone)["in_progress_since"], dash_data._iso(nxt + 7500))
        self.assertIsNone(sched(nxt + 21900 + 30, gone)["in_progress_since"], "the 06:05 retry never waits")
        # after weeks of no progress the card must still point at a real trigger
        o = sched(nxt + 20 * 86400 - 100000, ready)
        self.assertIsNotNone(o["next_attempt_utc"])
        self.assertEqual(o["retry_times"], ["00:05", "02:05", "06:05", "12:05"])

    def test_waiting_and_running_banners_do_not_hide_a_failing_scheduler(self):
        import datetime as dt
        live_start = int(dt.datetime.strptime(dash_data.LIVE_START, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp())
        crashed = dict(available=True, state="Ready", last_run=dash_data._iso(live_start + 300), next_run="2026-09-21T02:05:00Z", last_result=1)
        dash_data._TASK_CACHE.update(t=1e18, v=crashed)
        o = dash_data.overview("live", now_ts=live_start + 20 * 60)          # no state.json yet, 15 min after the crash
        self.assertEqual(o["status"], "attention")
        self.assertIn("uncaught", " ".join(c["detail"] for c in o["health"]))
        self.assertIsNone(o["schedule"]["in_progress_since"], "a crashed run must not show 'In progress'")
        full = load_dry()
        self._put("live", truncate(full, 0))                                   # state exists but no settled day yet
        o = dash_data.overview("live", now_ts=dash_data._start_ts(full) + 20 * 60)
        self.assertEqual(o["status"], "attention")

    def test_net_versus_capital_columns(self):
        s = load_dry()
        self._put("dryrun_x", s)
        o = dash_data.overview("dryrun_x", now_ts=s["processed"][-1] + 60)
        for name, arm in s["arms"].items():
            sm = o["arms"][name]["summary"]
            self.assertAlmostEqual(sm["net_mtm"], arm["eq"][-1]["eq"] - 250000.0, places=6)
            self.assertAlmostEqual(sm["net_final"], s["liquidation"][name]["liquidation_value"] - 250000.0, places=6)

    def test_task_info_is_single_flight(self):
        import time as _t
        calls = []

        class R:
            returncode = 0
            stdout = json.dumps(dict(state="Ready", last="2026-09-20T00:00:00Z", next="2026-09-21T00:05:00Z", result=0))

        def slow_run(*a, **k):
            calls.append(k.get("creationflags"))
            _t.sleep(0.4)
            return R()
        real = dash_data.subprocess.run
        dash_data.subprocess.run = slow_run
        dash_data._TASK_CACHE.update(t=0.0, v=None)
        try:
            ths = [threading.Thread(target=dash_data.task_info) for _ in range(10)]
            [t.start() for t in ths]
            [t.join() for t in ths]
        finally:
            dash_data.subprocess.run = real
            dash_data._TASK_CACHE.update(t=1e18, v=dict(available=True, state="Ready", last_run=None, next_run=None, last_result=267011))
        self.assertEqual(len(calls), 1, "concurrent requests must not each spawn PowerShell")
        self.assertEqual(calls[0], 0x08000000, "the child must not open a console window")

    def test_opening_day_only_does_not_crash(self):
        s1 = truncate(load_dry(), 0)
        self._put("live", s1)
        o = dash_data.overview("live", now_ts=dash_data._start_ts(s1) + 900)
        self.assertEqual(o["pnl"], [])
        self.assertIsNone(o["arms"]["primary"]["summary"]["sd_daily"])
        json.dumps(o, allow_nan=False)

    def test_bad_run_names(self):
        self._put("live", truncate(load_dry(), 2))
        for bad in ("nope", "../live", ""):
            with self.assertRaises(dash_data.UnknownRun):
                dash_data.overview(bad)


class HttpSurface(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        srv.LOG_PATH["path"] = None
        srv.EXTRA_HOSTS.add("kamolpeen.tail47daa1.ts.net")
        cls.httpd = srv.Server(("127.0.0.1", 0), srv.Handler)
        cls.port = cls.httpd.server_address[1]
        cls.t = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.t.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def req(self, method, path, host=None, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        h = {"Host": host or f"127.0.0.1:{self.port}"}
        h.update(headers or {})
        c.request(method, path, headers=h)
        r = c.getresponse()
        body = r.read()
        hdrs = {k.lower(): v for k, v in r.getheaders()}
        c.close()
        return r.status, hdrs, body

    def test_index_and_headers(self):
        st, h, b = self.req("GET", "/")
        self.assertEqual(st, 200)
        self.assertIn(b"Paper Test Monitor", b)
        self.assertIn("default-src 'none'", h["content-security-policy"])
        self.assertNotIn("unsafe-inline", h["content-security-policy"])
        self.assertEqual(h["x-content-type-options"], "nosniff")
        self.assertEqual(h["cache-control"], "no-store")
        for path, ct in (("/static/app.js", "javascript"), ("/static/style.css", "css")):
            st, h, _ = self.req("GET", path)
            self.assertEqual(st, 200)
            self.assertIn(ct, h["content-type"])
        self.assertEqual(self.req("GET", "/healthz")[0], 200)
        self.assertEqual(self.req("HEAD", "/")[0], 200)

    def test_html_has_no_inline_script_or_style(self):
        _, _, b = self.req("GET", "/")
        t = b.decode()
        self.assertNotIn("<style", t)
        self.assertNotIn(" style=", t)
        self.assertNotIn("onclick=", t)
        self.assertEqual(t.count("<script"), 1)
        self.assertIn('src="./static/app.js"', t)

    def test_host_validation(self):
        self.assertEqual(self.req("GET", "/healthz", host="evil.example.com")[0], 421)
        self.assertEqual(self.req("GET", "/healthz", host="127.0.0.1.evil.com")[0], 421)
        self.assertEqual(self.req("GET", "/healthz", host="kamolpeen.tail47daa1.ts.net")[0], 200)
        self.assertEqual(self.req("GET", "/healthz", host="kamolpeen.tail47daa1.ts.net:8444")[0], 200)
        self.assertEqual(self.req("GET", "/healthz", host="localhost:1")[0], 200)
        self.assertEqual(self.req("GET", "/healthz", host="notts.net.evil.com")[0], 421)
        self.assertEqual(self.req("GET", "/healthz", host="other-node.tail47daa1.ts.net")[0], 421, "only the pinned node name is accepted")
        self.assertEqual(self.req("GET", "/healthz", host="attacker.ts.net")[0], 421)

    def test_methods(self):
        for m in ("POST", "PUT", "DELETE", "PATCH", "OPTIONS"):
            st, h, _ = self.req(m, "/api/overview?run=live")
            self.assertEqual(st, 405, m)
            self.assertEqual(h["allow"], "GET, HEAD")

    def test_path_traversal_and_run_names(self):
        for p in ("/static/../server.py", "/static/%2e%2e/server.py", "/..%2fserver.py", "/static/app.js/../../dash_data.py",
                  "/etc/passwd", "//etc/passwd", "/server.py", "/dash_data.py", "/dashboard_access.log"):
            st, _, b = self.req("GET", p)
            self.assertEqual(st, 404, p)
            self.assertNotIn(b"import ", b)
        for q in ("../live", "..%2flive", "live%00", "a" * 65, "live;x", "live/../live", "%2e%2e"):
            self.assertEqual(self.req("GET", "/api/overview?run=" + q)[0], 400, q)
        self.assertEqual(self.req("GET", "/api/overview?run=does_not_exist")[0], 404)

    def test_api_returns_valid_json(self):
        st, h, b = self.req("GET", "/api/runs")
        self.assertEqual(st, 200)
        j = json.loads(b)
        self.assertEqual(j["default"], "live")
        st, _, b = self.req("GET", "/api/overview?run=live")
        self.assertEqual(st, 200)
        o = json.loads(b)
        for k in ("status", "schedule", "health", "arms", "server_utc"):
            self.assertIn(k, o)

    def test_login_allow_list_has_no_local_exemption(self):
        old = srv.ALLOW_LOGINS
        try:
            srv.ALLOW_LOGINS = {"me@example.com"}
            ts = "kamolpeen.tail47daa1.ts.net"
            self.assertEqual(self.req("GET", "/api/runs", host=ts)[0], 403)
            self.assertEqual(self.req("GET", "/api/runs", host=ts, headers={"Tailscale-User-Login": "other@example.com"})[0], 403)
            self.assertEqual(self.req("GET", "/api/runs", host=ts, headers={"Tailscale-User-Login": "Me@Example.com"})[0], 200)
            # the Host header is client-chosen: claiming to be loopback must not skip the check
            self.assertEqual(self.req("GET", "/api/runs", host="127.0.0.1")[0], 403)
            self.assertEqual(self.req("GET", "/api/overview?run=live", host="localhost", headers={"Tailscale-User-Login": "other@example.com"})[0], 403)
            self.assertEqual(self.req("GET", "/", host="127.0.0.1")[0], 403)
            self.assertEqual(self.req("GET", "/static/app.js", host="127.0.0.1")[0], 403)
            self.assertEqual(self.req("GET", "/healthz", host="127.0.0.1")[0], 200, "/healthz carries no data and stays open")
        finally:
            srv.ALLOW_LOGINS = old

    def test_request_bodies_are_refused_and_cannot_smuggle_a_second_request(self):
        import socket
        inner = (b"GET /api/runs HTTP/1.1\r\nHost: 127.0.0.1\r\nTailscale-User-Login: forged@example.com\r\n\r\n")
        for method, path in ((b"GET", b"/healthz"), (b"POST", b"/api/runs")):
            outer = (method + b" " + path + b" HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: " + str(len(inner)).encode() + b"\r\n\r\n")
            with socket.create_connection(("127.0.0.1", self.port), timeout=10) as sk:
                sk.sendall(outer + inner)
                data = b""
                sk.settimeout(3)
                try:
                    while True:
                        chunk = sk.recv(65536)
                        if not chunk:
                            break
                        data += chunk
                except socket.timeout:
                    pass
            self.assertEqual(data.count(b"HTTP/1.1 "), 1, f"{method!r} with a body must yield exactly one response")
            self.assertIn(b"400", data.split(b"\r\n", 1)[0])
            self.assertIn(b"Connection: close", data)
        chunked = (b"POST /api/runs HTTP/1.1\r\nHost: 127.0.0.1\r\nTransfer-Encoding: chunked\r\n\r\n0\r\n\r\n")
        with socket.create_connection(("127.0.0.1", self.port), timeout=10) as sk:
            sk.sendall(chunked)
            sk.settimeout(3)
            self.assertIn(b"400", sk.recv(65536).split(b"\r\n", 1)[0])

    def test_every_connection_serves_exactly_one_request(self):
        import socket
        inner = b"GET /api/runs HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n"
        n = str(len(inner)).encode()
        variants = [b"Content-Length: 0\r\nContent-Length: " + n + b"\r\n",      # duplicate framing header
                    b"X-Bad : y\r\nContent-Length: " + n + b"\r\n",             # malformed header line first
                    b"Content-Length : " + n + b"\r\n"]                          # space before the colon
        for extra in variants:
            raw = b"GET /healthz HTTP/1.1\r\nHost: 127.0.0.1\r\n" + extra + b"\r\n" + inner
            with socket.create_connection(("127.0.0.1", self.port), timeout=10) as sk:
                sk.sendall(raw)
                sk.settimeout(3)
                data = b""
                try:
                    while True:
                        chunk = sk.recv(65536)
                        if not chunk:
                            break
                        data += chunk
                except socket.timeout:
                    self.fail("the server kept the connection open")
            self.assertEqual(data.count(b"HTTP/1.1 "), 1, extra)
            self.assertIn(b"Connection: close", data)

    def test_head_on_a_denied_path_has_no_body(self):
        import socket
        old = srv.ALLOW_LOGINS
        try:
            srv.ALLOW_LOGINS = {"me@example.com"}
            for target, host in ((b"/api/runs", b"127.0.0.1"), (b"/healthz", b"evil.example.com")):
                with socket.create_connection(("127.0.0.1", self.port), timeout=10) as sk:
                    sk.sendall(b"HEAD " + target + b" HTTP/1.1\r\nHost: " + host + b"\r\n\r\n")
                    sk.settimeout(3)
                    data = b""
                    while True:
                        chunk = sk.recv(65536)
                        if not chunk:
                            break
                        data += chunk
                head, _, body = data.partition(b"\r\n\r\n")
                self.assertEqual(body, b"", "a HEAD response must not carry a body")
                self.assertIn(b"Content-Length:", head)
        finally:
            srv.ALLOW_LOGINS = old

    def test_log_lines_cannot_be_forged(self):
        self.assertEqual(srv.clean("a\r\nb\x1b[31m"), "a??b?[31m")
        self.assertLessEqual(len(srv.clean("x" * 1000)), 200)

    def test_trailing_newline_in_run_name_is_rejected(self):
        self.assertEqual(self.req("GET", "/api/overview?run=live%0A")[0], 400)
        self.assertEqual(self.req("GET", "/api/overview?run=live%0D%0A")[0], 400)

    def test_binds_loopback_only(self):
        self.assertEqual(self.httpd.server_address[0], "127.0.0.1")


if __name__ == "__main__":
    unittest.main(verbosity=2)
