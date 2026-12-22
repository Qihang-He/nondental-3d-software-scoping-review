# Application of Nondental 3D Software in Dentistry: A Scoping Review
## Final reproducibility archive (855 studies)

**Manuscript:** JJOD-D-26-01944, *Journal of Dentistry*  
**Repository DOI:** 10.6084/m9.figshare.33900364  
**Code repository:** https://github.com/Qihang-He/nondental-3d-software-scoping-review

Use this 855-study release for the final analysis. It contains the locked study-level data, 139 standardised software labels, the analysis matrix, clustering and stability results, permutation tests, publication-date evidence and scripts to check the reported results. The earlier 834-study deposit remains unchanged for provenance.

### Publication-date series

All 855 studies now have a verified publication half-year. `Counts.csv` has three columns: `archived` is the 813-study series based only on dates in the original search records; `added` gives the additional date evidence; `expanded` is the final 855-study primary series (archived + added). `analysis.csv` retains its original `Half2` search field; join `Evidence.csv` by `Record key` to recover the 42 additional half-year assignments. No dates were imputed.

Two author-confirmed dates resolve the previously year-only records:

- Study 197 (record `ZRTG4C5T`): 2024-03-11, **Date of Publication**, assigned to 2024-H1.
- Study 333 (record `RSUECYHG`): 2025-01-17, **Published online**, assigned to 2025-H1. The formal issue gives the year 2025 but no issue month; the online date is used with this source field.

| Series | Studies | 2020-H2 | 2026-H1 | Slope per half-year | Slope excluding 2026-H1 |
|---|---:|---:|---:|---:|---:|
| Primary (all verified half-years) | 855 | 43 | 128 | 5.6329 | 4.2273 |
| Sensitivity (original search dates only) | 813 | 43 | 118 | 5.1783 | 3.9909 |

### Reproduction

Run `python reproduce.py` with Python 3 and NumPy, SciPy and scikit-learn installed. Run `python verify.py` to check the date evidence, counts and regression statistics with the standard library. The scripts check the analysis from the coded data; they do not repeat screening, model calls or manual adjudication.

`analysis.csv` and `matrix.csv` are joined by row and `Record key`/`Key`. Keep row order for tie handling. The matrix contains 12 disciplines, six application scenarios and seven software families; clustering uses the last 13 columns. `K.csv` uses -1 for the original order. `orders.csv` records 20 shuffles and `bootstrap.csv` records 100 resamples. The two contingency tests permute intact software-family profiles 10,000 times each. `Counts.csv`, `Stats.csv`, `Evidence.csv` and `verify.py` implement the date-based series described above. `dates.csv` and `trend.csv` preserve the original 813-study series. File checksums are in `SHA256.txt`.

### Historical materials

The earlier 834-study deposit is retained separately and its documentation applies to that earlier analysis only. It includes the original search strategies, screening and exclusion prompts, full-text reassessment scripts, outcome coding prompts and outputs. The Chinese outcome prompt was used for coding. Each of the three main screening runs has 2,540 raw response records; for 23 additional titles, `screening_run_extra_parsed.csv` preserves 69 classifications and response texts. There was no 200-record human validation set. The three-run classifications document consistency, not screening validity; the final manuscript reports these limitations.
