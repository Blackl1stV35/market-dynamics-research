"""Re-fetch the SPOT 1h legs only (the first run hit the spot endpoint's 1000-bar
cap while asking for 1500, so each spot file stopped after one page).  Same
universe, same window; nothing else is touched."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fetch_data import API, END_MS, OUT, START_MS, klines, write_klines  # noqa: E402

man = json.loads((OUT / "manifest.json").read_text())
for c in man["chosen"]:
    sym = c["symbol"]
    sk = klines(API, "/api/v3/klines", sym, "1h", START_MS, END_MS, limit=1000)
    write_klines(OUT / f"{sym}_spot_1h.csv", sk)
    for s in man["series"]:
        if s["symbol"] == sym:
            s["n_spot_1h"] = len(sk)
            s["spot_first_ms"] = sk[0][0]
(OUT / "manifest.json").write_text(json.dumps(man, indent=1))
print("manifest updated")
