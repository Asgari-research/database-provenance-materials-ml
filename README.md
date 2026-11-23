# Database provenance in materials machine learning

A research archive for examining how database origin, representation, target definitions and material identity affect the reliability of materials machine-learning predictions. The code covers MOF databases, cross-source inorganic data, controlled out-of-distribution tests, frozen external evaluation and destination-label adaptation.

This repository holds the **analysis code and the frozen numerical results**, including the figures, source-data workbooks, analysis tables and provenance records. The manuscript and Supporting Information are deliberately not stored here, so the archive remains useful as the article evolves.

## What is included

- `database_imprint_pipeline.py` — full scientific analysis and checkpointed recomputation.
- `finalize_publication_outputs.py` — presentation finalizer for a *complete* local results tree; not needed to inspect the frozen release.
- `build_publication_bundle.py` — gated archive builder for the complete results tree.
- `results/figures/` — five main and eight supplementary figures (PDF).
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

`check_release.py` compares the bundled files against the SHA-256 inventory, inspects all figure PDFs and Excel workbooks, and checks key numerical tables. `plot_frozen_summaries.py` makes simple plots from frozen tables in `results_generated/`; these are independent audit views, **not replacements for the original figure panels**. The publication figures are already in `results/figures/`.

If an optional scientific dependency is unavailable, the release checker can still be run with a smaller installation:

```powershell
python -m pip install numpy pandas matplotlib openpyxl pymupdf
python scripts/check_release.py
```

## Recompute the scientific study

An end-to-end rerun requires the original third-party database snapshots and the same input layout. Those large datasets and the original intermediate caches/checkpoints are **not** present in these ZIPs. To run with locally acquired raw inputs:

```powershell
python database_imprint_pipeline.py --data-root "D:\materials_data" --output-root ".\runs\study" --save-mode thorough --ram-mode light --comprehensive-level publication --n-jobs 1 --export-pdf
```

Rerun the same command after interruption to resume. Do not set `--force` unless intentionally discarding checkpoints. The original run manifest documents `python=3.11`, seed `42`, `save_mode=thorough`, `ram_mode=light`, `comprehensive_level=publication`, and `n_jobs=2`. The example uses one worker for lower memory use; it is **not a claim of bitwise reproduction**.

The exact raw input snapshots, complete old results directory and intermediate caches were not supplied for this GitHub preparation. Therefore we have tested the **published artifact integrity and a computational smoke test**, but cannot certify that a fresh raw-data recomputation produces all original tables. See [Reproducibility](docs/REPRODUCIBILITY.md) and [Input data](docs/DATA_SOURCES.md) before making a stronger claim.

## How to use the results

The five `Figure_N_SourceData.xlsx` workbooks are the most direct way to inspect the numerical inputs to the main figures. The corresponding PDF figures are in `results/figures/main/`. Tables, split registries, predictions and source-specific analyses are indexed in [Results guide](docs/RESULTS_INDEX.md). Original scientific data are preserved; paths in a public manifest are redacted for portability.

The OQMD and AFLOW tests are frozen external evaluations, distinct from later adaptation and sensitivity analyses. Repeated models are not independent deployment episodes. The 30-case identity exercise is a single-review audit and does not estimate population-wide matching prevalence. The study's claim boundaries are explained in [Scientific safeguards](docs/ANALYSIS_GUARDRAILS.md).

## Citation and reuse

Please cite the associated article once bibliographic details are final. `CITATION.cff` provides provisional software metadata. The MIT licence covers the original software and documentation, not third-party data obtainable from external providers; consult the original datasets' respective terms. Confirm the licence and repository ownership before public release.

## Publishing on GitHub

See [Windows PowerShell upload instructions](docs/GITHUB_PUBLISH.md) and [file provenance](docs/FILE_PROVENANCE.md). The repository name proposed for the public release is `database-provenance-materials-ml`.
