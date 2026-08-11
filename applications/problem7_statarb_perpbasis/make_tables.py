"""Render the screening tables that appear in the pre-registration, from the
committed JSON, so no number is transcribed by hand."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib                                                          # noqa: E402

p = json.loads((lib.RES / "panel2.json").read_text())
good = [z for z in p["rows"] if not z.get("bad")]
L = []
L.append("| symbol | screen vol | s (bp) | kurt | flat | HL (h) | β_nolag | β_lag1 |"
         " t | corr(u,Δx) | c@T1 | rev/τ@T1 | c@T2 | rev/τ@T2 | ratio@T2 | fail@T2 |")
L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for z in good:
    tk, mk = z["taker_sel"], z["maker_bnb"]
    L.append(f"| {z['symbol']} | {z['screen_quote_volume']:.3g} | {z['s_bp']:.2f} | "
             f"{z['kurt']:.0f} | {z['kappa_flatness']:.0f} | {z['halflife_eff_h']:.1f} | "
             f"{z['beta_nolag']:+.4f} | {z['beta_lag1']:+.4f} | {z['t_lag1']:.2f} | "
             f"{z['corr_u_dx']:.4f} | {tk['c']:.3f} | {tk['rev_per_tau']:.1f} | "
             f"{mk['c']:.3f} | {mk['rev_per_tau']:.1f} | {mk['cross_ratio']:.2f} | "
             f"{','.join(mk['fail']) or '**none**'} |")
(lib.RES / "universe_table.md").write_text("\n".join(L))
print("\n".join(L[:4]))
print(f"... {len(L)-2} rows written to universe_table.md")
