# Reproducing data in "A comprehensive approach to the design and development of a low-cost semi-automatic blood pressure monitoring device for resource-constrained" with a random number generator

**Summary**

- Appendix A of the paper tabulates blood-pressure and heart-rate readings for 88 volunteers (Prototype, Riester and Micro-life devices, SYS/DIA/HR each). In rows 9-88, all nine columns (720 cells) equal the output of one short NumPy program with `np.random.seed(42)`.
- The program draws nine blocks of 80 normal values in order (stream positions 0-719): Prototype SYS, DIA, HR, then six "difference from the prototype" blocks that give the Riester and Micro-life columns.
- The paper presents the table as readings from 88 volunteers: "the complete set of measurements for all 88 volunteers is provided in Appendix A". It does not say any value was simulated or randomly generated.
- The paper's own summary statistics (Results text, Table 3) are recomputed exactly from all 88 rows, including rows 1-8, which this program does **not** reproduce (see "Not explained").
- Table 4 ("a representative sample of the study participants, selected from the full cohort of 88 individuals") shares no row with Appendix A.

## Paper

Muhammad Al-Ayyad, Bashar Al-haj Moh'd, Mohammad Hasan Shamsan, Mohammad Al-Sayed Ahmad, Mohammad Al-Takrouri, Hamza Abu Owida. "A comprehensive approach to the design and development of a low-cost semi-automatic blood pressure monitoring device for resource-constrained". *HardwareX* 28 (2026) e00843.
DOI: [10.1016/j.ohx.2026.e00843](https://doi.org/10.1016/j.ohx.2026.e00843) · Europe PMC: [PMC13654466](https://europepmc.org/article/PMC/PMC13654466)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table

Appendix A (pages 20-22 of the article PDF, no caption; each page repeats the header "Prototype / Riester / Micro-life" with SYS, DIA, HR) lists "#" 1-88 and nine integer columns. `HardwareX-2026-PMC13654466-10.1016--j.ohx.2026.e00843-blood-pressure-readings.csv` is its transcription (`extract_table.py` reads the PDF; the file is checked against the cells the screen parsed).

What the paper says about these values (Results):

- "The study cohort consisted of 88 adult volunteers with a mean age of 39.4 ± 11.5 years".
- "For each of the 88 participants, the prototype recorded three repeated measurements of systolic pressure (SYS), diastolic pressure (DIA), and heart rate (HR), the average of which was compared against a single reference measurement taken with each of the Riester and Microlife devices."
- "Table 4 presents the validation results for a representative sample of the study participants, selected from the full cohort of 88 individuals to illustrate a range of blood pressure cases, including both hypertensive patients and healthy individuals. For brevity, only 12 representative measurements are presented in the main manuscript, while the complete set of measurements for all 88 volunteers is provided in Appendix A"
- Ethics statements: "A total of 88 adult volunteers participated in the validation trials. All participants were fully informed about the procedure and provided informed consent prior to their participation. No personally identifiable information was collected, and all data were strictly anonymized."

The article has no data availability statement, and its text contains no mention of simulated, random, synthetic or hypothetical values.

## Finding

The program below regenerates rows 9-88 of all nine columns. It is plain NumPy; the legacy seeded generator is what `np.random.seed` selects.

```python
import numpy as np

np.random.seed(42)
n = 80   # Appendix A rows 9-88

# Prototype: stream positions 0-239
sys_p = np.clip(np.random.normal(128, 13, n), 95, None)
dia_p = np.random.normal(0.55 * sys_p + 15, 8)
hr_p = np.clip(np.random.normal(78, 11, n), None, 110)

# Riester and Micro-life: prototype minus a normal error, stream positions 240-719
sys_r = sys_p - np.random.normal(-2.25, 7.2, n)
dia_r = dia_p - np.random.normal(3.5, 8.9, n)
hr_r = hr_p - np.random.normal(3.6, 3.8, n)
sys_m = sys_p - np.random.normal(-1.5, 10.8, n)
dia_m = np.clip(dia_p - np.random.normal(4.1, 9.7, n), 55, None)
hr_m = hr_p - np.random.normal(5.5, 6.2, n)

# the printed value is the generated one rounded to an integer; element i is Appendix A row 9 + i
columns = [sys_p, dia_p, hr_p, sys_r, dia_r, hr_r, sys_m, dia_m, hr_m]
```

- **Ranges and distributions.** Prototype SYS is normal (mean 128, SD 13), clipped below at 95; Prototype HR is normal (mean 78, SD 11), clipped above at 110; Prototype DIA is normal around `0.55 * SYS + 15` with SD 8. The six reference columns are the prototype column minus a normal error with the mean and SD in the code; the error means and SDs are what the paper calls "mean difference ± standard deviation". Micro-life DIA is clipped below at 55.
- **Stream positions.** Nine consecutive blocks of 80: SYS 0-79, DIA 80-159, HR 160-239, Riester SYS/DIA/HR 240-319, 320-399, 400-479, Micro-life SYS/DIA/HR 480-559, 560-639, 640-719. Draw `i` of every block is Appendix A row `9 + i`.
- **Derived columns.** The Riester and Micro-life columns and Prototype DIA use the **unrounded** (clipped) prototype values; with rounded SYS, Prototype DIA reproduces 71 of 80 rows instead of 80 (`checks.py` 9).
- **Constants.** Each constant is the roundest value consistent with all 80 rows; a grid search over each error's mean and SD leaves an interval of at most ±0.03 in the mean and ±0.03 in the SD, and the stated value lies in it (`checks.py` 10). Clipping only changes 11 cells (`checks.py` 6).
- **The paper never says the readings were simulated** or drawn from a distribution.
- The screen's kit labelled one matched block "DIA"; the column at that position in the PDF is Prototype HR.

`python replay.py` prints, as its last line:

```
720 of 720 claimed cells reproduced (rows 9-88, nine columns; rows 1-8 not claimed).
```

## Published vs generated values

Each cell is *published / generated* (the generated value before rounding, two decimals); the published integer is the generated value rounded. Selected rows: first four, the rows where a clip binds (58: HR 110 and Micro-life DIA 55; 83: SYS 95), and the last two. All 80 rows are in `compare.csv`.

<table>
<tr><th rowspan="2">#</th><th colspan="3">Prototype</th><th colspan="3">Riester</th><th colspan="3">Micro-life</th></tr>
<tr><th>SYS</th><th>DIA</th><th>HR</th><th>SYS</th><th>DIA</th><th>HR</th><th>SYS</th><th>DIA</th><th>HR</th></tr>
<tr><td>9</td><td>134 / 134.46</td><td>87 / 87.19</td><td>67 / 67.28</td><td>142 / 142.41</td><td>83 / 82.83</td><td>70 / 69.74</td><td>137 / 137.34</td><td>80 / 80.28</td><td>64 / 63.86</td></tr>
<tr><td>10</td><td>126 / 126.20</td><td>87 / 87.27</td><td>87 / 86.66</td><td>129 / 129.28</td><td>78 / 78.47</td><td>85 / 85.34</td><td>138 / 138.02</td><td>63 / 63.04</td><td>71 / 70.81</td></tr>
<tr><td>11</td><td>136 / 136.42</td><td>102 / 101.85</td><td>91 / 90.74</td><td>135 / 135.03</td><td>106 / 105.64</td><td>87 / 87.12</td><td>155 / 155.27</td><td>89 / 89.30</td><td>87 / 86.85</td></tr>
<tr><td>12</td><td>148 / 147.80</td><td>92 / 92.14</td><td>69 / 68.97</td><td>144 / 143.82</td><td>70 / 70.02</td><td>65 / 65.19</td><td>147 / 147.10</td><td>91 / 91.21</td><td>73 / 72.79</td></tr>
<tr><td>58</td><td>105 / 105.08</td><td>69 / 68.77</td><td>110 / 110.00</td><td>112 / 111.81</td><td>72 / 72.15</td><td>110 / 110.43</td><td>116 / 116.35</td><td>55 / 55.00</td><td>102 / 101.75</td></tr>
<tr><td>83</td><td>95 / 95.00</td><td>70 / 69.59</td><td>102 / 101.58</td><td>88 / 87.85</td><td>56 / 55.60</td><td>92 / 91.73</td><td>93 / 92.85</td><td>75 / 75.31</td><td>96 / 96.32</td></tr>
<tr><td>87</td><td>129 / 129.19</td><td>77 / 76.53</td><td>71 / 70.72</td><td>129 / 129.11</td><td>74 / 74.05</td><td>55 / 55.42</td><td>126 / 126.43</td><td>85 / 84.94</td><td>67 / 67.47</td></tr>
<tr><td>88</td><td>102 / 102.16</td><td>76 / 76.44</td><td>87 / 87.38</td><td>105 / 105.35</td><td>62 / 61.92</td><td>80 / 79.52</td><td>108 / 108.21</td><td>85 / 84.90</td><td>82 / 82.23</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Paper's summary statistics come from all 88 rows.** Mean ± SD of prototype minus reference over rows 1-88 equals the Results text in all six cases (e.g. Riester SYS −1.85 ± 6.74, Micro-life HR +5.14 ± 6.38). Over rows 9-88 alone they differ (Riester SYS −1.82 ± 6.91).
2. **Table 5 comes from Table 4's 12 rows.** The recomputed values equal Table 5, except Micro-life SYS SD (9.42 recomputed, 9.44 printed). The "with artifact rejection" MAE of Table 6 (4.50, 6.50) equals the Riester mean |difference| of Table 4.
3. **Counts in the Results text match all 88 rows:** SYS within ±5 mmHg of both devices in 16 of 88; HR within ±5 bpm in 32 of 88; most negative SYS differences −25 and −28; most positive DIA differences +23 and +27; largest HR differences +16 and +21.
4. **Table 3 matches the mean of the two reference devices.** The mean of Riester and Micro-life gives SBP 90.5-159.5, DBP 58.0-105.0 and 30 of 88 "hypertensive" (SBP ≥ 140 or DBP ≥ 90), as in Table 3 and the Results. The Prototype columns give 34 and the single devices 31 and 34.
5. **Table 4 is not in Appendix A.** None of its 12 rows equals an Appendix A row (at most 3 of 9 cells in common). The paper says it was "selected from the full cohort of 88".
6. **Bounds.** Without the three clips, 11 of 720 cells would differ by more than 0.5. They bind at row 83 (SYS unclipped 93.94, printed 95), row 58 (HR unclipped 120.38, printed 110) and four Micro-life DIA cells printed 55.
7. **Rounding margin.** The largest |published − generated| over the 720 cells is 0.4996.
8. **Constants and rounding.** Each error's mean and SD is pinned to a few hundredths by the data (`checks.py` 10).
9. **Integers.** All 264 Prototype values are integers although the paper says each is the average of three repeated measurements.

## Not explained

- **Rows 1-8 (72 cells).** They are not on the seed-42 stream at the positions the other rows imply (it would need positions −8 to −1). The recipe at other positions of seed 42 (first 300000 draws), at seeds 0-3000 (`checks.py` 8) and an `rngdetect screen` of the 8-row block (`screen/`: 0 hits, but 8 values per column carry little evidence) did not reproduce them. They may be separately obtained values; this repository cannot say.
- **Origin of Table 4's 12 rows.** They are not Appendix A rows, and no generator was found for them (too few values per column to test).
- **Clip bounds, error constants.** The bounds 95, 110, 55 and the error means and SDs are fitted to the printed table; upper bound of SYS, lower bound of HR and the other columns' bounds, if any, are not visible in the data.
- **Table 3 age and sex data** are not in the paper's tables and were not tested.

## Open checks

- Ask the authors for the original recordings of the 88 volunteers (readings of the three repeated measurements, device exports, session dates).
- Whether Appendix A rows 1-8 and Table 4 come from a different source than rows 9-88.
- No earlier version (thesis, preprint, conference paper) by the authors was searched for or compared.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF screen, 2026-11-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13654466.1/PMC13654466.1.pdf [page 21], column 'p21 col@x96 y94' | `np.random.seed(42)`, then `np.random.normal(128, 13, 76)` | — | 8–75 | 67 of 67 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13654466.1/PMC13654466.1.pdf [page 21], column 'p21 col@x194 y94' | `np.random.seed(42)`, then `np.random.normal(78, 11, 236)` | — | 168–235 | 67 of 67 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13654466.1/PMC13654466.1.pdf [page 21], column 'p21 col@x96 y94' | `np.random.seed(42)`, then `np.random.normal(128, 13, 74)` | — | 8–73 | 66 of 66 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13654466.1/PMC13654466.1.pdf [page 21], column 'p21 col@x194 y94' | `np.random.seed(42)`, then `np.random.normal(78, 11, 209)` | — | 180–208 | 29 of 29 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `HardwareX-2026-PMC13654466-10.1016--j.ohx.2026.e00843-blood-pressure-readings.csv` | Appendix A, 88 rows, transcribed from the PDF |
| `extract_table.py` | reads `sources/10.1016--j.ohx.2026.e00843.pdf` and writes that CSV |
| `replay.py` | the generating program, compares every cell, writes `compare.csv` |
| `compare.csv` | published, generated (exact) and diff for rows 1-88; rows 1-8 have no generated value |
| `checks.py` | summary statistics, counts, Table 3/4/5 checks, clip checks, seed search for rows 1-8 |
| `screen/` | the `rngdetect screen` input (rows 1-8) and its output |
| `requirements.txt` | `numpy`, `pymupdf` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python extract_table.py   # needs sources/10.1016--j.ohx.2026.e00843.pdf (open-access PDF, not committed)
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated.** None in the article.
