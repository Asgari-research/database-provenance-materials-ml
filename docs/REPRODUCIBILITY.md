# Reproducibility

This release supports three levels of verification: a frozen numerical audit, regeneration of the published figures, and full recomputation from raw inputs, which has been carried out independently (below).

**Frozen numerical audit.** All supplied main and supplementary figure PDFs, source-data workbooks, publication CSV/Parquet tables, and the frozen scientific configuration are archived under `results/`. The release checker verifies file integrity and a small set of figures-to-tables relationships without using any third-party raw databases. The independent plots show the stored statistics but do not aim to reproduce the original panel geometry, typesetting or layout.

**Figure regeneration.** `publication_figures/` redraws the submitted Figures 1–5 and S1–S8 from the frozen source data without third-party inputs; regenerating them reproduces the text and values of all 13 submitted figures. See `publication_figures/README.md`.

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

The third-party raw datasets and the original caches are not redistributed, so a rerun depends on re-acquiring the inputs. The versions identified for the frozen run are listed in `DATA_SOURCES.md`, and `reproducibility/linux_rerun/` automates their download and checks. Keep `pymatgen` and `jarvis-tools` out of the environment when reproducing the frozen numbers, as in the original run: either package changes formula and element handling.

## Independent rerun (December 2026)

The full analysis was rerun from raw inputs on Linux (the original ran on Windows) with the recorded settings, by a co-author who did not run the original analysis. Scripts, logs and the comparison are in `reproducibility/linux_rerun/`.

- All 17 headline checks of `scripts/check_release.py` pass on the rerun.
- Of 59 tables and source-data sheets compared cell by cell, 22 are identical and 2 agree within a relative 1e-4. Of the 34 flagged as different, 9 differ by less than 0.1%, 5 differ only in text (path separators and identifiers hashed from paths) and 1 is a run-history log.
- The remaining differences are concentrated in decision metrics (top-k recall, false-elite rate, selection regret), not in error and rank metrics. For example, the external false-elite fraction is 0.630 (range 0.31–0.89) frozen and 0.632 (range 0.31–0.90) in the rerun.
- Model-fitting results differ only in the 4th–6th significant figure, as expected across operating systems and library builds.

## Sensitivities found by the rerun

1. **File order.** File discovery walks the data folder with `os.walk` and does not sort the result. Windows (NTFS) lists folders alphabetically and Linux (ext4) in hash order, so rows are concatenated in a different order and seeded samples draw different rows. For example, the Figure 2a PCA sample has the same number of rows per database but different rows (PC1 explains 19.0% rather than 18.4% of the variance).
2. **Tie-breaking in top-k selection.** `_v23_top_set` selects the top k with `np.argsort`, which is not a stable sort. When values tie at the k-th position, row order decides which records count as elite. Elite-screening metrics on targets with tied values (most likely band gaps, where many materials share a value of zero) are therefore sensitive to row order, while Spearman and RMSE for the same rows agree to about 1e-6. Tie counts at the cut-off have not yet been checked directly.

### Implications for elite metrics

Elite-set metrics should be read as estimates whose uncertainty includes tie resolution: their central values move little between the frozen run and the rerun, but individual confidence bounds on tie-heavy band-gap targets can shift (for MP-derived→AFLOW-2 band gap, the lower 95% bound of the false-elite rate is 0.566 frozen and 0.913 in the rerun). The headline elite-selection values reported in the article, the mean external false-elite fraction and its range, change by at most 0.01.

## Frozen release versus later fixes

**Every value reported in the article comes from the frozen v30.5 release in `results/`.** The frozen pipeline code is deliberately left unchanged so that it remains the code that produced those values. The following fixes are recommended and will be released separately as a later, tagged version; they do not alter the frozen results:

- sort the discovered file list so row order does not depend on the operating system;
- use a stable sort with an explicit tie rule in `_v23_top_set` (for example `np.argsort(values, kind="stable")` on a sorted, keyed table), or report top-k metrics with ties counted explicitly;
- record the versions of all packages used, including lightgbm and openpyxl, which the original run did not record.

## Figure and table lineage

`results/figures/main/Figure_1.pdf` through `Figure_5.pdf` are associated with `results/source_data/publication/Figure_1_SourceData.xlsx` through `Figure_5_SourceData.xlsx`. Companion data and key tables sit alongside those workbooks. See `RESULTS_INDEX.md` for the panel-level sheet map and the exact provided table inventory. Eight supplementary figure PDFs are also included.

## Frozen distinctions

The risk model is not recalibrated using the frozen OQMD or AFLOW outcomes. Label-budget experiments and the enriched AFLOW reservoir are later sensitivity analyses. Top-5% elite selection is a separate evaluation from global Spearman rank performance. The 30-case identity audit is a single-review demonstration, not an external prevalence estimate.
