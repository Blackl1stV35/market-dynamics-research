"""Splice the rendered universe table into the pre-registration placeholder."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib                                                          # noqa: E402

doc = lib.ROOT / "applications" / "problem7_statarb_perpbasis_preregistration.md"
tbl = (lib.RES / "universe_table.md").read_text()
s = doc.read_text()
assert "<!--UNIVERSE_TABLE-->" in s, "placeholder already filled"
doc.write_text(s.replace("<!--UNIVERSE_TABLE-->", tbl))
print("spliced", tbl.count("\n") - 1, "rows")
