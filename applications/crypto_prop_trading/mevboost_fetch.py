"""Data acquisition for the MEV-Boost proposer bid-timing-game candidate.

Separated from the analysis file only so a long (~30 min) network pull can be resumed
independently of the (fast, re-runnable) statistics.  ALL sampling decisions live here and
are PRE-REGISTERED in `paper_candidate_mevboost_proposer_bid_timing_games.py` -- this module
must never make a data-dependent selection.

Endpoints (all public, no auth; verified live 2026-09-09/10 by this session):
  * Flashbots MEV-Boost relay data API   https://boost-relay.flashbots.net/relay/v1/data/...
        - bidtraces/builder_blocks_received?slot=S   -> the FULL competing bid set for slot S
          (value, timestamp_ms, parent_hash, builder_pubkey, optimistic_submission, block_hash).
          Retention verified back to the Merge slot 4,700,013 (16 bids returned there).
        - bidtraces/proposer_payload_delivered?...   -> winning bid + block_hash + block_number.
  * Ethereum execution RPC               https://ethereum-rpc.publicnode.com
        - eth_getBlockByNumber (JSON-RPC BATCH of 50 works; ~0.9 s/batch) -> canonical hash at a
          height, i.e. the orphan test.  Archive depth verified to block 15,537,394 (the Merge).
  * Ethereum beacon API                  https://ethereum-beacon-api.publicnode.com
        - /eth/v1/beacon/headers/{slot}   -> 200 if the slot produced a block, 404 if MISSED.
        - /eth/v2/beacon/blocks/{slot}    -> attestation aggregation_bits, from which the active
          validator count (and hence the consensus-layer proposer reward) is recovered.
        - historical `states/{slot}/...` is 403 on this provider; only `head` is served.

A plain User-Agent header is REQUIRED on the relay (urllib's default UA gets 403).
"""

from __future__ import annotations

import gzip
import json
import os
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

# --------------------------------------------------------------------------- constants

GENESIS_UNIX = 1606824023          # mainnet beacon genesis (seconds)
SLOT_SEC = 12
MERGE_SLOT = 4_700_013             # Paris / the Merge -- first slot with an execution payload

RELAY = "https://boost-relay.flashbots.net/relay/v1/data/bidtraces"
EL_RPC = "https://ethereum-rpc.publicnode.com"
# Both of these serve batched eth_getBlockByNumber over the full post-Merge range and both
# rate-limit, so requests are spread across them and a 429 on one fails over to the other.
# (Checked 2026-09-10: llamarpc 525, drpc 500, meowrpc 400, rpc.flashbots.net returns no
# results for a batch -- these two are the working pair.)
EL_RPCS = ["https://ethereum-rpc.publicnode.com", "https://1rpc.io/eth"]
CL_API = "https://ethereum-beacon-api.publicnode.com"

UA = {"User-Agent": "market-dynamics-research/1.0 (academic backtest)",
      "Accept": "application/json"}
UA_POST = {"User-Agent": "market-dynamics-research/1.0 (academic backtest)",
           "Content-Type": "application/json"}

DATA = os.path.join("D:", os.sep, "market-dynamics-research", "data", "mevboost_bidtraces")

# The Flashbots relay rate-limits.  A first attempt at 14 workers sustained ~34 req/s, started
# returning HTTP 429 {"error":"Too Many Requests"} and then IP-cooldowned the host for several
# minutes.  Concurrency alone is not enough of a control, so every relay request now passes a
# GLOBAL adaptive token bucket that (a) caps the steady-state rate and (b) halves the rate on
# any 429 and recovers slowly, and 429s get an essentially unlimited retry budget so no slot is
# ever silently lost to a transient limit.
# Calibrated the hard way.  14 workers/~34 rps -> IP cooldown.  4 workers/3 rps -> repeated 429
# storms that stalled throughput to ~0.  The relay evidently penalises bursts far more than it
# penalises a steady trickle, so run a SMALL number of workers under a low steady cap and let it
# creep upward only while requests keep succeeding.
WORKERS = 2
RATE_RPS = 1.2
RATE_MIN = 0.35
RATE_MAX = 4.0
RATE_RECOVER = 1.01                # slow climb: overshooting costs far more than it gains


class _Limiter:
    def __init__(self, rps: float):
        import threading
        self._lock = threading.Lock()
        self._rps = rps
        self._next = 0.0
        self.n429 = 0

    def wait(self) -> None:
        """Take exactly ONE ticket, then sleep until it is due.

        (An earlier version re-took a ticket on every loop iteration, which advanced `_next`
        faster than wall-clock and livelocked every worker.  Take the ticket once.)
        """
        with self._lock:
            now = time.monotonic()
            start = max(now, self._next)
            self._next = start + 1.0 / self._rps
            delay = start - now
        if delay > 0:
            time.sleep(delay)

    def penalise(self) -> None:
        with self._lock:
            self.n429 += 1
            self._rps = max(RATE_MIN, self._rps * 0.5)
            self._next = time.monotonic() + 5.0      # global pause for every worker

    def recover(self) -> None:
        with self._lock:
            self._rps = min(RATE_MAX, self._rps * RATE_RECOVER)

    @property
    def rps(self) -> float:
        return self._rps


LIMIT = _Limiter(RATE_RPS)


def slot_start_ms(slot: int) -> int:
    return (GENESIS_UNIX + SLOT_SEC * slot) * 1000


def month_of_slot(slot: int) -> str:
    return time.strftime("%Y-%m", time.gmtime(GENESIS_UNIX + SLOT_SEC * slot))


# --------------------------------------------------------------------------- low level


def _get(url: str, timeout: int = 30, tries: int = 8, limited: bool = True):
    """GET through the global limiter, with 429-aware adaptive backoff.

    A 404 is a genuine "does not exist" and returns None.  ANY other failure after the full
    retry budget RAISES -- it must never be silently turned into an empty result, because an
    empty bid list and a failed fetch mean completely different things downstream.
    A 429 does NOT consume the retry budget: it throttles the whole process and retries, so a
    transient rate limit can never masquerade as a slot with no bids.
    """
    last = None
    k = 0
    n429 = 0
    while k < tries:
        if limited:
            LIMIT.wait()
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as fh:
                r = json.loads(fh.read())
            if limited:
                LIMIT.recover()
            return r
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            last = e
            if e.code == 429:
                n429 += 1
                if limited:
                    LIMIT.penalise()
                if n429 > 40:                    # genuinely stuck, not transient
                    break
                time.sleep(min(60.0, 2.0 * n429))
                continue                         # NOT counted against `tries`
        except Exception as e:                   # noqa: BLE001
            last = e
        k += 1
        time.sleep(min(15.0, 0.8 * k))
    raise RuntimeError(f"GET failed ({k} errors, {n429} rate-limits): {url}: {last}")


def _post_rpc(batch: list, timeout: int = 90, tries: int = 10):
    """Batched JSON-RPC with 429-aware backoff.

    publicnode rate-limits too (observed: 1 in 3 batches returning HTTP 429 under an 8-way
    pool).  A 429 must not consume the retry budget, and a batch that ultimately fails must
    RAISE rather than return empty -- silently dropping a block would quietly remove it from
    the orphan denominator, which is exactly the number being measured.
    """
    last = None
    k = 0
    n429 = 0
    att = 0
    payload = json.dumps(batch).encode()
    while k < tries:
        url = EL_RPCS[att % len(EL_RPCS)]         # spread + fail over between endpoints
        att += 1
        try:
            req = urllib.request.Request(url, data=payload, headers=UA_POST)
            with urllib.request.urlopen(req, timeout=timeout) as fh:
                r = json.loads(fh.read())
            # BATCH-TRUNCATION GUARD.  1rpc.io answers a 50-call batch with only 3 results and
            # HTTP 200.  Accepting that would mark the other 47 blocks "unknown" and silently
            # drop them from the orphan denominator -- the exact quantity being measured.  A
            # short response is treated as a FAILURE and retried on the other endpoint.
            if isinstance(r, list) and len(r) == len(batch):
                return r
            last = RuntimeError(
                f"{url} returned {len(r) if isinstance(r, list) else type(r).__name__} "
                f"for a {len(batch)}-call batch (truncated)")
        except urllib.error.HTTPError as e:
            last = e
            if e.code == 429:
                n429 += 1
                if n429 > 30:
                    break
                if att % len(EL_RPCS) == 0:       # only sleep once per full endpoint sweep
                    time.sleep(min(20.0, 1.0 + 0.7 * n429))
                continue
        except Exception as e:                   # noqa: BLE001
            last = e
        k += 1
        time.sleep(min(10.0, 0.5 * k))
    raise RuntimeError(f"RPC batch failed ({k} errors, {n429} rate-limits): {last}")


def _wgz(path: str, obj) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with gzip.open(tmp, "wt", encoding="utf-8") as fh:
        json.dump(obj, fh, separators=(",", ":"))
    os.replace(tmp, path)


def _rgz(path: str):
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


# --------------------------------------------------------------------------- bid traces

# compact record layout, one row per bid:
#   [value_wei_str, ts_ms_into_slot, parent_hash, builder_pubkey, optimistic(0/1), block_hash]
BID_COLS = ("value", "t_ms", "parent", "builder", "opt", "bhash")


def bids_path(slot: int) -> str:
    return os.path.join(DATA, "bids", month_of_slot(slot), f"{slot}.json.gz")


def fetch_bids(slot: int) -> int:
    """Cache the full competing bid set for one slot.  Returns the bid count."""
    p = bids_path(slot)
    if os.path.exists(p):
        try:
            return len(_rgz(p))
        except Exception:                        # noqa: BLE001  (corrupt -> refetch)
            os.remove(p)
    raw = _get(f"{RELAY}/builder_blocks_received?slot={slot}") or []
    t0 = slot_start_ms(slot)
    out = [[b["value"], int(b["timestamp_ms"]) - t0, b["parent_hash"],
            b["builder_pubkey"], 1 if b.get("optimistic_submission") else 0,
            b["block_hash"]] for b in raw]
    _wgz(p, out)
    return len(out)


def fetch_bids_many(slots, log_every: int = 200, passes: int = 3) -> dict:
    """Fetch every missing bid trace.  Slots that still fail after `passes` full sweeps are
    RETURNED as `failed` so the analysis can DROP them -- never treat them as zero-bid slots."""
    failed: set[int] = set()
    for p in range(passes):
        todo = [s for s in slots if not os.path.exists(bids_path(s))]
        if not todo:
            failed.clear()
            break
        print(f"  bid traces pass {p+1}: {len(slots)} requested, "
              f"{len(slots)-len(todo)} cached, {len(todo)} to fetch", flush=True)
        done = {"n": 0, "err": 0, "t0": time.time()}
        bad: set[int] = set()

        def one(s):
            try:
                fetch_bids(s)
            except Exception as e:               # noqa: BLE001
                bad.add(s)
                done["err"] += 1
                if done["err"] <= 5:
                    print(f"    ERR slot {s}: {str(e)[:110]}", flush=True)
            done["n"] += 1
            if done["n"] % log_every == 0:
                el = max(1e-9, time.time() - done["t0"])
                eta = (len(todo) - done["n"]) / max(1e-9, done["n"] / el) / 60
                print(f"    {done['n']}/{len(todo)}  {done['n']/el:.1f} req/s  "
                      f"errs={done['err']}  429s={LIMIT.n429}  cap={LIMIT.rps:.1f}/s  "
                      f"eta {eta:.0f} min", flush=True)

        with ThreadPoolExecutor(WORKERS) as ex:
            list(ex.map(one, todo))
        failed = bad
        print(f"  pass {p+1} done: {done['err']} still failing", flush=True)
        if not bad:
            break
        time.sleep(20)                           # let the relay's rate limiter drain
    return {"failed": sorted(failed)}


# --------------------------------------------------------------- delivered payloads


def fetch_delivered_cursors(cursors) -> list:
    """proposer_payload_delivered pages at the given cursors (descending from each)."""
    out, seen = [], set()

    def one(c):
        try:
            return _get(f"{RELAY}/proposer_payload_delivered?cursor={c}&limit=50") or []
        except Exception:                        # noqa: BLE001
            return []

    with ThreadPoolExecutor(WORKERS) as ex:
        for page in ex.map(one, cursors):
            for d in page:
                s = int(d["slot"])
                if s in seen:
                    continue
                seen.add(s)
                out.append({"slot": s, "parent": d["parent_hash"], "bhash": d["block_hash"],
                            "value": d["value"], "bnum": int(d["block_number"]),
                            "builder": d["builder_pubkey"]})
    out.sort(key=lambda d: d["slot"])
    return out


def delivered_path(month: str) -> str:
    return os.path.join(DATA, "delivered", f"{month}.json.gz")


def fetch_delivered_by_slot(slots) -> dict:
    """Exact per-slot delivered-payload lookup (1 request/slot).  {slot: rec or None}."""
    res = {}

    def one(s):
        try:
            d = _get(f"{RELAY}/proposer_payload_delivered?slot={s}") or []
        except Exception:                        # noqa: BLE001
            return s, "ERR"
        if not d:
            return s, None
        d = d[0]
        return s, {"slot": s, "parent": d["parent_hash"], "bhash": d["block_hash"],
                   "value": d["value"], "bnum": int(d["block_number"]),
                   "builder": d["builder_pubkey"]}

    with ThreadPoolExecutor(WORKERS) as ex:
        for s, r in ex.map(one, slots):
            res[s] = r
    return res


# --------------------------------------------------------------- canonical / orphan


def fetch_canonical_hashes(block_numbers, batch: int = 50, checkpoint=None) -> dict:
    """{block_number: canonical_block_hash or None} via batched eth_getBlockByNumber.

    `checkpoint(dict)` is called periodically so a long run can be interrupted and resumed
    without losing everything fetched so far.
    """
    bns = sorted(set(int(b) for b in block_numbers))
    out = {}
    fails = [0]
    chunks = [bns[i:i + batch] for i in range(0, len(bns), batch)]

    def one(ch):
        req = [{"jsonrpc": "2.0", "id": i, "method": "eth_getBlockByNumber",
                "params": [hex(n), False]} for i, n in enumerate(ch)]
        try:
            r = _post_rpc(req)
        except Exception:                        # noqa: BLE001
            fails[0] += 1
            return {}                            # left MISSING, never guessed
        by = {x["id"]: x for x in r if isinstance(x, dict) and "id" in x}
        return {n: (by.get(i, {}).get("result") or {}).get("hash") for i, n in enumerate(ch)}

    t0 = time.time()
    with ThreadPoolExecutor(4) as ex:            # RPC rate-limits too; keep the pool small
        for k, d in enumerate(ex.map(one, chunks)):
            out.update(d)
            if (k + 1) % 50 == 0:
                el = max(1e-9, time.time() - t0)
                print(f"    canonical {len(out)}/{len(bns)}  {(k+1)/el:.1f} batch/s  "
                      f"failed_batches={fails[0]}  "
                      f"eta {(len(chunks)-k-1)/max(1e-9,(k+1)/el)/60:.0f} min", flush=True)
                if checkpoint:
                    checkpoint(out)
    print(f"    canonical done: {len(out)}/{len(bns)}, {fails[0]} batches failed", flush=True)
    return out


def fetch_slot_missed(slots) -> dict:
    """{slot: True if the slot produced NO beacon block (missed), False otherwise}."""
    res = {}

    def one(s):
        try:
            # limited=False: the global token bucket exists to protect the FLASHBOTS RELAY.
            # The beacon API is a different host with its own limits, and throttling it to the
            # relay's rate would triple this stage's wall-clock for no reason.
            r = _get(f"{CL_API}/eth/v1/beacon/headers/{s}", timeout=25, tries=3, limited=False)
        except Exception:                        # noqa: BLE001
            return s, None
        return s, (r is None)

    with ThreadPoolExecutor(10) as ex:
        for s, v in ex.map(one, slots):
            res[s] = v
    return res


# --------------------------------------------------------------- consensus reward inputs


def committee_size_at(slot: int):
    """Active-validator count implied by the beacon block at `slot`, or None.

    committees_per_slot is pinned at its cap of 64 for every post-Merge epoch (that cap binds
    once active_validators > 262,144, true throughout).  So
        active_validators = committee_size * 64 * 32.
    Pre-Electra an attestation covers ONE committee, so bitlist length == committee size.
    Post-Electra (slot >= ~11.65 M) an on-chain attestation aggregates the committees flagged
    in `committee_bits`, so divide by that popcount.
    """
    try:
        r = _get(f"{CL_API}/eth/v2/beacon/blocks/{slot}", timeout=40, tries=3, limited=False)
    except Exception:                            # noqa: BLE001
        return None
    if not r:
        return None
    atts = r["data"]["message"]["body"].get("attestations") or []
    est = []
    for a in atts:
        nbits = _bitlist_len(a["aggregation_bits"])
        if nbits is None:
            continue
        cb = a.get("committee_bits")
        k = _popcount_hex(cb) if cb else 1
        if k:
            est.append(nbits / k)
    if not est:
        return None
    est.sort()
    return est[len(est) // 2]


def _bitlist_len(h: str):
    """SSZ bitlist length = index of the highest set bit (the length delimiter)."""
    b = bytes.fromhex(h[2:]) if h.startswith("0x") else bytes.fromhex(h)
    v = int.from_bytes(b, "little")
    return v.bit_length() - 1 if v else None


def _popcount_hex(h: str) -> int:
    b = bytes.fromhex(h[2:]) if h.startswith("0x") else bytes.fromhex(h)
    return bin(int.from_bytes(b, "little")).count("1")


def head_active_and_balance():
    """(active_validator_count, mean_effective_balance_eth) measured live at head."""
    hd = _get(f"{CL_API}/eth/v1/beacon/headers/head")
    hs = int(hd["data"]["header"]["message"]["slot"])
    ep = hs // 32
    com = _get(f"{CL_API}/eth/v1/beacon/states/head/committees?epoch={ep}&slot={hs-3}",
               timeout=60)
    n_slot = sum(len(c["validators"]) for c in com["data"])
    active = n_slot * 32
    # Mean effective balance over a spread of real validator records.
    # MUST filter to status == "active_ongoing": validator INDICES run over every validator that
    # ever registered, so a naive spread over 0..active_count is full of exited validators whose
    # effective_balance is 0.  Leaving them in produced a mean of 7.00 ETH -- impossible for an
    # active validator (the ejection balance alone is 16 ETH) -- and would have understated the
    # consensus proposer reward R by a factor of sqrt(32/7) ~ 2.1.
    # Sample across a WIDER index range than `active` for the same reason.
    hi = int(active * 2.2)
    ids = [str(int(hi * k / 257)) for k in range(1, 257)]
    eb = []
    for i in range(0, len(ids), 64):
        chunk = ids[i:i + 64]
        vr = _get(f"{CL_API}/eth/v1/beacon/states/head/validators?id=" + "&id=".join(chunk),
                  timeout=60, limited=False)
        for v in (vr or {}).get("data", []):
            if v.get("status") == "active_ongoing":
                b = int(v["validator"]["effective_balance"]) / 1e9
                if b > 0:
                    eb.append(b)
    if not eb:
        return hs, active, 32.0
    meb = sum(eb) / len(eb)
    if not (16.0 <= meb <= 2048.0):              # sanity floor/ceiling from the spec
        raise RuntimeError(f"implausible mean effective balance {meb:.2f} ETH from {len(eb)} "
                           f"active validators")
    return hs, active, meb
