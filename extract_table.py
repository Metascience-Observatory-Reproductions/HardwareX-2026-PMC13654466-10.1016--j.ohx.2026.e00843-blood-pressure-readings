"""Read Appendix A (pages 20-22 of the article PDF) and write the published table to CSV.

Reads sources/10.1016--j.ohx.2026.e00843.pdf (PyMuPDF). Every row of the appendix is the
volunteer number followed by nine integers: SYS, DIA, HR for the Prototype, the Riester
device and the Micro-life device. The script stops unless it finds all 88 rows.
"""
import csv
import re
from pathlib import Path

import fitz  # PyMuPDF

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1016--j.ohx.2026.e00843.pdf"
OUT = HERE / "HardwareX-2026-PMC13654466-10.1016--j.ohx.2026.e00843-blood-pressure-readings.csv"
COLUMNS = ["Prototype SYS", "Prototype DIA", "Prototype HR",
           "Riester SYS", "Riester DIA", "Riester HR",
           "Micro-life SYS", "Micro-life DIA", "Micro-life HR"]

doc = fitz.open(PDF)
rows = {}
for page_no in (20, 21, 22):                       # 1-based page numbers of Appendix A
    tokens = [t.strip() for t in doc[page_no - 1].get_text().split("\n")]
    i = 0
    while i + 10 <= len(tokens):
        seg = tokens[i:i + 10]
        if all(re.fullmatch(r"\d+", s) for s in seg) and 1 <= int(seg[0]) <= 88 and int(seg[0]) not in rows:
            rows[int(seg[0])] = [int(s) for s in seg[1:]]
            i += 10
        else:
            i += 1
missing = sorted(set(range(1, 89)) - set(rows))
assert not missing, f"rows not found: {missing}"

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["#"] + COLUMNS)
    for r in range(1, 89):
        w.writerow([r] + rows[r])
print(f"wrote {OUT.name}: 88 rows x {len(COLUMNS)} columns")
