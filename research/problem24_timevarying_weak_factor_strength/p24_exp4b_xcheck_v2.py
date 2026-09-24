"""Independent second implementation of the V2 branch of p24_exp4b_gap_artefact_diagnostic.py (added 2026-09-25):
different loader logic (reindex every symbol to the full calendar, keep symbols with no missing day), eigh of the covariance
instead of an SVD, pandas date-mask windows.  Compares every V2 window against results/p24_exp4b_gap_artefact_diagnostic.json
(run from this directory).  Observed max |diff| of the sorted alphahat vectors: 1.4e-15 over 51 windows."""
import glob, os, json
import numpy as np, pandas as pd
D = r"D:\market-dynamics-research\data\crypto_xsec_vision\spot_1d"
cols = {}
for f in sorted(glob.glob(D + "/*.csv")):
    df = pd.read_csv(f, usecols=["open_time_ms", "close"]).drop_duplicates("open_time_ms")
    if len(df) < 100: continue
    s = pd.Series(df["close"].values, index=pd.to_datetime(df["open_time_ms"], unit="ms"))
    cols[os.path.basename(f)[:-4]] = s
last = max(s.index.max() for s in cols.values())
keep = {k: s for k, s in cols.items() if s.index.min() <= pd.Timestamp("2022-01-01") and s.index.max() >= last - pd.Timedelta(days=5)}
full = pd.DataFrame({k: s.reindex(pd.date_range("2022-01-01", last)) for k, s in keep.items()})
full = full.loc[:pd.Timestamp("2026-08-31")]
ok = full.columns[full.notna().all()]
P = full[ok]
print("symbols", len(keep), "complete", len(ok), "dates", len(P), P.index[0].date(), P.index[-1].date())
R = np.log(P).diff().dropna()
Z = ((R - R.mean()) / R.std(ddof=0)).values
C = Z.T @ Z
w, V = np.linalg.eigh(C); V = V[:, ::-1][:, :4]
Y = Z @ V
d = Z.shape[1]
dates = R.index
ref = json.load(open("results/p24_exp4b_gap_artefact_diagnostic.json"))["V2_rows"]
mx = 0
for r in ref:
    c = pd.Timestamp(r["date"])
    m = (dates >= c - pd.Timedelta(days=91)) & (dates <= c + pd.Timedelta(days=90))
    a = np.log((Y[m] ** 2).mean(0)) / np.log(d)
    mx = max(mx, np.max(np.abs(np.sort(a)[::-1] - np.array(r["alpha_sorted_desc"]))))
    assert m.sum() == r["T_eff"]
print("V2 max |diff| sorted alpha vs stored:", mx, "n windows", len(ref))
