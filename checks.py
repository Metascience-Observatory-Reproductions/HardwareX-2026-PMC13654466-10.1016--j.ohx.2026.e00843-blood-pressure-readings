"""Consistency checks on Appendix A that need no generator (except 6 and 7, which reuse replay.py).

Run: python checks.py
"""
import csv
from pathlib import Path

import numpy as np

import replay

HERE = Path(__file__).resolve().parent
COLS = replay.COLUMNS
with open(replay.CSV, encoding="utf-8") as f:
    T = list(csv.DictReader(f))
A = np.array([[int(r[c]) for c in COLS] for r in T], float)      # 88 x 9
P, R, M = A[:, 0:3], A[:, 3:6], A[:, 6:9]
NAMES = ("SYS", "DIA", "HR")

# Table 4 of the paper ("representative sample", 12 rows): Experiment 1-12, same nine columns.
TABLE4 = np.array([
    [128, 87, 80, 129, 85, 80, 136, 88, 70], [110, 61, 78, 116, 66, 83, 106, 50, 85],
    [142, 83, 86, 145, 83, 80, 143, 67, 86], [123, 72, 80, 121, 83, 75, 137, 52, 69],
    [116, 97, 66, 112, 96, 65, 110, 98, 61], [151, 85, 89, 161, 70, 86, 161, 100, 82],
    [109, 86, 65, 118, 80, 61, 118, 80, 56], [134, 81, 85, 132, 68, 83, 133, 80, 89],
    [106, 62, 83, 100, 55, 80, 90, 62, 76], [113, 79, 58, 122, 74, 47, 126, 76, 58],
    [134, 94, 85, 136, 81, 79, 148, 85, 76], [141, 88, 93, 141, 88, 92, 140, 87, 82]], float)


def diffs(X, label):
    out = []
    for dev, D in (("Riester", X[:, 3:6]), ("Micro-life", X[:, 6:9])):
        for j, m in enumerate(NAMES):
            d = X[:, j] - D[:, j]
            out.append(f"{dev} {m}: {d.mean():+.2f} ± {d.std(ddof=1):.2f}")
    print(f"   {label}: " + "; ".join(out))


print("1. Mean difference ± SD (prototype minus reference), recomputed")
print("   paper, Results text (88 volunteers): Riester −1.85 ± 6.74 / +4.12 ± 8.13 / +3.44 ± 4.23;"
      " Micro-life −3.66 ± 9.90 / +3.98 ± 9.82 / +5.14 ± 6.38")
diffs(A, "Appendix A, all 88 rows")
diffs(A[8:], "Appendix A, rows 9-88 only")
diffs(A[:8], "Appendix A, rows 1-8 only")

print("\n2. Table 5 and Table 6 recomputed from the 12 rows of Table 4")
print("   paper, Table 5: Riester −2.17 ± 5.36 / +3.83 ± 7.67 / 3.08 ± 3.92; Micro-life −3.42 ± 9.44 / +4.17 ± 9.16 / +4.83 ± 6.12")
diffs(TABLE4, "Table 4, 12 rows")
d = TABLE4[:, 0:2] - TABLE4[:, 3:5]
print(f"   Table 6 'MAE with artifact rejection' 4.50 (SYS) and 6.50 (DIA); mean |prototype - Riester| of Table 4: "
      f"{abs(d[:, 0]).mean():.2f} and {abs(d[:, 1]).mean():.2f}")

print("\n3. Counts and extremes quoted in the Results text, recomputed from Appendix A (all 88 rows)")
ds_r, ds_m = P[:, 0] - R[:, 0], P[:, 0] - M[:, 0]
both = (abs(ds_r) <= 5) & (abs(ds_m) <= 5)
print(f"   SYS within ±5 mmHg of both devices: {both.sum()} of 88 ({100 * both.mean():.0f}%) [paper: 16 of 88 (18%)]")
print(f"   most negative SYS difference: Riester {ds_r.min():.0f}, Micro-life {ds_m.min():.0f} [paper: −25, −28]")
dd_r, dd_m = P[:, 1] - R[:, 1], P[:, 1] - M[:, 1]
print(f"   most positive DIA difference: Riester {dd_r.max():+.0f}, Micro-life {dd_m.max():+.0f} [paper: +23, +27]")
dh_r, dh_m = P[:, 2] - R[:, 2], P[:, 2] - M[:, 2]
hr_both = (abs(dh_r) <= 5) & (abs(dh_m) <= 5)
print(f"   HR within ±5 bpm of both devices: {hr_both.sum()} of 88 ({100 * hr_both.mean():.0f}%); of Riester: "
      f"{(abs(dh_r) <= 5).sum()}; of Micro-life: {(abs(dh_m) <= 5).sum()} [paper: 32 of 88 (36%)]")
print(f"   largest positive HR difference: Riester {dh_r.max():+.0f}, Micro-life {dh_m.max():+.0f} [paper: +16, +21]")

print("\n4. Table 3 and the cohort description (the paper: SBP 90.5-159.5, DBP 58.0-105.0 'based on the reference device"
      " measurements'; 30 of 88 hypertensive, SBP >= 140 or DBP >= 90)")
for nm, X in (("Prototype", P), ("Riester", R), ("Micro-life", M)):
    hyp = ((X[:, 0] >= 140) | (X[:, 1] >= 90)).sum()
    print(f"   {nm}: SBP {X[:, 0].min():.0f}-{X[:, 0].max():.0f}, DBP {X[:, 1].min():.0f}-{X[:, 1].max():.0f}, "
          f"hypertensive by the stated rule: {hyp} of 88")
mean_ref_s = (R[:, 0] + M[:, 0]) / 2
mean_ref_d = (R[:, 1] + M[:, 1]) / 2
hyp_mean = ((mean_ref_s >= 140) | (mean_ref_d >= 90)).sum()
print(f"   mean of the two reference devices: hypertensive by the stated rule: {hyp_mean} of 88")
print(f"   mean of the two reference devices: SBP {mean_ref_s.min():.1f}-{mean_ref_s.max():.1f}, DBP {mean_ref_d.min():.1f}-{mean_ref_d.max():.1f}")

print("\n5. Table 4 ('representative sample selected from the full cohort of 88') against Appendix A")
best = max((int((A[r] == t).sum()), r + 1, k + 1) for k, t in enumerate(TABLE4) for r in range(88))
full = sum(any((A[r] == t).all() for r in range(88)) for t in TABLE4)
print(f"   Table 4 rows identical to an Appendix A row: {full} of 12; most cells shared by one Table 4 row"
      f" and one Appendix row: {best[0]} of 9 (Table 4 row {best[2]}, Appendix row {best[1]})")

print("\n6. Where the three bounds (SYS >= 95, HR <= 110, Micro-life DIA >= 55) bind")
gen = replay.generate()
np.random.seed(42)
n = 80
s0 = np.random.normal(128, 13, n)
d0 = np.random.normal(0.55 * s0 + 15, 8)
h0 = np.random.normal(78, 11, n)
print(f"   clip at 95 binds for {(s0 < 95).sum()} SYS draw (row {9 + int(np.argmax(s0 < 95))}, unclipped {s0[s0 < 95][0]:.2f});"
      f" clip at 110 binds for {(h0 > 110).sum()} HR draw (row {9 + int(np.argmax(h0 > 110))}, unclipped {h0[h0 > 110][0]:.2f});")
# the same program with the three np.clip calls removed
np.random.seed(42)
us = np.random.normal(128, 13, n)
ud = np.random.normal(0.55 * us + 15, 8)
uh = np.random.normal(78, 11, n)
u = [us, ud, uh, us - np.random.normal(-2.25, 7.2, n), ud - np.random.normal(3.5, 8.9, n), uh - np.random.normal(3.6, 3.8, n),
     us - np.random.normal(-1.5, 10.8, n), ud - np.random.normal(4.1, 9.7, n), uh - np.random.normal(5.5, 6.2, n)]
off = sum(int((abs(A[8:, k] - u[k]) > 0.5).sum()) for k in range(9))
print(f"   same program without the three np.clip calls: {off} of 720 cells then differ from the printed value by more than 0.5")
rows55 = np.nonzero(A[8:, 7] == 55)[0]
print(f"   Micro-life DIA printed as 55 in rows {[int(r) + 9 for r in rows55]}; unclipped generated values there: "
      f"{[round(float(u[7][r]), 1) for r in rows55]}")
print(f"   Prototype SYS min {A[:, 0].min():.0f} (rows 9-88: {A[8:, 0].min():.0f}), Prototype HR max {A[:, 2].max():.0f}, "
      f"Micro-life DIA min {A[:, 7].min():.0f}")

print("\n7. Margin of the rounding: |published - generated| over the 720 claimed cells")
mx = 0
for c in COLS:
    mx = max(mx, float(np.max(np.abs(A[8:, COLS.index(c)] - gen[c]))))
print(f"   largest |published - generated| = {mx:.4f} (a printed integer allows up to 0.5)")

print("\n8. Rows 1-8 (not reproduced): the same recipe at other seeds")
rows18 = {"Prototype SYS": (A[:8, 0], 128, 13), "Prototype HR": (A[:8, 2], 78, 11)}
hits = []
for seed in range(0, 3001):
    z = np.random.RandomState(seed).standard_normal(1200)
    for nm, (v, loc, sc) in rows18.items():
        g = np.rint(loc + sc * z)
        m = np.ones(len(g) - 8, bool)
        for i, x in enumerate(v):
            m &= g[i:len(g) - 8 + i] == x
        hits += [(nm, seed, int(p)) for p in np.nonzero(m)[0]]
print(f"   8 consecutive Prototype SYS (128 + 13 z) or HR (78 + 11 z) values for seeds 0-3000, first 1200 draws: {len(hits)} hits")
z42 = np.random.RandomState(42).standard_normal(300000)
long_hits = 0
for nm, (v, loc, sc) in rows18.items():
    g = np.rint(loc + sc * z42)
    m = np.ones(len(g) - 8, bool)
    for i, x in enumerate(v):
        m &= g[i:len(g) - 8 + i] == x
    long_hits += int(m.sum())
print(f"   same, seed 42 over its first 300000 draws: {long_hits} hits")

print("\n9. Rounded instead of unrounded inputs (Prototype DIA from rounded, clipped SYS)")
rs = np.rint(np.clip(np.random.RandomState(42).standard_normal(80) * 13 + 128, 95, None))
dz = np.random.RandomState(42).standard_normal(160)[80:]
print(f"   Prototype DIA cells reproduced from rounded SYS: {int((abs(A[8:, 1] - (0.55 * rs + 15 + 8 * dz)) <= 0.5).sum())} of 80 (unrounded SYS: 80 of 80)")

print("\n10. How tightly the data fix each constant (grid step 0.01 around the stated mean and SD of the error)")
sysc = gen["Prototype SYS"]; diac = gen["Prototype DIA"]; hrc = gen["Prototype HR"]
zz = np.random.RandomState(42).standard_normal(720).reshape(9, 80)
for name, col, base, blk, m0, s0, lo in (("Riester SYS", 3, sysc, 3, -2.25, 7.2, None), ("Riester DIA", 4, diac, 4, 3.5, 8.9, None),
                                        ("Riester HR", 5, hrc, 5, 3.6, 3.8, None), ("Micro-life SYS", 6, sysc, 6, -1.5, 10.8, None),
                                        ("Micro-life DIA", 7, diac, 7, 4.1, 9.7, 55), ("Micro-life HR", 8, hrc, 8, 5.5, 6.2, None)):
    ok = []
    for m in np.arange(m0 - 0.3, m0 + 0.3001, 0.01):
        for sd in np.arange(s0 - 0.3, s0 + 0.3001, 0.01):
            g = base - (m + sd * zz[blk])
            if lo is not None:
                g = np.maximum(g, lo)
            if (abs(A[8:, col] - g) <= 0.5).all():
                ok.append((m, sd))
    ok = np.array(ok)
    print(f"   {name}: error mean {ok[:, 0].min():.2f} to {ok[:, 0].max():.2f}, SD {ok[:, 1].min():.2f} to {ok[:, 1].max():.2f} "
          f"({len(ok)} grid points reproduce all 80 rows; stated: {m0}, {s0})")

print("\n11. Integer readings")
print("   Prototype columns: the paper says each is the average of three repeated measurements; all 264 printed Prototype values are integers"
      f" ({int((P % 1 == 0).sum())} of {P.size})")
