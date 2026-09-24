"""Problem 27 literature verification: for each cited paper, query the arXiv API by title words and store the
returned id/title/authors/date so that every byline in the note is read off API output (not memory)."""
import json, sys
from p27_arxiv_search import search

QUERIES = {
 "BCL2013_heavy_tail_bandits": 'ti:"Bandits with heavy tail"',
 "Lee2020_heavy_tail_MAB": 'ti:"Optimal algorithms for stochastic multi-armed bandits with heavy tailed rewards"',
 "Huang2022_HTINF": 'ti:"Adaptive Best-of-Both-Worlds Algorithm for Heavy-Tailed Multi-Armed Bandits"',
 "Genalti2024_eps_u_adaptive": 'ti:"Adaptive Regret Minimization in Heavy-Tailed Bandits"',
 "Chen2024_uniINF": 'ti:uniINF',
 "Cheng2024_SAO_HT": 'ti:"Taming heavy-tailed losses in adversarial bandits"',
 "Auer2019_ADSWITCH": 'ti:"Adaptively tracking the best bandit arm with an unknown number of distribution changes"',
 "Besbes2014_nonstationary": 'ti:"Stochastic multi-armed bandit problem with non-stationary rewards"',
 "WeiLuo2021_MASTER": 'ti:"Non-stationary Reinforcement Learning without Prior Knowledge: An Optimal Black-box Approach"',
 "MukherjeeMaillard2019": 'ti:"Distribution-dependent and Time-uniform Bounds for Piecewise i.i.d Bandits"',
 "Cao2019_MonitoredUCB": 'ti:"Nearly Optimal Adaptive Procedure with Change Detection for Piecewise-Stationary Bandit"',
 "Liu2018_CUSUMUCB": 'ti:"A Change-Detection based Framework for Piecewise-stationary Multi-Armed Bandit Problem"',
 "HadijiStoltz2020": 'ti:"Adaptation to the Range in K-Armed Bandits"',
 "SukKpotufe2022": 'ti:"Tracking Most Significant Arm Switches in Bandits"',
 "Chen2019_COLT_nonstat_ctx": 'ti:"A New Algorithm for Non-stationary Contextual Bandits: Efficient, Optimal, and Parameter-free"',
 "Cheung2019_BOB": 'ti:"Learning to Optimize under Non-Stationarity"',
 "Zhang2018_Ader": 'ti:"Adaptive Online Learning in Dynamic Environments"',
 "Aggarwal2026_dynamic_HT_OCO": 'id:2607.27073',
 "GenaltiMetelli2026": 'id:2607.29460',
 "Genalti2025_CPD": 'id:2505.20051',
 "Tajdini2025_linear_HT": 'id:2506.04775',
 "Lugosi_Mendelson_MoM": 'ti:"Mean estimation and regression under heavy-tailed distributions: a survey"',
}
out = {}
for k, q in QUERIES.items():
    try:
        hits = search(q, 3)
    except Exception as e:
        hits = [("ERR", str(e), "", "", "")]
    out[k] = [dict(date=h[0], id=h[1].replace("http://arxiv.org/abs/", ""), title=h[2], authors=h[3]) for h in hits]
    json.dump(out, open("results/p27_literature_check.json", "w"), indent=1)
    print(k, "->", [(h["id"], h["title"][:70], h["authors"][:80], h["date"]) for h in out[k][:2]], flush=True)

