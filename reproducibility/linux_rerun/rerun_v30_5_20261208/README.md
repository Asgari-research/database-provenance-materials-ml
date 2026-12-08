# Linux rerun of v30.5 — 20261208

Independent rerun of the full analysis from raw inputs with the scripts in `../scripts/`, compared with the frozen `results/`. `REPRODUCIBILITY_REPORT.md` has the full comparison.

## Result

- Status counts: CLOSE 2, DIFFERENT 34, IDENTICAL 22, MISSING 1
- Headline checks on the rerun: 17 of 17 PASS

## What ran

- Code: Asgari-research/database-provenance-materials-ml at da87d3f624cc66a4689b85a6717e0842544f038c
- Pipeline: 30.5-local-comparator-repair
- Settings: save_mode=thorough ram_mode=light comprehensive_level=publication n_jobs=2
- Pipeline start and end: 2026-12-07 22:59:23 to 2026-12-08 16:19:49
- Output size: 32G

## Machine and environment

| Item | Value |
|---|---|
| CPU | Intel(R) Core(TM) i5-6500 CPU @ 3.20GHz (4 logical cores) |
| RAM | 15 GB |
| OS | Ubuntu 26.04.1 LTS, kernel 7.0.0-48-generic |
| Python | Python 3.11.18 |
| Key packages | ijson==3.5.1, joblib==1.6.0, lightgbm==4.7.0, matplotlib==3.11.0, networkx==3.6.1, numpy==2.4.6, openpyxl==3.1.5, pandas==3.0.3, pyarrow==24.0.0, scikit-learn==1.9.0, scipy==1.17.1 |

## Stage timings

| Pipeline block | Duration |
|---|---:|
| dependency and external-data preflight | 0 min |
| data discovery and column profiling | 1 h 49 min |
| MOF harmonization and auxiliary registries | 16 min |
| descriptor-space and database-shift analysis | 37 min |
| within-database ML and feature-scope audit | 3 h 07 min |
| cross-database transfer and interpretation | 6 min |
| external provenance, OOD, frozen reliability and human identity audit | 8 h 15 min |
| AFLOW labelled-data utilization sensitivity | 2 h 49 min |
| destination-label adaptation with local-only comparator | 20 min |
| final tables, figures, source data and QA | 1 min |
| **Total** | **17 h 20 min** |

## Files

| File | Content |
|---|---|
| `REPRODUCIBILITY_REPORT.md` | Headline checks (frozen vs rerun) and the status of every table and source-data sheet |
| `summary.csv` | The same per-item status in machine-readable form |
| `diffs/` | First differing cells of each table that is not identical |
| `figures/` | Frozen and rerun renders of main Figures 1–5 |
| `logs/` | Preflight, input manifest with SHA-256, package versions, presentation-pass and comparison logs, last 200 pipeline log lines |

Not included: the run outputs (about 39 GB) and the raw inputs (third-party data).
