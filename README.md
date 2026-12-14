# Database provenance in materials machine learning

A research archive for examining how database origin, representation, target definitions and material identity affect the reliability of materials machine-learning predictions. The code covers MOF databases, cross-source inorganic data, controlled out-of-distribution tests, frozen external evaluation and destination-label adaptation.

This repository holds the **analysis code and the frozen numerical results** for the article *Database provenance is an experimental variable in materials machine learning* (M. Asgari, U. Abdullah and A. J. Fletcher), including the figures, figure-generation scripts, source-data workbooks, analysis tables, provenance records and an independent rerun. The manuscript and Supplementary Information are deliberately not stored here, so the archive remains useful as the article evolves.

**Quick guide for reviewers**

| Task | Where | Needs raw data? |
|---|---|---|
| Check the frozen numbers and files | `python scripts/check_release.py` | No (minutes) |
| Regenerate the published figures from the frozen source data | [`publication_figures/`](publication_figures/README.md) | No (minutes) |
| Inspect the values behind each figure panel | `results/source_data/publication/Figure_N_SourceData.xlsx` | No |
| See the independent rerun from raw inputs and how it compares | [`reproducibility/linux_rerun/`](reproducibility/linux_rerun/README.md) | No (report); yes to repeat it |
| Recompute the whole study | `database_imprint_pipeline.py` (below) | Yes (about a day) |

## What is included

- `database_imprint_pipeline.py` — full scientific analysis and checkpointed recomputation.
- `finalize_publication_outputs.py` — presentation finalizer for a *complete* local results tree; not needed to inspect the frozen release.
- `build_publication_bundle.py` — gated archive builder for the complete results tree.
- `results/figures/` — five main and eight supplementary figures (PDF) as rendered by the v30.6 pipeline.
- `publication_figures/` — scripts that redraw the submitted Figures 1–5 and S1–S8 from the frozen source data, and the submitted figure PDFs.
- `reproducibility/linux_rerun/` — an independent rerun of the full analysis from raw inputs on Linux, with its scripts and a cell-by-cell comparison against `results/`.
- `results/source_data/publication/` — five Excel source-data workbooks and companion CSV/Parquet/pickle data.
- `results/source_tables/` — numeric and diagnostic source tables used by the study.
- `results/provenance/` — run configuration, original full-run inventory, software versions and freeze audit.
- `scripts/` — integrity checks, a small independent results summary, and full-run launchers.
- `docs/` — source descriptions, scientific decisions and reproducibility boundaries.

## Check the frozen release (no raw datasets required)

Use Python 3.11 and install the packages listed in `requirements.txt` or create the Conda environment:

```powershell
conda env create -f environment.yml
conda activate database-imprint
python scripts/check_release.py
python tests/smoke_test.py
python scripts/plot_frozen_summaries.py
```

`check_release.py` compares the bundled files against the SHA-256 inventory (text files are compared with line endings normalised, so a git checkout on any platform passes), inspects all figure PDFs and Excel workbooks, and checks key numerical tables. `plot_frozen_summaries.py` makes simple plots from frozen tables in `results_generated/`; these are independent audit views, **not replacements for the original figure panels**. The publication figures are already in `results/figures/`.

If an optional scientific dependency is unavailable, the release checker can still be run with a smaller installation:

```powershell
python -m pip install numpy pandas matplotlib openpyxl pymupdf
python scripts/check_release.py
```

## Recompute the scientific study

An end-to-end rerun requires the original third-party database snapshots and the same input layout. Those third-party datasets and the original intermediate caches/checkpoints are **not** redistributed in this repository. To run with locally acquired raw inputs:

```powershell
python database_imprint_pipeline.py --data-root "D:\materials_data" --output-root ".\runs\study" --save-mode thorough --ram-mode light --comprehensive-level publication --n-jobs 1 --export-pdf
```

Rerun the same command after interruption to resume. Do not set `--force` unless intentionally discarding checkpoints. The original run manifest documents `python=3.11`, seed `42`, `save_mode=thorough`, `ram_mode=light`, `comprehensive_level=publication`, and `n_jobs=2`. The example uses one worker for lower memory use; it is **not a claim of bitwise reproduction**.

The input sources and the versions identified for the frozen run are listed in [Input data](docs/DATA_SOURCES.md). To reproduce the frozen numbers, keep `pymatgen` and `jarvis-tools` out of the environment, as in the original run: either package changes formula and element handling. The scripted rerun in `reproducibility/linux_rerun/` downloads the external inputs, checks them and runs the pipeline with the recorded settings.

## Independent rerun and the frozen release

An independent rerun from the raw inputs on a different operating system (Linux, versus Windows for the original) reproduced all 17 headline checks of `scripts/check_release.py`. Error and rank metrics agree closely; the remaining differences are concentrated in elite-screening metrics on targets with tied values. The report, the differing cells and side-by-side figure renders are in [`reproducibility/linux_rerun/rerun_v30_5_20261208/`](reproducibility/linux_rerun/rerun_v30_5_20261208/FINDINGS.md).

Two implementation details explain those differences:

1. **File order.** Input discovery uses `os.walk` without sorting, so rows are concatenated in an order that depends on the file system, and seeded samples draw different rows.
2. **Tie-breaking in top-k selection.** The elite set is chosen with `np.argsort`, which is not a stable sort, so when values tie at the cut-off, row order decides which records count as elite.

**All values reported in the article come from the frozen v30.5 release in `results/`, and the frozen code is left unchanged so that it matches them.** Fixes for these two points (sorted file discovery; a stable sort with an explicit tie rule) will be released separately, as a later tagged version, and will not alter the frozen results. See [Reproducibility](docs/REPRODUCIBILITY.md) for details.

## How to use the results

The five `Figure_N_SourceData.xlsx` workbooks are the most direct way to inspect the numerical inputs to the main figures. The corresponding PDF figures are in `results/figures/main/`. Tables, split registries, predictions and source-specific analyses are indexed in [Results guide](docs/RESULTS_INDEX.md). Original scientific data are preserved; paths in a public manifest are redacted for portability.

The OQMD and AFLOW tests are frozen external evaluations, distinct from later adaptation and sensitivity analyses. Repeated models are not independent deployment episodes. The 30-case identity exercise is a single-review audit and does not estimate population-wide matching prevalence. The study's claim boundaries are explained in [Scientific safeguards](docs/ANALYSIS_GUARDRAILS.md).

## Citation and reuse

Please cite the associated article once bibliographic details are final; a DOI-bearing snapshot of the frozen release will be archived on Zenodo at publication. `CITATION.cff` provides provisional software metadata. The MIT licence covers the original software and documentation, not third-party data obtainable from external providers; consult the original datasets' respective terms.
