# Application of Nondental 3D Software in Dentistry: A Scoping Review
## Reproducibility archive

**Manuscript:** JJOD-D-26-01944, *Journal of Dentistry*
**Repository DOI:** 10.6084/m9.figshare.33900364
**Code repository:** https://github.com/Qihang-He/nondental-3d-software-scoping-review

## Revised analysis (855 studies)

Use [figshare version 13](https://doi.org/10.6084/m9.figshare.33900364.v13) and select [JJOD-D-26-01944_R34_855.zip](https://ndownloader.figshare.com/files/72844915). Extract it and run `python reproduce.py` with NumPy, SciPy and scikit-learn installed. The package contains the locked study data, 139 software labels, the analysis matrix, clustering and stability checks, permutation tests and date evidence. Figure 2a uses the 853 dated studies in the expanded series as the primary analysis. The 813 studies with sufficiently precise dates in the search records form the sensitivity analysis. R34 supersedes the analysis labels in the earlier 855-study ZIP. The study data and numerical results are unchanged.

| Analysis | Studies | 2020-H2 | 2026-H1 | Increase per half-year | Without 2026-H1 |
|---|---:|---:|---:|---:|---:|
| Primary | 853 | 43 | 128 | 5.60 | 4.17 |
| Sensitivity | 813 | 43 | 118 | 5.18 | 3.99 |

Use the expanded and archived columns in Counts.csv, respectively. Two studies with only a publication year remain in the review but are excluded from both trend analyses. File checksums are in SHA256.txt.

## Historical materials (834 studies)

The folders below and the original deposit ZIP preserve the earlier analysis. They document its provenance. Use the revised ZIP for current counts. The following clarifications supersede earlier descriptions.

- Each main screening run in `04_logs` contains 2,540 response records. For 23 additional titles, `screening_run_extra_parsed.csv` contains 69 classifications and response texts in the 原始返回 field. There are no separate raw request logs for those supplementary calls in the deposit.
- Use the Chinese outcome prompt in `01_protocol`. Some definitions in the English translation differ.
- There was no 200-record human validation set. The historical author check covered 100 included and 50 excluded records.

---

## 1. How the included set was built

The decisive eligibility criterion is the **explicit use of a named third-party nondental 3D software
package**, which is normally reported in the methods or results of the full text rather than in the
abstract. The criterion was therefore applied in two stages.

| Stage | Scope | Outcome |
|---|---|---|
| Title/abstract screening (model-assisted) | 2,556 unique records | 1,943 excluded: 1,132 no named nondental 3D software, 572 outside dentistry, 238 not an original research report, 1 outside the date window |
| Full-text re-assessment of excluded records | 1,168 excluded records with a retrievable full text | 304 met the criteria and were added |
| Reverse check of records already selected | same standard applied in the opposite direction | 4 records removed; 3 software annotations corrected |
| Software-scope audit | packages that are not nondental 3D software | 8 records removed |
| Date-window check | publication after 30 June 2026 | 3 records removed |
| Final audit | narrative reviews; unsupported software annotations | 2 records removed |
| Evidence audit | neither full text nor abstract names a nondental package | 19 records removed |

The included set therefore changed from 566 in the first version to **834 studies**. 775 excluded
records had no retrievable full text and could not be re-assessed; this residual uncertainty is stated
in the manuscript.

### PRISMA chain (`05_results/prisma_flow.json`)

```
identified             PubMed 1,727 | Web of Science 1,695 | IEEE Xplore 304  = 3,726
duplicates removed     1,170
screened (title/abs)   2,556
excluded at stage 1    1,943   (1,132 no software / 572 outside dentistry / 238 article type / 1 date)
carried to full text   613     (47 excluded at full text)
re-assessed in full text 1,168 excluded records (775 without a retrievable full text)
recovered              304
removed by audits      36      (17 + 19)
included               834
```

## 2. Repository map

| Folder | Contents |
|---|---|
| `01_protocol/` | Screening prompt, config template, verification sampling design |
| `02_scripts/` | Every script, organised by analysis stage (see `MANIFEST.csv`) |
| `03_search_strategies/` | Complete search strings and database exports for PubMed, Web of Science and IEEE Xplore |
| `04_logs/` | Raw responses and parsed labels of all screening runs, agreement analysis, exclusion reasons, the full-text re-assessment pass, outcome coding |
| `05_results/` | Statistics core, PRISMA chain, contingency statistics, clustering parameters and labels, per-record traceability of every dataset change |
| `06_data/` | Locked analysis dataset, eligibility audit, software glossary, screening corpus, PDF-to-record matching |
| `07_supplementary/` | The manuscript's Supplementary Files 3, 5 and 6 |
| `08_verification/` | Sampling outputs, the evidence pack for the sampled records, and the per-record verdicts with evidence level and supporting passage |

## 3. Model and API details

Screening and coding used the DeepSeek chat-completions API with the identifier `deepseek-chat`,
decoding parameters `temperature = 0.1`, `max_tokens = 300–500`, `stream = false`. The identifier is
a rolling alias and is not pinned to a version; the `model` field returned by the API resolved to
`deepseek-flash` (DeepSeek-V4.1-Flash) at the time of the calls. Every entry in `04_logs/` records the
request timestamp, the returned model identifier, the provider response id, the returned content and
the latency. Calls were made on 10 September 2026 (screening and the exclusion-reason pass) and
12 September 2026 (full-text reason assignment).

Screening was repeated three times on the locked corpus with an identical prompt: 94.3% of records
received the same label in all three runs (Fleiss' κ = 0.936; pairwise agreement 95.1–98.2%). This
measures **reproducibility of the procedure, not its accuracy**. Accuracy against the full-text
verdict is reported in Table 1 of the manuscript (sensitivity 65.1%, 95% CI 61.8–68.2; specificity
94.8%; positive predictive value 92.3%; negative predictive value 74.0%; accuracy 80.3%, over the
1,781 records with a full-text verdict).

**Language of the prompt.** The screening prompt was written and issued in Chinese, the working language of the research team. The exact prompt as sent is `01_protocol/screening_prompt.txt`, and an English translation is supplied beside it as `01_protocol/screening_prompt_EN.txt`. Comments in some scripts are also in Chinese. Nothing else depends on language: the recorded labels are include/unsure/exclude and every derived table is in English.

**No API key is stored in this archive.** `01_protocol/config.example.json` shows the expected
configuration; the analysis stages in `run_pipeline.py` reproduce every reported number from the
deposited logs without any model call.

## 4. Author verification

One author re-examined 100 randomly selected included studies and 50 records that remained excluded
after re-assessment, comparing the recorded software, discipline and scenario with the archived full
text; all 150 records were confirmed. This is a check of transcription fidelity, not an independent
second screening. The sampling design is in `01_protocol/verification_sampling_design.json`; the
per-record verdicts are in `08_verification/` and in Supplementary Files 3 and 4 of the manuscript.

## 5. Environment

Python 3.11 with pandas, numpy, scipy, statsmodels, scikit-learn, matplotlib, python-docx and
openpyxl. The figures were produced by `02_scripts/06_figures/` at 190 mm width and 600 dpi, with
fonts embedded (PDF font type 42) and no text below 6 pt.

## 6. Licence and citation

Code and derived tables: MIT (`LICENSE`). Cite both the article and this archive (`CITATION.cff`).
The archive is versioned; the version described here is the one deposited with the manuscript.

## 7. Note on anonymisation

The data files contain no author-identifying information: country is recorded as an ISO-3 code and no
institutional field is present. The article is under double-anonymous review, so author names appear
only in `CITATION.cff` and in the code-repository URL, which are not part of the anonymised manuscript
file.

