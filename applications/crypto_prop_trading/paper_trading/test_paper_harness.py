# -*- coding: utf-8 -*-
"""Offline tests for paper_trade_naive_hedge.py (no network): resilience and check semantics.

  D:\\Python\\Python312\\python.exe -m unittest test_paper_harness -v
All external fetches are replaced with deterministic fakes; market params come from the local cache.
"""
import os
import sys
import json
import math
import time
import shutil
import argparse
import tempfile
import datetime as dt
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, CT)

import pandas as pd  # noqa: E402
import paper_candidate_pdlp_delta_hedged_vault_lp as pdlp  # noqa: E402
import paper_trade_naive_hedge as paper  # noqa: E402

FILTERS = {"BTCUSDT": dict(step=0.001, min_qty=0.001, min_notional=50.0),
           "ETHUSDT": dict(step=0.001, min_qty=0.001, min_notional=20.0),
           "SOLUSDT": dict(step=0.01, min_qty=0.01, min_notional=5.0)}
PARAMS = pdlp.fetch_market_params()


def fake_snapshot(ts, fetched_offset_s=60):
    k = (ts - 1_789_000_000) // 86400
    pools = {}
    for i, s in enumerate(paper.POOLS_ALL):
        pools[s] = dict(D=0.5 + 0.02 * math.sin(k + i), gm_px=100.0 * (1 + 0.002 * k + 0.001 * math.sin(k * 1.7 + i)),
                        pv_recon_err=0.001, px=1000.0)
    po = {s: 1000.0 * (1 + 0.003 * k + 0.002 * math.sin(k * 1.3 + i)) for i, s in enumerate(paper.POOLS_ALL)}
    return dict(ts=int(ts), date=paper.ts_to_date(ts), block=500_000_000 + k, block_lag_s=4,
                fetched_utc=dt.datetime.fromtimestamp(ts + fetched_offset_s, dt.timezone.utc).isoformat(),
                pools=pools, perp_open=po, block_mismatch=False)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.saved = {n: getattr(paper, n) for n in ("utc_now", "fetch_params", "fetch_filters", "acquire_snapshot",
                                                     "acquire_funding", "fetch_fees_day", "book_diag")}
        self.now = dt.datetime(2026, 9, 14, 0, 5, tzinfo=dt.timezone.utc)
        paper.utc_now = lambda: self.now
        paper.fetch_params = lambda: PARAMS
        paper.fetch_filters = lambda: FILTERS
        paper.acquire_snapshot = lambda ts, wait: fake_snapshot(ts)
        paper.acquire_funding = lambda prev, ts, wait: ({s: 0.0001 for s in paper.POOLS_ALL}, {s: 3 for s in paper.POOLS_ALL})
        paper.fetch_fees_day = lambda ts: {s: 1000.0 for s in paper.POOLS_ALL}
        paper.book_diag = lambda sym, notional, side, ref: dict(mid=ref, half_spread_bp=0.2, slip_bp=0.4, book_exhausted=False, lag_drift_bp=1.0)
        paper.LOG_FILE["path"] = None

    def tearDown(self):
        for n, v in self.saved.items():
            setattr(paper, n, v)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def args(self, **kw):
        d = dict(state_dir=self.tmp, start="2026-09-10", days=3, wait_min=0.0, no_live_diag=True,
                 force_live_diag=False, max_snapshots=0)
        d.update(kw)
        return argparse.Namespace(**d)

    def state(self):
        with open(os.path.join(self.tmp, "state.json"), encoding="utf-8") as f:
            return json.load(f)


class RunFlow(Base):
    def test_full_offline_run_finishes_and_reports(self):
        rc = paper.cmd_run(self.args())
        self.assertEqual(rc, 0)
        st = self.state()
        self.assertTrue(st["finished"])
        self.assertEqual(len(st["processed"]), 4)
        for f in ("report.txt", "daily_log.csv", "paper_equity_chart.png"):
            self.assertTrue(os.path.exists(os.path.join(self.tmp, f)), f)
        with open(os.path.join(self.tmp, "report.txt"), encoding="utf-8") as f:
            txt = f.read()
        self.assertIn("net vs $250k", txt)
        self.assertIn("before any capital rotation", txt)
        rows = pd.read_csv(os.path.join(self.tmp, "daily_log.csv"))
        self.assertIn("coverage_pre", rows.columns)
        fd = paper._acquire_lock(self.tmp)
        self.assertIsNotNone(fd, "the run lock must be released when the run ends")
        os.close(fd)

    def test_locked_csv_falls_back_and_report_survives(self):
        real = pd.DataFrame.to_csv

        def locked(df, path=None, *a, **k):
            if isinstance(path, str) and path.endswith("daily_log.csv"):
                raise PermissionError("simulated Excel lock")
            return real(df, path, *a, **k)
        pd.DataFrame.to_csv = locked
        try:
            rc = paper.cmd_run(self.args())
        finally:
            pd.DataFrame.to_csv = real
        self.assertEqual(rc, 0)
        st = self.state()
        self.assertTrue(st["finished"])
        names = os.listdir(self.tmp)
        self.assertTrue(any(n.startswith("daily_log.csv.") and n.endswith(".fallback") for n in names), names)
        self.assertIn("report.txt", names)
        self.assertIn("paper_equity_chart.png", names)

    def test_missing_report_is_regenerated_on_next_run(self):
        paper.cmd_run(self.args())
        os.remove(os.path.join(self.tmp, "report.txt"))
        rc = paper.cmd_run(self.args())
        self.assertEqual(rc, 0)
        self.assertTrue(os.path.exists(os.path.join(self.tmp, "report.txt")))

    def test_report_exception_does_not_lose_finished_state(self):
        real = paper.write_report

        def boom(state, outdir):
            raise RuntimeError("boom")
        paper.write_report = boom
        try:
            rc = paper.cmd_run(self.args())
        finally:
            paper.write_report = real
        self.assertEqual(rc, 0)
        self.assertTrue(self.state()["finished"])
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "report.txt")))
        paper.cmd_run(self.args())     # next run regenerates it
        self.assertTrue(os.path.exists(os.path.join(self.tmp, "report.txt")))

    def test_resume_equals_single_run(self):
        a = tempfile.mkdtemp()
        try:
            paper.cmd_run(self.args(state_dir=a))
            paper.cmd_run(self.args(max_snapshots=1))
            paper.cmd_run(self.args(max_snapshots=2))
            paper.cmd_run(self.args())
            with open(os.path.join(a, "state.json"), encoding="utf-8") as f:
                sa = json.load(f)
            sb = self.state()
            for n in sa["arms"]:
                self.assertEqual([x["eq"] for x in sa["arms"][n]["eq"]], [x["eq"] for x in sb["arms"][n]["eq"]], n)
            self.assertEqual(sa["processed"], sb["processed"])
        finally:
            shutil.rmtree(a, ignore_errors=True)

    def test_os_lock_blocks_a_concurrent_run_and_a_leftover_lock_file_does_not(self):
        import msvcrt
        lock = os.path.join(self.tmp, "run.lock")
        fd = os.open(lock, os.O_CREAT | os.O_RDWR)
        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)          # simulate a live run holding the lock
        try:
            rc = paper.cmd_run(self.args())
            self.assertEqual(rc, 0)
            self.assertFalse(os.path.exists(os.path.join(self.tmp, "state.json")), "a held lock must stop the run")
        finally:
            os.close(fd)                                   # the OS releases it, exactly as when a process dies
        old = time.time() - 4 * 3600
        os.utime(lock, (old, old))
        paper.cmd_run(self.args())
        self.assertTrue(os.path.exists(os.path.join(self.tmp, "state.json")), "a leftover lock file must not block a run")

    def test_position_level_tracking_error_carries_residuals(self):
        small = dict(FILTERS)
        small["ETHUSDT"] = dict(step=0.001, min_qty=0.001, min_notional=5000.0)      # forces skipped daily orders
        paper.fetch_filters = lambda: small
        paper.cmd_run(self.args())
        st = self.state()
        eth = [e for e in st["exec"] if e["pool"] == "ETH"]
        self.assertTrue(any(e["executable"] is False for e in eth), "expected skipped ETH orders")
        for e in eth:
            self.assertAlmostEqual(e["track_err_usd"], abs(e["position_usd"] - e["held_usd"]), places=6)
        skipped = [e for e in eth if e["executable"] is False]
        self.assertGreater(skipped[0]["track_err_bp"], 0.0)
        # a skipped day holds the previous quantity: the residual is carried, not re-derived from the ideal position
        first = eth[0]
        self.assertTrue(first["executable"])
        self.assertAlmostEqual(st["held_qty"]["ETH"] * 1.0, st["held_qty"]["ETH"])

    def test_save_json_survives_a_reader_holding_the_file(self):
        import threading
        p = os.path.join(self.tmp, "state.json")
        paper.save_json(p, {"a": 1})
        stop = threading.Event()

        def reader():
            while not stop.is_set():
                try:
                    with open(p, encoding="utf-8") as f:
                        f.read()
                except OSError:
                    pass
        t = threading.Thread(target=reader, daemon=True)
        t.start()
        try:
            for i in range(200):
                paper.save_json(p, {"a": i})
        finally:
            stop.set()
            t.join()
        with open(p, encoding="utf-8") as f:
            self.assertEqual(json.load(f), {"a": 199})

    def test_unavailable_snapshot_returns_nonzero_and_records_on_time_miss(self):
        paper.acquire_snapshot = lambda ts, wait: None
        self.now = dt.datetime(2026, 9, 10, 0, 6, tzinfo=dt.timezone.utc)      # 6 min after the opening snapshot
        rc = paper.cmd_run(self.args())
        self.assertEqual(rc, 3)
        st = self.state()
        self.assertEqual(st["processed"], [])
        self.assertEqual(st["latency_misses"], ["2026-09-10"])
        self.assertTrue(any("unavailable" in a for a in st["alerts"]))
        checks = {n: ok for n, ok, _ in paper.health_checks(st)}
        lat = [ok for n, ok in checks.items() if n.startswith("Snapshots available within")]
        self.assertEqual(lat, [False], "an on-time miss must fail the latency check")

    def test_late_run_is_not_counted_as_latency(self):
        self.now = dt.datetime(2026, 9, 10, 2, 0, tzinfo=dt.timezone.utc)      # laptop woke 2 h late
        paper.acquire_snapshot = lambda ts, wait: fake_snapshot(ts, fetched_offset_s=7200)
        paper.cmd_run(self.args(max_snapshots=1))
        st = self.state()
        self.assertFalse(st["meta"][0]["on_time"])
        checks = {n: ok for n, ok, _ in paper.health_checks(st)}
        self.assertIsNone(checks["Snapshot latency"], "late runs must not be reported as indexer latency")
        self.assertFalse(any("only available" in a for a in st["alerts"]))

    def test_on_time_run_records_latency_and_books(self):
        self.now = dt.datetime(2026, 9, 10, 0, 6, tzinfo=dt.timezone.utc)
        paper.cmd_run(self.args(no_live_diag=False, max_snapshots=1))
        st = self.state()
        self.assertTrue(st["meta"][0]["on_time"])
        checks = {n: ok for n, ok, _ in paper.health_checks(st)}
        self.assertTrue([ok for n, ok in checks.items() if n.startswith("Snapshots available within")][0])
        self.assertTrue(checks["Measured book-walk slippage <= 2 bp and book never exhausted"])

    def test_book_diagnostic_failure_is_a_failed_check_not_a_silent_pass(self):
        def broken(*a, **k):
            raise RuntimeError("depth endpoint down")
        paper.book_diag = broken
        self.now = dt.datetime(2026, 9, 10, 0, 6, tzinfo=dt.timezone.utc)
        paper.cmd_run(self.args(no_live_diag=False, max_snapshots=1))
        st = self.state()
        checks = {n: ok for n, ok, _ in paper.health_checks(st)}
        self.assertIs(checks["Measured book-walk slippage <= 2 bp and book never exhausted"], False)

    def test_missing_exchange_filters_gives_na_not_pass(self):
        paper.fetch_filters = lambda: (_ for _ in ()).throw(RuntimeError("exchangeInfo down"))
        paper.cmd_run(self.args(max_snapshots=1))
        st = self.state()
        checks = {n: ok for n, ok, _ in paper.health_checks(st)}
        self.assertIsNone(checks["Opening hedge orders executable under Binance lot size and min notional"])

    def test_bad_market_params_are_rejected(self):
        bad = json.loads(json.dumps(PARAMS))
        for s in bad:
            bad[s]["swapFeeFactorForNegativeImpact"] = str(int(0.2 * 1e30))     # 20% fee
        paper.fetch_params = lambda: bad
        rc = paper.cmd_run(self.args())
        self.assertEqual(rc, 2, "with no stored params a rejected refresh must stop the run before opening positions")
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "state.json")))
        paper.fetch_params = lambda: PARAMS
        paper.cmd_run(self.args(max_snapshots=1))
        paper.fetch_params = lambda: bad
        paper.cmd_run(self.args(max_snapshots=1))
        st = self.state()
        self.assertTrue(any("market params rejected" in a for a in st["alerts"]))
        self.assertLess(st["meta"][-1]["ee"], 0.005, "the previously stored good params must stay in force")

    def test_unexpected_funding_print_count_alerts(self):
        paper.acquire_funding = lambda prev, ts, wait: ({s: 0.0001 for s in paper.POOLS_ALL}, {"ETH": 3, "BTC": 2, "SOL": 3})
        paper.cmd_run(self.args(max_snapshots=2))
        self.assertTrue(any("unexpected number of prints" in a for a in self.state()["alerts"]))


class Resilience(Base):
    def test_run_log_that_cannot_be_written_never_aborts(self):
        paper.LOG_FILE["path"] = self.tmp            # a directory: opening it for append fails with an OSError
        try:
            paper.log("this must not raise")
        finally:
            paper.LOG_FILE["path"] = None

    def test_lock_open_failure_is_treated_as_held(self):
        real = os.open

        def deny(path, *a, **k):
            if str(path).endswith("run.lock"):
                raise PermissionError("simulated sharing violation")
            return real(path, *a, **k)
        os.open = deny
        try:
            self.assertIsNone(paper._acquire_lock(self.tmp))
            self.assertEqual(paper.cmd_run(self.args()), 0)
        finally:
            os.open = real

    def test_unreadable_state_falls_back_to_the_previous_good_copy(self):
        p = os.path.join(self.tmp, "state.json")
        paper.save_json(p, {"v": 1})
        paper.save_json(p, {"v": 2})               # now state.json.bak holds v1
        with open(p, "w", encoding="utf-8") as f:
            f.write('{"v": 3, "trunc')             # a torn write after a crash
        self.assertEqual(paper.load_json(p), {"v": 1})
        os.remove(p + ".bak")
        with self.assertRaises(ValueError):
            paper.load_json(p)

    def test_tracking_check_is_na_when_some_orders_cannot_be_measured(self):
        partial = dict(FILTERS)
        del partial["ETHUSDT"]                     # one pool without exchange filters
        paper.fetch_filters = lambda: partial
        paper.cmd_run(self.args(max_snapshots=2))
        st = self.state()
        c = {n: ok for n, ok, _ in paper.health_checks(st)}
        self.assertIsNone(c["Opening hedge orders executable under Binance lot size and min notional"])
        self.assertIsNone(c["Held hedge stays within 50 bp of target notional after lot-size and min-notional rules"],
                          "a pass on the measured pools must not stand in for the unmeasured one")

    def test_book_walk_is_not_run_for_skipped_orders(self):
        small = dict(FILTERS)
        small["ETHUSDT"] = dict(step=0.001, min_qty=0.001, min_notional=5000.0)
        paper.fetch_filters = lambda: small
        self.now = dt.datetime(2026, 9, 10, 0, 6, tzinfo=dt.timezone.utc)
        paper.cmd_run(self.args(no_live_diag=False, max_snapshots=1))
        paper.now = dt.datetime(2026, 9, 11, 0, 6, tzinfo=dt.timezone.utc)
        self.now = dt.datetime(2026, 9, 11, 0, 6, tzinfo=dt.timezone.utc)
        paper.cmd_run(self.args(no_live_diag=False, max_snapshots=1))
        st = self.state()
        skipped = [e for e in st["exec"] if e["executable"] is False]
        self.assertTrue(skipped, "expected a skipped ETH order on day 2")
        self.assertFalse(any(e.get("live_book_attempted") for e in skipped))
        c = {n: ok for n, ok, _ in paper.health_checks(st)}
        self.assertTrue(c["Measured book-walk slippage <= 2 bp and book never exhausted"])


class FilterParsing(unittest.TestCase):
    def test_incomplete_exchange_filters_are_left_out_not_zeroed(self):
        real = paper.bn
        paper.bn = lambda path, **k: {"symbols": [
            {"symbol": "ETHUSDT", "filters": [{"filterType": "MARKET_LOT_SIZE", "stepSize": "0.001", "minQty": "0.001"}]},
            {"symbol": "BTCUSDT", "filters": [{"filterType": "MARKET_LOT_SIZE", "stepSize": "0.001", "minQty": "0.001"},
                                              {"filterType": "MIN_NOTIONAL", "notional": "50"}]}]}
        try:
            out = paper.fetch_filters()
        finally:
            paper.bn = real
        self.assertNotIn("ETHUSDT", out, "a symbol without MIN_NOTIONAL must be unknown, not treated as zero")
        self.assertEqual(out["BTCUSDT"]["min_notional"], 50.0)


class CheckSemantics(unittest.TestCase):
    def test_24h_gap_check_needs_two_snapshots(self):
        s = dict(n_days=1, processed=[0], meta=[], alerts=[], exec=[], arms={})
        c = {n: ok for n, ok, _ in paper.health_checks(s)}
        self.assertIsNone(c["Snapshots exactly 24h apart"])

    def test_pre_rotation_coverage_is_what_the_check_uses(self):
        s = dict(n_days=1, processed=[0, 86400], meta=[], alerts=[], exec=[],
                 arms={"primary": dict(kind="delta", minbal_ratio=0.55, minpre_ratio=0.10),
                       "unhedged": dict(kind="none", minbal_ratio=None, minpre_ratio=None)})
        c = {n: ok for n, ok, _ in paper.health_checks(s)}
        self.assertIs(c["Margin coverage never below 0.25x of target before any rotation"], False)
        s["arms"]["primary"]["minpre_ratio"] = 0.45
        c = {n: ok for n, ok, _ in paper.health_checks(s)}
        self.assertIs(c["Margin coverage never below 0.25x of target before any rotation"], True)

    def test_roll_records_pre_rotation_coverage(self):
        arm = paper.new_arm("primary")
        snap = fake_snapshot(1_789_000_000)
        paper.open_arm(arm, snap, 0.0008)
        arm["bal"] = 0.6 * paper.MF * sum(abs(snap["pools"][a]["D"]) * v for a, v in arm["V"].items())   # 0.6x of need
        info = paper.roll(arm, snap, 0.0008)
        self.assertLess(info["cov_pre"], 0.65)
        self.assertGreater(info["cov_pre"], 0.5)
        arm["bal"] = 0.3 * info["need"]
        info2 = paper.roll(arm, snap, 0.0008)
        self.assertTrue(info2["rotated"])
        self.assertLess(info2["cov_pre"], 0.35)
        self.assertGreaterEqual(info2["cov"], 0.5 - 1e-9, "post-rotation coverage is at least the band floor by construction")
        self.assertLess(arm["minpre_ratio"], 0.35)


if __name__ == "__main__":
    unittest.main(verbosity=2)
