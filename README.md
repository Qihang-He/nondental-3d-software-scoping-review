# Nondental 3D software in dentistry: reproducibility materials

This repository accompanies _Application of Nondental 3D Software in Dentistry: A Scoping Review_ (manuscript JJOD-D-26-01944, Journal of Dentistry).

## Final analysis (855 studies)

The final analysis is in [09_final_855_release](09_final_855_release/). That directory is self-contained: it includes the locked study-level data, 139 standardised software labels, the analysis matrix, clustering and stability results, permutation tests, the complete publication-date evidence, counts and regression statistics, and scripts to check them. Start with its `README.md`, run `python reproduce.py` with NumPy, SciPy and scikit-learn, and run `python verify.py` for the date and trend checks.

All 855 studies have a verified publication half-year. The primary trend uses all 855 studies (43 in 2020-H2 to 128 in 2026-H1; 5.63 studies per half-year, or 4.23 without the final interval). The sensitivity analysis uses the 813 studies with sufficiently precise dates in the original search records (43 to 118; 5.18 and 3.99). The existing figshare record (https://doi.org/10.6084/m9.figshare.33900364) retains the historical releases; the final analysis files are provided here in `09_final_855_release/`.

## Historical materials

The earlier folders in this repository and the original figshare deposit preserve the earlier 834-study analysis for provenance. Their documentation and results refer to that earlier dataset. `HISTORICAL_README.md` is the former repository README, retained for orientation. Historical screening materials include the original search strategies, prompts, full-text reassessment scripts and logs; each main screening run has 2,540 raw response records, and the 23 additional titles have 69 classifications with response texts. There was no 200-record human validation set.
