# Reproducibility

This release supports two distinct levels of verification.

**Frozen numerical audit.** All supplied main and supplementary figure PDFs, source-data workbooks, publication CSV/Parquet tables, and the frozen scientific configuration are archived under `results/`. The release checker verifies file integrity and a small set of figures-to-tables relationships without using any third-party raw databases. The independent plots show the stored statistics but do not aim to reproduce the original panel geometry, typesetting or layout.

**Full scientific recomputation.** `database_imprint_pipeline.py` is the original v30.5 scientific calculation with shortened documentation. The subsequent v30.6 presentation finalizer refines figures/tables without rerunning models. A faithful end-to-end recomputation requires the exact source snapshots, their preparation steps and any controlled crosswalk inputs. Those inputs, the original result tree, checkpoint state and many intermediate metric files were not supplied. The original run manifest lists 3,318 entries in the full results tree; it is a historical inventory, **not** a list of files present in this repository.

## Original computation

- Python 3.11.15 on Windows (as reported by the supplied environment record).
- Scientific pipeline identifier: `30.5-local-comparator-repair`.
- Presentation identifier: `30.6-presentation-freeze`.
- Seed `42`; thorough saving; light RAM profile; publication-level analyses; originally two workers.
- Sample caps and missingness thresholds are in `results/provenance/run_manifest_public.json`.
- `results/provenance/NUMERICAL_FREEZE_AUDIT.csv` records the numeric Table 1 freeze check.

Do not mistake the listed recorded versions for a fully resolved dependency lockfile. The installed environment recorded scikit-learn 1.9.0, NumPy 2.4.6, pandas 3.0.3, SciPy 1.17.1 and PyArrow 24.0.0. Some optional modules were unavailable on that machine. The Conda and pip files specify compatible ranges and are not exact environment replicas.

## Full recomputation procedure

1. Obtain the original inputs from the source providers described in `DATA_SOURCES.md`, including the required CFID, raw MOF and Matbench files and audit/crosswalk inputs. Respect applicable licence terms.
2. Inspect the discovery and external-data loaders to confirm the input directory layout. In particular, external data are expected under `<data-root>/paper1_database_imprint/raw/` with JARVIS/Matbench subtrees; other MOF tables are discovered recursively.
3. Create a Python 3.11 environment. Run `python database_imprint_pipeline.py --help` to inspect all supported memory, output and level settings.
4. Use a fresh output folder for a new study; keep that same folder to resume. Use `--save-mode thorough --ram-mode light --comprehensive-level publication --random-seed 42 --n-jobs 2 --export-pdf` to approximate the recorded configuration.
5. Check the final QA tables, frozen external predictions and source-data workbooks against the archived values. Use the presentation finalizer **only with a complete output tree**; it cannot work from the compact GitHub figures alone.

Because the original raw datasets and full caches were not provided, the public package does **not** guarantee that the exact paper results are recoverable by simply running the main pipeline from an empty directory. The missing inputs should be archived separately before describing the study as end-to-end reproducible.

## Figure and table lineage

`results/figures/main/Figure_1.pdf` through `Figure_5.pdf` are associated with `results/source_data/publication/Figure_1_SourceData.xlsx` through `Figure_5_SourceData.xlsx`. Companion data and key tables sit alongside those workbooks. See `RESULTS_INDEX.md` for the panel-level sheet map and the exact provided table inventory. Eight supplementary figure PDFs are also included.

## Frozen distinctions

The risk model is not recalibrated using the frozen OQMD or AFLOW outcomes. Label-budget experiments and the enriched AFLOW reservoir are later sensitivity analyses. Top-5% elite selection is a separate evaluation from global Spearman rank performance. The 30-case identity audit is a single-review demonstration, not an external prevalence estimate.
