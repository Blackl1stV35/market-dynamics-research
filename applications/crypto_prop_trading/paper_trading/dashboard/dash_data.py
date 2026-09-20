# -*- coding: utf-8 -*-
"""Read-only data layer for the paper-test dashboard.  Standard library only.

Reads the harness output (state.json, run_log.txt) and, for scheduler status, the
Windows Task Scheduler.  It never writes anywhere and never touches the network.
The health thresholds below mirror paper_trade_naive_hedge.ALERT; test_dashboard.py
checks the two stay in agreement.
"""
import os
import re
import json
import time
import ctypes
import threading
import datetime as dt
import subprocess
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # .../paper_trading
TASK_NAME = "PaperTest_NaiveHedge_GMLP"
RUN_RE = re.compile(r"^[A-Za-z0-9_\-]{1,64}$")
MAX_STATE_BYTES = 30 * 1024 * 1024

DELTA_LO, DELTA_HI = 0.25, 0.75
PV_RECON_ABS = 0.03
MAX_ABS_DAILY_RET = 0.02
SNAPSHOT_LATENCY_MIN = 45
MIN_COVERAGE = 0.25
TRACK_ERR_BP = 50.0
SLIP_BP = 2.0
ROT_LO, ROT_HI = 0.5, 2.0
RUN_HOUR_OFFSET_S = 300           # first scheduled run is 5 minutes after the 00:00-UTC snapshot
RETRY_OFFSETS = (300, 7500, 21900, 43500)   # 00:05, 02:05, 06:05, 12:05 UTC after the snapshot (register_paper_task.ps1)
CAPITAL = 250000.0
PS_EXE = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
LIVE_START, LIVE_DAYS = "2026-09-21", 7   # mirrors register_paper_task.ps1

class UnknownRun(KeyError):
    pass


ARMS = OrderedDict([
    ("primary", "Primary: real-time delta, 3 pools"),
    ("const050", "Shadow: fixed 0.50 hedge, 3 pools"),
    ("ethbtc", "Shadow: real-time delta, ETH+BTC"),
    ("unhedged", "Reference: unhedged GM, 3 pools"),
])
POOLS = ["ETH", "BTC", "SOL"]


def _iso(ts):
    return dt.datetime.fromtimestamp(int(ts), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _date(ts):
    return dt.datetime.fromtimestamp(int(ts), dt.timezone.utc).strftime("%Y-%m-%d")


def _num(x):
    if x is None:
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v and v not in (float("inf"), float("-inf")) else None


# ----------------------------------------------------------------- runs
def list_runs():
    out = []
    try:
        names = sorted(os.listdir(ROOT))
    except OSError:
        names = []
    have_live = False
    for name in names:
        if not RUN_RE.fullmatch(name):
            continue
        p = os.path.join(ROOT, name, "state.json")
        if os.path.isfile(p):
            out.append(dict(name=name, is_live=(name == "live"), has_data=True, mtime=_iso(os.path.getmtime(p))))
            have_live = have_live or name == "live"
    if not have_live:
        out.insert(0, dict(name="live", is_live=True, has_data=False, mtime=None))
    return out


def default_run(runs):
    return "live"


def _load_state(run):
    p = os.path.join(ROOT, run, "state.json")
    if os.path.getsize(p) > MAX_STATE_BYTES:
        raise ValueError("state.json too large")
    with open(p, encoding="utf-8") as f:
        return json.load(f), os.path.getmtime(p)


def _log_tail(run, n=40):
    p = os.path.join(ROOT, run, "run_log.txt")
    if not os.path.isfile(p):
        return []
    try:
        with open(p, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            f.seek(max(0, size - 65536))
            data = f.read().decode("utf-8", "replace")
    except OSError:
        return []
    return [ln[:400] for ln in data.splitlines()[-n:]]


# ----------------------------------------------------------------- host + scheduler
_TASK_CACHE = {"t": 0.0, "v": None}
_TASK_LOCK = threading.Lock()


def task_info():
    """Windows Task Scheduler status for the paper-test task (cached 45 s, one PowerShell at a time)."""
    now = time.time()
    v = _TASK_CACHE["v"]
    if v is not None and now - _TASK_CACHE["t"] < 45:
        return v
    if not _TASK_LOCK.acquire(blocking=False):      # another request is already refreshing: serve what we have
        return v if v is not None else dict(available=False)
    try:
        ps = ("$i = Get-ScheduledTaskInfo -TaskName '%s' -ErrorAction Stop; "
              "$t = Get-ScheduledTask -TaskName '%s' -ErrorAction Stop; "
              "[pscustomobject]@{state=[string]$t.State; "
              "last=$(if ($i.LastRunTime.Year -gt 2000) { $i.LastRunTime.ToUniversalTime().ToString('o') } else { $null }); "
              "next=$(if ($i.NextRunTime) { $i.NextRunTime.ToUniversalTime().ToString('o') } else { $null }); "
              "result=[int64]$i.LastTaskResult} | ConvertTo-Json -Compress") % (TASK_NAME, TASK_NAME)
        val = dict(available=False)
        try:
            r = subprocess.run([PS_EXE, "-NoProfile", "-NonInteractive", "-Command", ps],
                               capture_output=True, text=True, timeout=20, creationflags=0x08000000)
            if r.returncode == 0 and r.stdout.strip():
                j = json.loads(r.stdout.strip())
                whole = lambda v: re.sub(r"\.\d+Z$", "Z", v) if isinstance(v, str) else v
                val = dict(available=True, state=j.get("state"), last_run=whole(j.get("last")),
                           next_run=whole(j.get("next")), last_result=j.get("result"))
        except (OSError, subprocess.SubprocessError, ValueError):
            pass
        _TASK_CACHE.update(t=time.time(), v=val)
        return val
    finally:
        _TASK_LOCK.release()


def host_info():
    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    try:
        m = MS()
        m.dwLength = ctypes.sizeof(MS)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return dict(ram_free_gb=round(m.ullAvailPhys / 2 ** 30, 2), ram_total_gb=round(m.ullTotalPhys / 2 ** 30, 2),
                    ram_load_pct=int(m.dwMemoryLoad))
    except Exception:  # noqa: BLE001
        return dict(ram_free_gb=None, ram_total_gb=None, ram_load_pct=None)


# ----------------------------------------------------------------- health
def _chk(name, status, detail):
    return dict(name=name, status=status, detail=detail)


def _cov_min(state):
    vals = []
    for a in state["arms"].values():
        if a["kind"] == "none":
            continue
        v = a.get("minpre_ratio")
        if v is None:
            v = a.get("minbal_ratio")
        if v is not None:
            vals.append(v)
    return min(vals) if vals else None


def compute_health(state, now_ts, task):
    checks = []
    n = state["n_days"]
    processed = state["processed"]
    start_ts = _start_ts(state)
    expected = [ts for ts in range(start_ts, start_ts + (n + 1) * 86400, 86400) if ts <= now_ts]
    done = set(processed)
    overdue = [ts for ts in expected if ts + SNAPSHOT_LATENCY_MIN * 60 <= now_ts and ts not in done]
    if state.get("finished"):
        checks.append(_chk("All %d daily snapshots acquired with no gap" % (n + 1),
                           "pass" if len(processed) == n + 1 else "fail", "%d of %d" % (len(processed), n + 1)))
    else:
        checks.append(_chk("Snapshots on schedule", "pass" if not overdue else "fail",
                           "%d of %d due snapshots processed%s" % (
                               len([t for t in expected if t in done]), len(expected),
                               ("; overdue: " + ", ".join(_date(t) for t in overdue)) if overdue else "")))
    gaps = sorted(set(b - a for a, b in zip(processed[:-1], processed[1:])))
    if gaps:
        checks.append(_chk("Snapshots exactly 24h apart", "pass" if all(g == 86400 for g in gaps) else "fail", "gaps=%s" % (gaps,)))
    else:
        checks.append(_chk("Snapshots exactly 24h apart", "na", "needs at least two snapshots"))
    on = [m for m in state.get("meta", []) if m.get("on_time")]
    miss = state.get("latency_misses", [])
    if on or miss:
        worst = max((m["latency_min"] for m in on), default=0.0)
        checks.append(_chk("Snapshots available within %d min of 00:00 UTC when the run starts on time" % SNAPSHOT_LATENCY_MIN,
                           "pass" if (worst <= SNAPSHOT_LATENCY_MIN and not miss) else "fail",
                           "worst %.1f min over %d on-time runs; %d not available within the wait" % (worst, len(on), len(miss))))
    else:
        checks.append(_chk("Snapshot latency", "na", "no on-time run yet (late or backfilled runs are not a latency measure)"))
    alerts = state.get("alerts", [])
    bad_d = [a for a in alerts if "pool delta" in a]
    checks.append(_chk("Pool delta inside [%s,%s] every pool-day" % (DELTA_LO, DELTA_HI),
                       "pass" if not bad_d else "fail", "%d breaches" % len(bad_d)))
    bad_pv = [a for a in alerts if "reconstruction error" in a]
    checks.append(_chk("Pool-value reconstruction error <= %d%%" % round(PV_RECON_ABS * 100),
                       "pass" if not bad_pv else "fail", "%d breaches" % len(bad_pv)))
    ex = state.get("exec", [])
    if ex:
        first = [e for e in ex if e.get("first_day")]
        if first:
            nm = "Opening hedge orders executable under Binance lot size and min notional"
            if any(e.get("executable") is None for e in first):
                checks.append(_chk(nm, "na", "exchange filters unavailable, feasibility not assessed"))
            else:
                checks.append(_chk(nm, "pass" if all(e["executable"] is True for e in first) else "fail",
                                   "%d orders" % len(first)))
        n_skip = sum(1 for e in ex if e.get("executable") is False)
        tr = [e["track_err_bp"] for e in ex if e.get("track_err_bp") is not None]
        unmeasured = [e for e in ex if e.get("track_err_bp") is None]
        if tr or unmeasured:
            nm = "Held hedge stays within %d bp of target notional after lot-size and min-notional rules" % TRACK_ERR_BP
            if unmeasured:
                checks.append(_chk(nm, "na", "%d of %d orders could not be measured (exchange filters unavailable)" % (len(unmeasured), len(ex))))
            else:
                checks.append(_chk(nm, "pass" if max(tr) <= TRACK_ERR_BP else "fail",
                                   "max %.1f bp cumulative; %d of %d daily orders below the executable minimum and skipped, residual carried forward"
                                   % (max(tr), n_skip, len(ex))))
        live_ex = [e for e in ex if e.get("live_book_attempted")]
        if live_ex:
            book = [e for e in live_ex if "slip_bp" in e]
            nm = "Measured book-walk slippage <= %d bp and book never exhausted" % SLIP_BP
            if len(book) < len(live_ex):
                checks.append(_chk(nm, "fail", "book diagnostics missing for %d of %d live orders"
                                   % (len(live_ex) - len(book), len(live_ex))))
            else:
                sl = max(e["slip_bp"] for e in book)
                exh = any(e.get("book_exhausted") for e in book)
                checks.append(_chk(nm, "pass" if (sl <= SLIP_BP and not exh) else "fail",
                                   "max %.2f bp over %d orders" % (sl, len(book))))
    cm = _cov_min(state)
    if cm is not None:
        checks.append(_chk("Margin coverage never below %sx of target before any rotation" % MIN_COVERAGE,
                           "pass" if cm >= MIN_COVERAGE else "fail", "min %.3f" % cm))
    big = [a for a in alerts if "daily return" in a]
    checks.append(_chk("No arm daily return beyond +/-%d%%" % round(MAX_ABS_DAILY_RET * 100),
                       "pass" if not big else "fail", "%d breaches" % len(big)))
    return checks, overdue


HARNESS_EXIT = {1: "uncaught error in the harness", 2: "no usable market parameters",
                3: "a due snapshot or funding window was unavailable; the next trigger retries"}


def _task_check(task, run_is_live, finished=False):
    if not run_is_live:
        return None
    if not task.get("available"):
        return _chk("Scheduler task", "na", "Task Scheduler status unavailable")
    res, state = task.get("last_result"), task.get("state")
    if state == "Disabled":
        return _chk("Scheduler task last result", "fail", "the task is disabled, so no further runs will happen")
    if state == "Running" or res == 267009:
        return _chk("Scheduler task last result", "na", "a run is in progress right now")
    if res == 267011:
        return _chk("Scheduler task last result", "na", "task has not run yet (state %s)" % state)
    if res is None:
        return _chk("Scheduler task last result", "na", "no result reported (state %s)" % state)
    if res == 0:
        if not task.get("next_run") and not finished:
            return _chk("Scheduler task last result", "fail", "last run succeeded but no further trigger is scheduled")
        return _chk("Scheduler task last result", "pass", "0x0, state %s" % state)
    if res == 267014:
        return _chk("Scheduler task last result", "fail", "last run was stopped by the 2 h time limit (state %s)" % state)
    why = HARNESS_EXIT.get(res)
    return _chk("Scheduler task last result", "fail",
                "0x%X%s, state %s" % (res & 0xFFFFFFFF, (": " + why) if why else "", state))


def _start_ts(state):
    return int(dt.datetime.strptime(state["test_start"], "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp())


# ----------------------------------------------------------------- overview
def _arm_summary(arm, liq):
    eq = [x["eq"] for x in arm["eq"]]
    ret = [eq[i] / eq[i - 1] - 1.0 for i in range(1, len(eq))]
    mean = sum(ret) / len(ret) if ret else None
    sd = None
    if len(ret) > 1:
        m = mean
        sd = (sum((r - m) ** 2 for r in ret) / (len(ret) - 1)) ** 0.5
    return dict(start_equity=_num(eq[0]) if eq else None, end_equity=_num(eq[-1]) if eq else None,
                total_return=_num(eq[-1] / eq[0] - 1.0) if eq else None,
                mean_daily=_num(mean), sd_daily=_num(sd), settled_days=len(ret),
                rotations=int(arm.get("n_tx", 0)),
                min_coverage=_num(arm.get("minpre_ratio") if arm.get("minpre_ratio") is not None else arm.get("minbal_ratio")),
                liquidation_value=_num((liq or {}).get("liquidation_value")),
                net_mtm=_num(eq[-1] - CAPITAL) if eq else None,
                net_final=_num((liq or {}).get("liquidation_value") - CAPITAL) if (liq or {}).get("liquidation_value") is not None else None)


def _attempt_info(nxt, now_ts, task=None):
    """Where the harness stands for the earliest unprocessed snapshot: retry times, whether a run is in progress,
    and the next attempt. 'In progress' comes from the scheduler's own task state; the time window is only a
    fallback when that is unavailable, and only for the 00:05 and 02:05 runs (the ones that wait for a snapshot)."""
    task = task or {}
    times = [nxt + 86400 * d + o for d in range(0, 20) for o in RETRY_OFFSETS]
    running = bool(task.get("available")) and (task.get("state") == "Running" or task.get("last_result") == 267009)
    in_prog = None
    if running:
        in_prog = task.get("last_run") or _iso(now_ts)
    elif not task.get("available"):
        grace = SNAPSHOT_LATENCY_MIN * 60 + 300
        waiting_runs = [t for t in times if (t - nxt) % 86400 in (RETRY_OFFSETS[0], RETRY_OFFSETS[1])]
        cands = [t for t in waiting_runs if t <= now_ts < t + grace]
        in_prog = _iso(cands[-1]) if cands else None
    future = [t for t in times if t > now_ts]
    labels = [dt.datetime.fromtimestamp(nxt + o, dt.timezone.utc).strftime("%H:%M") for o in RETRY_OFFSETS]
    return dict(next_attempt_utc=_iso(future[0]) if future else None,
                in_progress_since=in_prog,
                retry_times=labels,
                seconds_to_next=(future[0] - now_ts) if future else None)


def overview(run, now_ts=None):
    now_ts = int(time.time()) if now_ts is None else int(now_ts)
    runs = list_runs()
    names = [r["name"] for r in runs]
    if run not in names:
        raise UnknownRun(run)
    is_live = (run == "live")
    entry = [r for r in runs if r["name"] == run][0]
    if not entry["has_data"]:
        return _waiting_overview(runs, now_ts)
    state, mtime = _load_state(run)
    task = task_info() if is_live else dict(available=False)
    start_ts = _start_ts(state)
    n = state["n_days"]
    end_ts = start_ts + n * 86400
    processed = state["processed"]
    checks, overdue = compute_health(state, now_ts, task)
    finished = bool(state.get("finished"))
    tc = _task_check(task, is_live, finished)
    if tc:
        checks.append(tc)

    nfail = sum(1 for c in checks if c["status"] == "fail")
    nalert = len(state.get("alerts", []))
    tail = (" - %d alert(s)" % nalert) if nalert else ""
    if not is_live:
        status = "preview"
        status_text = "PREVIEW: dry-run data, not the official test" + ((" - %d check(s) failing" % nfail) if nfail else "")
    elif finished:
        if nfail:
            status, status_text = "attention", "COMPLETE with %d failing check(s): review the health list" % nfail
        else:
            status = "complete_alerts" if nalert else "complete"
            status_text = "COMPLETE: all %d settlement days processed%s" % (n, tail)
    elif overdue:
        status, status_text = "attention", "ATTENTION: snapshot overdue (%s)" % ", ".join(_date(t) for t in overdue)
    elif nfail:
        status, status_text = "attention", "ATTENTION: %d health check(s) failing" % nfail
    elif not processed:
        status, status_text = "waiting", "WAITING: opening snapshot %s 00:00 UTC" % state["test_start"]
    else:
        status = "running_alerts" if nalert else "running"
        status_text = "RUNNING: %d of %d settlement days settled%s" % (len(processed) - 1, n, tail)

    nxt = None
    if not finished:
        done_set = set(processed)
        pend = [ts for ts in range(start_ts, end_ts + 1, 86400) if ts not in done_set]
        if pend:
            nxt = pend[0]
    schedule = dict(start=state["test_start"], n_days=n, end_date=_date(end_ts),
                    processed_dates=[_date(t) for t in processed],
                    next_snapshot_utc=_iso(nxt) if nxt else None,
                    next_run_utc=_iso(nxt + RUN_HOUR_OFFSET_S) if nxt else None,
                    next_attempt_utc=None, in_progress_since=None, retry_times=["00:05", "02:05", "06:05", "12:05"],
                    seconds_to_next=None)
    if nxt:
        schedule.update(_attempt_info(nxt, now_ts, task))

    arms_out = OrderedDict()
    for name, label in ARMS.items():
        arm = state["arms"].get(name)
        if not arm:
            continue
        eq = arm["eq"]
        e0 = eq[0]["eq"] if eq else None
        arms_out[name] = dict(
            label=label, kind=arm["kind"], pools=arm["pools"],
            dates=[x["date"] for x in eq], equity=[_num(x["eq"]) for x in eq],
            pct=[_num((x["eq"] / e0 - 1.0) * 100.0) for x in eq] if e0 else [],
            summary=_arm_summary(arm, state.get("liquidation", {}).get(name)))

    rows = state.get("rows", [])
    prim = [r for r in rows if r["arm"] == "primary"]
    settled = [r for r in prim if r.get("ret") is not None]
    pnl = [dict(date=r["date"], lp=_num(r["lp_usd"]), hedge=_num(r["hedge_usd"]), funding=_num(r["funding_usd"]),
                costs=_num(-(r["rebal_cost_usd"] + r["rot_cost_usd"])),
                net=_num(r["lp_usd"] + r["hedge_usd"] + r["funding_usd"] - r["rebal_cost_usd"] - r["rot_cost_usd"]),
                rotated=bool(r.get("rotated"))) for r in settled]
    deltas = {p: [_num(r.get("D_" + p)) for r in prim] for p in POOLS}
    coverage = OrderedDict()
    for name in ("primary", "const050", "ethbtc"):
        rs = [r for r in rows if r["arm"] == name]
        coverage[name] = [_num(r.get("coverage_pre") if r.get("coverage_pre") is not None else r.get("coverage")) for r in rs]
    detail = [dict(date=r["date"], equity=_num(r["eq"]), ret=_num(r.get("ret")), lp=_num(r["lp_usd"]),
                   hedge=_num(r["hedge_usd"]), funding=_num(r["funding_usd"]),
                   costs=_num(r["rebal_cost_usd"] + r["rot_cost_usd"]), coverage=_num(r.get("coverage")),
                   coverage_pre=_num(r.get("coverage_pre")),
                   margin_bal=_num(r.get("margin_bal")), rotated=bool(r.get("rotated")),
                   D={p: _num(r.get("D_" + p)) for p in POOLS}) for r in prim]
    keep = ("date", "pool", "side", "order_usd", "position_usd", "first_day", "executable", "track_err_bp",
            "slip_bp", "modeled_slip_bp", "half_spread_bp", "lag_drift_bp", "book_exhausted")
    execs = [{k: (_num(e[k]) if isinstance(e.get(k), (int, float)) and not isinstance(e.get(k), bool) else e.get(k))
              for k in keep if k in e} for e in state.get("exec", [])]
    meta = [dict(date=m["date"], latency_min=_num(m.get("latency_min")), block_lag_s=m.get("block_lag_s"),
                 live_diag=bool(m.get("live_diag")), on_time=bool(m.get("on_time")), funding_prints=m.get("funding_prints"),
                 fetched_utc=m.get("fetched_utc")) for m in state.get("meta", [])]

    alerts = list(state.get("alerts", []))
    if overdue:
        alerts.append("dashboard: overdue snapshot(s) %s" % ", ".join(_date(t) for t in overdue))
    return dict(
        server_utc=_iso(now_ts), run=dict(name=run, is_live=is_live, state_mtime=_iso(mtime), runs=runs),
        status=status, status_text=status_text, schedule=schedule, task=task, host=host_info(),
        health=checks, alerts=alerts, arms=arms_out, pnl=pnl, deltas=deltas, coverage=coverage,
        delta_dates=[r["date"] for r in prim], detail=detail, exec=execs, meta=meta,
        thresholds=dict(delta_lo=DELTA_LO, delta_hi=DELTA_HI, rot_lo=ROT_LO, rot_hi=ROT_HI, min_cov=MIN_COVERAGE),
        expectation=dict(mean_daily=0.22650874786610742 / 365.0, sd_daily=0.07831002622319755 / (365.0 ** 0.5)),
        log_tail=_log_tail(run))


def _waiting_overview(runs, now_ts):
    """Live run whose first snapshot has not been processed yet (state.json does not exist)."""
    task = task_info()
    start_ts = int(dt.datetime.strptime(LIVE_START, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp())
    checks = []
    overdue = start_ts + SNAPSHOT_LATENCY_MIN * 60 <= now_ts
    checks.append(_chk("Snapshots on schedule", "fail" if overdue else "pass",
                       "opening snapshot %s not processed yet%s" % (LIVE_START, " and overdue" if overdue else "")))
    tc = _task_check(task, True, False)
    if tc:
        checks.append(tc)
    nfail = sum(1 for c in checks if c["status"] == "fail")
    if overdue:
        status, text = "attention", "ATTENTION: opening snapshot overdue"
    elif nfail:
        status, text = "attention", "ATTENTION: %d health check(s) failing" % nfail
    else:
        status, text = "waiting", "WAITING: opening snapshot %s 00:00 UTC" % LIVE_START
    sched = dict(start=LIVE_START, n_days=LIVE_DAYS, end_date=_date(start_ts + LIVE_DAYS * 86400),
                 processed_dates=[], next_snapshot_utc=_iso(start_ts), next_run_utc=_iso(start_ts + RUN_HOUR_OFFSET_S))
    sched.update(_attempt_info(start_ts, now_ts, task))
    return dict(
        server_utc=_iso(now_ts), run=dict(name="live", is_live=True, state_mtime=None, runs=runs),
        status=status, status_text=text, schedule=sched,
        task=task, host=host_info(), health=checks, alerts=[], arms=OrderedDict(), pnl=[],
        deltas={p: [] for p in POOLS}, coverage=OrderedDict(), delta_dates=[], detail=[], exec=[], meta=[],
        thresholds=dict(delta_lo=DELTA_LO, delta_hi=DELTA_HI, rot_lo=ROT_LO, rot_hi=ROT_HI, min_cov=MIN_COVERAGE),
        expectation=dict(mean_daily=0.22650874786610742 / 365.0, sd_daily=0.07831002622319755 / (365.0 ** 0.5)),
        log_tail=_log_tail("live"),
        notice="The official test has not started. Choose a dry-run in the run selector to preview the dashboard with real September data.")
