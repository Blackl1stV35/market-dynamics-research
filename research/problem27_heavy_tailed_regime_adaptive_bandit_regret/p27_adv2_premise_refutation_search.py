"""Problem 27 / adversarial round 2, part 1 -- try to REFUTE the survey premise ("no algorithm / regret theory handles unknown tail
index AND regime change jointly for bandits") by many differently-worded arXiv API searches.  Every hit is printed with date, id,
title, authors; the note lists which hits were opened and read.  A hit is a candidate refutation if its title/abstract mentions
BOTH heavy tails (or infinite variance / moment order) AND non-stationarity (switching, change points, drift, dynamic regret)
in a bandit or online-learning setting."""
import json
import re
from p27_arxiv_search import search

QUERIES = [
    'all:heavy-tailed AND all:piecewise-stationary',
    'all:infinite AND all:variance AND all:non-stationary AND all:bandit',
    'all:heavy-tailed AND all:sliding AND all:window AND all:bandit',
    'all:heavy-tailed AND all:dynamic AND all:regret AND all:bandit',
    'all:nonstationary AND all:bandit AND all:median-of-means',
    'all:heavy-tailed AND all:changepoint',
    'all:heavy-tailed AND all:non-stationary AND all:online AND all:learning',
    'all:tail AND all:index AND all:bandit AND all:adaptive AND all:non-stationary',
    'all:parameter-free AND all:non-stationary AND all:bandit',
    'all:regime AND all:switching AND all:bandit AND all:heavy',
    'all:corruption AND all:heavy-tailed AND all:bandit',
    'all:restart AND all:heavy-tailed AND all:regret',
    'all:variation AND all:budget AND all:heavy-tailed',
    'all:heavy-tailed AND all:drift AND all:bandits',
    'all:unknown AND all:moment AND all:non-stationary AND all:bandits',
]

KEY_HT = re.compile(r"heavy|infinite variance|moment|tail|stable|Levy|Pareto", re.I)
KEY_NS = re.compile(r"non-?stationar|piecewise|change[- ]?point|switch|drift|dynamic regret|variation budget|regime|restart", re.I)

seen = {}
rows = []
for q in QUERIES:
    try:
        hits = search(q, 12)
    except Exception as e:      # noqa
        hits = []
    for pu, i, ti, au, ab in hits:
        key = i.replace("http://arxiv.org/abs/", "")
        if key in seen:
            continue
        both = bool(KEY_HT.search(ti + " " + ab)) and bool(KEY_NS.search(ti + " " + ab))
        seen[key] = dict(date=pu, id=key, title=ti, authors=au, ht_and_nonstationary_in_abstract=both, query=q)
    print("query done:", q, "| total distinct hits so far:", len(seen), flush=True)

cands = [v for v in seen.values() if v["ht_and_nonstationary_in_abstract"]]
cands.sort(key=lambda v: v["date"], reverse=True)
print("\n=== candidate refutations (heavy tails AND non-stationarity in title/abstract): %d of %d hits ===" % (len(cands), len(seen)))
for v in cands:
    print(v["date"], v["id"], "|", v["title"][:110], "|", v["authors"][:70])
json.dump(dict(n_queries=len(QUERIES), n_hits=len(seen), candidates=cands, all_hits=list(seen.values())),
          open("results/p27_adv2_premise_search.json", "w"), indent=1)
