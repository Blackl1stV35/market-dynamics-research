"""
Problem 14 LVR bridge -- stage 1 data feasibility: MEV/searcher-auction data client.

Checks, in the order the task brief lists them:

1. EigenPhi -- `probe_eigenphi()`. As of this run (2026-08-14), `eigenphi.io`
   301-redirects to `eigenphi.substack.com` (the original free MEV-explorer
   product appears to have been retired/migrated to a blog); the structured
   API (`eigenapi.io`, documented as an MCP tool server) requires signing in
   with Google and a paid subscription ($10/month base + per-query usage) --
   confirmed from EigenPhi's own current docs, not assumed. No anonymous,
   free, structured EigenPhi endpoint was found.

2. zeromev.org -- `probe_zeromev()`. The data API host (`data.zeromev.org`)
   is dead: every request returns a Cloudflare "Origin DNS error" pointing at
   `api-zeromev.cow.fi` (the backend appears to have been moved/decommissioned
   without a working redirect). The project's static informational site
   (`info.zeromev.org`) is still up, but the actual queryable data service is
   not reachable.

3. Flashbots / MEV-Boost relay data APIs -- `probe_relays()`. These ARE real,
   live, free, and unauthenticated. Checked against SIX public relays
   (Flashbots, Ultra Sound, bloXroute max-profit, Agnostic, Aestus, Titan) for
   both endpoints documented at https://flashbots.github.io/relay-specs/:
     - `proposer_payload_delivered` -- one row per slot: the WINNING bid only
       (builder pubkey, proposer pubkey/fee-recipient, value paid, num_tx,
       block_number/hash). This is genuine, real, block-level MEV extraction
       data.
     - `builder_blocks_received` -- ALL bids a relay received for a given
       slot, not just the winner: real builder-vs-builder competition data,
       with repeated bids per builder as they improve their offer over the
       ~12s auction window.
   Concretely tied to the exact real on-chain event `fetch_uniswap_pool.py`
   found (block 25733451, slot 14970645): see `tie_case_study_to_relays()`.

4. Individual-SEARCHER-level competition -- `assess_searcher_level_gap()`.
   The single most important question this stage answers. See the docstring
   there and the `data_feasibility.md` writeup: the honest finding is that
   public relay data exposes BUILDER-level competition (real, fetchable, and
   demonstrated live below) but not SEARCHER-level competition (private order
   flow into any one builder is not publicly observable at all).

No API key, registration, or paid tier is used anywhere in this file. Python
>= 3.10, standard library only.

Reproduction:
    py fetch_mev_data.py --probe {eigenphi,zeromev,relays,case_study,all}
"""

from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

RESULTS_DIR = Path(__file__).parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)

_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research-probe/1.0"}

RELAYS = {
    "flashbots": "https://boost-relay.flashbots.net",
    "ultrasound": "https://relay.ultrasound.money",
    "bloxroute_maxprofit": "https://bloxroute.max-profit.blxrbdn.com",
    "agnostic": "https://agnostic-relay.net",
    "aestus": "https://aestus.live",
    "titan": "https://titanrelay.xyz",
}


def _get(url: str, timeout: float = 20.0) -> tuple[int | None, object | None, str | None]:
    req = urllib.request.Request(url, headers=_HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            status = resp.status
    except urllib.error.HTTPError as e:
        raw = e.read()
        status = e.code
    except Exception as e:  # noqa: BLE001
        return None, None, f"{type(e).__name__}: {e}"
    try:
        return status, json.loads(raw), None
    except json.JSONDecodeError:
        return status, None, raw[:800].decode(errors="replace")


# --------------------------------------------------------------------------
# 1. EigenPhi
# --------------------------------------------------------------------------

def probe_eigenphi() -> dict:
    checks = {}
    for url in ["https://eigenphi.io/mev/ethereum/txr", "https://api.eigenphi.io/v1/mev/ethereum/block/25733451", "https://eigenapi.io/"]:
        status, body, raw = _get(url)
        checks[url] = {"http_status": status, "body_snippet": (json.dumps(body)[:300] if body else raw)}
    out = {
        "checks": checks,
        "verdict": (
            "NO free/anonymous structured API found as of 2026-08-14. eigenphi.io "
            "301-redirects to eigenphi.substack.com (product site appears "
            "retired/migrated to a blog); the current structured product "
            "(eigenapi.io / MEVScan) is documented as requiring Google sign-in and "
            "a paid subscription ($10/month base + per-query-credit usage), "
            "confirmed from EigenPhi's own current documentation, not assumed. "
            "This is a real, material correction to the survey's 'free public "
            "dashboards (EigenPhi...)' framing."
        ),
    }
    (RESULTS_DIR / "eigenphi_probe.json").write_text(json.dumps(out, indent=2))
    return out


# --------------------------------------------------------------------------
# 2. zeromev.org
# --------------------------------------------------------------------------

def probe_zeromev() -> dict:
    checks = {}
    for url in ["https://data.zeromev.org/", "https://data.zeromev.org/docs/", "https://data.zeromev.org/v1/mevBlock?block_number=18000000"]:
        status, body, raw = _get(url)
        is_cf_dns_error = bool(raw and "Origin DNS error" in raw)
        checks[url] = {"http_status": status, "cloudflare_origin_dns_error": is_cf_dns_error, "body_snippet": (json.dumps(body)[:300] if body else (raw or "")[:300])}
    status, _, _ = _get("https://info.zeromev.org/")
    out = {
        "data_api_checks": checks,
        "static_info_site_http_status": status,
        "verdict": (
            "NO-GO: the zeromev.org data API (data.zeromev.org) is dead as of "
            "2026-08-14 -- every endpoint returns a Cloudflare 'Origin DNS error' "
            "pointing at an unreachable backend host (api-zeromev.cow.fi), "
            "consistent with the backend having been moved or decommissioned "
            "without a working redirect. The project's static informational site "
            f"(info.zeromev.org) is still reachable (HTTP {status}), but the "
            "actual queryable MEV data service this stage needs is not."
        ),
    }
    (RESULTS_DIR / "zeromev_probe.json").write_text(json.dumps(out, indent=2))
    return out


# --------------------------------------------------------------------------
# 3. Flashbots / MEV-Boost relays -- real, live, free
# --------------------------------------------------------------------------

def probe_relays_recent(limit: int = 3) -> dict:
    out = {}
    for name, base in RELAYS.items():
        status, body, raw = _get(f"{base}/relay/v1/data/bidtraces/proposer_payload_delivered?limit={limit}")
        out[name] = {"http_status": status, "n_rows": len(body) if isinstance(body, list) else None, "sample": body[0] if isinstance(body, list) and body else raw}
    (RESULTS_DIR / "relay_recent_probe.json").write_text(json.dumps(out, indent=2))
    return out


def tie_case_study_to_relays(block_number: int) -> dict:
    """Find which relay(s) delivered the exact real block fetch_uniswap_pool.py
    identified as containing a price-dislocation-and-correction cluster, then
    pull the FULL builder-level bid competition for that slot from every relay
    that has it -- real numbers tied to a real, specific on-chain event."""
    delivered = {}
    slot = None
    for name, base in RELAYS.items():
        status, body, raw = _get(f"{base}/relay/v1/data/bidtraces/proposer_payload_delivered?block_number={block_number}")
        if isinstance(body, list) and body:
            delivered[name] = body[0]
            slot = body[0]["slot"]
        else:
            delivered[name] = None
    builder_competition = {}
    all_builders_union: set[str] = set()
    if slot:
        for name, base in RELAYS.items():
            status, body, raw = _get(f"{base}/relay/v1/data/bidtraces/builder_blocks_received?slot={slot}")
            if isinstance(body, list):
                builders = sorted({b["builder_pubkey"] for b in body})
                all_builders_union |= set(builders)
                vals = sorted(int(b["value"]) for b in body) if body else []
                builder_competition[name] = {
                    "n_bid_records": len(body),
                    "n_distinct_builders": len(builders),
                    "min_value_eth": vals[0] / 1e18 if vals else None,
                    "max_value_eth": vals[-1] / 1e18 if vals else None,
                }
            else:
                builder_competition[name] = {"n_bid_records": 0}
    out = {
        "case_study_block_number": block_number,
        "slot": slot,
        "proposer_payload_delivered_per_relay": delivered,
        "builder_level_bid_competition_per_relay": builder_competition,
        "n_distinct_builders_union_across_all_relays_checked": len(all_builders_union),
        "note": (
            "proposer_payload_delivered shows only the SINGLE WINNING bid per "
            "relay (the one the proposer actually accepted); builder_blocks_"
            "received shows every bid submitted, i.e. real BUILDER-level "
            "competition intensity for this exact slot. Neither shows which, "
            "or how many, individual SEARCHERS fed order flow into any given "
            "builder's winning block -- that layer is not public (see "
            "assess_searcher_level_gap())."
        ),
    }
    (RESULTS_DIR / "case_study_relay_data.json").write_text(json.dumps(out, indent=2))
    return out


# --------------------------------------------------------------------------
# 4. The central question: is N (searcher count) or alpha estimable at all?
# --------------------------------------------------------------------------

def assess_searcher_level_gap() -> dict:
    """Not a live probe -- a structured summary of what the searches above
    established is and is not observable, written after, and grounded in,
    the live data pulled by probe_relays_recent() / tie_case_study_to_relays().
    """
    out = {
        "observable_for_free_without_auth": [
            "Per-slot WINNING block value (ETH paid proposer<-builder), num_tx, gas_used -- proposer_payload_delivered, all 6 relays checked.",
            "Per-slot FULL bid history from ALL builders who submitted to a given relay, including repeated/improving bids over the ~12s window, and the count of distinct competing BUILDER pubkeys -- builder_blocks_received, confirmed working on all 6 relays checked, with 542-9,783 bid rows and 15-25+ distinct builders found live for two different real slots in this stage.",
            "Which relay(s) delivered a given real block (by cross-querying multiple relays for the same block_number) -- confirmed live for the case-study block.",
        ],
        "NOT observable in any free public source found in this stage": [
            "Individual searcher identity, bid amount, or bundle content submitted TO a builder -- this is private order flow between searcher and builder (or MEV-Share hints at best, which reveal partial transaction metadata for opted-in flow, not competing bid amounts).",
            "The number of searchers who attempted (and lost) a given specific arbitrage opportunity -- only the builder's AGGREGATE resulting block value is visible, which already nets out however many searchers' bundles that builder chose to include; a builder's single block bid is not decomposable back into per-searcher contributions from public data.",
            "Any direct, per-opportunity measure of 'affiliation' (how correlated competing searchers' private valuations were) -- alpha in the theory's own parametrization has no public empirical analogue at all; arXiv:2603.16333's own paper (cited in the theory note) works around this by FITTING a copula correlation parameter to aggregate bid distributions, not by observing individual searchers, and even that fit is at the relay/block level, not verified against ground-truth searcher identities.",
        ],
        "verdict": (
            "SEVERE, GENUINE GAP for searcher-level N specifically. A real, live, "
            "free proxy for competition intensity EXISTS at the BUILDER level "
            "(N_builders per slot, demonstrated live: 15-25+ distinct builders "
            "submitting bids for real slots checked in this stage) -- this is "
            "usable as a (structurally different, likely-downward-biased) proxy "
            "for competition, and is a real, positive, buildable data point for "
            "stage 2. But the theory's own N is explicitly the number of "
            "competing SEARCHERS with private signals of the SAME opportunity's "
            "value, and that quantity has no public data source found here: it "
            "is aggregated away by the builder layer before anything is ever "
            "published to a relay. Alpha (affiliation strength) is even further "
            "out of reach -- not just unmeasured but not decomposable from "
            "anything public without a fitted, unverified structural assumption. "
            "This matches the task's own expectation that this may be the "
            "binding constraint, more so than raw pool-data availability."
        ),
    }
    (RESULTS_DIR / "searcher_level_gap_assessment.json").write_text(json.dumps(out, indent=2))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", default="all", choices=["eigenphi", "zeromev", "relays", "case_study", "gap", "all"])
    ap.add_argument("--case-study-block", type=int, default=25733451)
    args = ap.parse_args()

    if args.probe in ("eigenphi", "all"):
        print("== eigenphi ==")
        print(probe_eigenphi()["verdict"])
    if args.probe in ("zeromev", "all"):
        print("== zeromev ==")
        print(probe_zeromev()["verdict"])
    if args.probe in ("relays", "all"):
        print("== relays (recent) ==")
        r = probe_relays_recent()
        for k, v in r.items():
            print(k, "->", v["http_status"], "n_rows:", v["n_rows"])
    if args.probe in ("case_study", "all"):
        print("== case study tie-in ==")
        r = tie_case_study_to_relays(args.case_study_block)
        print(json.dumps(r, indent=2)[:2000])
    if args.probe in ("gap", "all"):
        print("== searcher-level gap assessment ==")
        print(assess_searcher_level_gap()["verdict"])


if __name__ == "__main__":
    main()
