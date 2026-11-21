"""Regenerate Appendix A of the paper from one seeded NumPy stream and compare every cell.

Appendix A tabulates 88 volunteers: SYS, DIA and HR for the Prototype, the Riester device and
the Micro-life device. Rows 9-88 (80 rows, 9 columns = 720 cells) equal the output of the
program below, which seeds NumPy's legacy generator with 42 and draws nine blocks of 80 normal
values in order. Rows 1-8 are not reproduced and are not claimed.

Writes compare.csv (published, generated = exact output before rounding, diff) and exits
non-zero unless every claimed cell is within half a unit (the printed integer is round() of
the generated value).
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CSV = HERE / "HardwareX-2026-PMC13654466-10.1016--j.ohx.2026.e00843-blood-pressure-readings.csv"
FIRST_GENERATED_ROW = 9      # Appendix A row that stream position 0 of every block lands on
N = 80

COLUMNS = ["Prototype SYS", "Prototype DIA", "Prototype HR",
           "Riester SYS", "Riester DIA", "Riester HR",
           "Micro-life SYS", "Micro-life DIA", "Micro-life HR"]


def generate():
    """The generating program; returns {column name: array of 80 unrounded values}."""
    np.random.seed(42)
    n = 80
    # prototype: draws 0-79, 80-159, 160-239
    sys_p = np.clip(np.random.normal(128, 13, n), 95, None)
    dia_p = np.random.normal(0.55 * sys_p + 15, 8)
    hr_p = np.clip(np.random.normal(78, 11, n), None, 110)
    # reference devices: prototype minus a normal error (the "mean difference"), draws 240-719
    sys_r = sys_p - np.random.normal(-2.25, 7.2, n)
    dia_r = dia_p - np.random.normal(3.5, 8.9, n)
    hr_r = hr_p - np.random.normal(3.6, 3.8, n)
    sys_m = sys_p - np.random.normal(-1.5, 10.8, n)
    dia_m = np.clip(dia_p - np.random.normal(4.1, 9.7, n), 55, None)
    hr_m = hr_p - np.random.normal(5.5, 6.2, n)
    return dict(zip(COLUMNS, [sys_p, dia_p, hr_p, sys_r, dia_r, hr_r, sys_m, dia_m, hr_m]))


if __name__ == "__main__":
    gen = generate()
    with open(CSV, encoding="utf-8") as f:
        table = list(csv.DictReader(f))
    assert len(table) == 88

    header = ["#"]
    for c in COLUMNS:
        header += [f"{c}_published", f"{c}_generated", f"{c}_diff"]
    out, ok, claimed = [], 0, 0
    per_col = {c: 0 for c in COLUMNS}
    for r in range(1, 89):
        row = {"#": r}
        i = r - FIRST_GENERATED_ROW
        for c in COLUMNS:
            pub = int(table[r - 1][c])
            row[f"{c}_published"] = pub
            if i < 0:                         # rows 1-8: no generated value, not claimed
                row[f"{c}_generated"] = ""
                row[f"{c}_diff"] = ""
                continue
            g = float(gen[c][i])
            d = pub - g
            row[f"{c}_generated"] = repr(g)
            row[f"{c}_diff"] = "0" if d == 0 else f"{d:.2e}"
            claimed += 1
            hit = abs(d) <= 0.5
            ok += hit
            per_col[c] += hit
        out.append(row)
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, header)
        w.writeheader()
        w.writerows(out)
    for c in COLUMNS:
        print(f"{c}: {per_col[c]} of {N} rows 9-88 reproduced")
    print(f"\n{ok} of {claimed} claimed cells reproduced (rows 9-88, nine columns; rows 1-8 not claimed).")
    sys.exit(0 if ok == claimed else 1)
