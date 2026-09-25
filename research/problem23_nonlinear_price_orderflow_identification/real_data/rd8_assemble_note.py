"""
Assemble the write-up: substitute every {{Tn}} placeholder in note_template.md by the corresponding markdown block
emitted by rd6_make_tables.py (results/tables_blocks.json) and write
notes/problem23_nonlinear_price_orderflow_identification/real_data_scoping_crypto_bookdepth.md.
Fails loudly on a missing block or a leftover placeholder.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
blocks = json.load(open(os.path.join(HERE, "results", "tables_blocks.json"), encoding="utf-8"))
tpl = open(os.path.join(HERE, "note_template.md"), encoding="utf-8").read()
used = set()


def sub(m):
    k = m.group(1)
    if k not in blocks:
        raise KeyError(k)
    used.add(k)
    return blocks[k].strip("\n")


text = re.sub(r"\{\{(\w+)\}\}", sub, tpl)
assert "{{" not in text, "leftover placeholder"
out = os.path.join(ROOT, "notes", "problem23_nonlinear_price_orderflow_identification", "real_data_scoping_crypto_bookdepth.md")
with open(out, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(text)
print("wrote", out, len(text), "chars; blocks used:", sorted(used), "unused:", sorted(set(blocks) - used))
