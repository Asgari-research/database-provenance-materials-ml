# What the differences mean

All 17 headline checks from `scripts/check_release.py` pass on the rerun. Of the 59 tables and source-data sheets
compared, 22 are identical and 2 agree within a relative 1e-4. Of the 34 flagged as different, 9 differ by less
than 0.1%, 5 differ only in text (Windows vs Linux path separators, and identifiers hashed from paths) and 1 is a
run-history log. The remaining differences are concentrated in decision metrics (top-k recall, false-elite rate,
selection regret) rather than in error and rank metrics.

## Causes

1. **File order.** File discovery walks the data folder with `os.walk` and does not sort the result. Windows (NTFS)
   lists folders alphabetically and Linux (ext4) in hash order, so rows are concatenated in a different order and
   seeded samples draw different rows. The Figure 2a PCA sample has the same number of rows per database but
   different rows; PC1 explains 19.0% of the variance (18.4% in the frozen results).
2. **Ties in top-k selection.** `_v23_top_set` selects the top k with `np.argsort`, which is not a stable sort, so
   when values tie at the k-th position, row order decides which records count as elite. The largest differences
   are in band-gap decision metrics: for MP-derived to AFLOW-2 band gap, the lower 95% bound of the false-elite rate
   is 0.566 frozen and 0.913 here, while Spearman and RMSE for the same rows agree to about 1e-6. This pattern is
   consistent with ties in band-gap values; tie counts at the cut-off have not been checked directly.
3. **Numerical differences in model fitting** in the 4th–6th significant figure (for example AFLOW-2 frozen RMSE
   0.691832 vs 0.691854), as expected across operating systems and library builds. The original run's lightgbm
   and openpyxl versions were not recorded.

## Inventory

Table 1 reports 9 MOF databases or source families in the original run and 8 here (core_mof_2024, mofsimplify,
arc_mof, mosaec_db, qmof, csd_mof_collection, core_mof_2025, csd_modified). The repository does not record the
original's ninth label; the original run's `profiles/file_discovery.csv` would show it. The rerun discovered 502
of the 508 table-like MOF files on disk; the 6 not discovered are MOFSimplify model split files
(`models/solvent` and `models/thermal`, train/val/test), excluded by the discovery rules the original run also used.

## Reported values that change

| Table 1 item | Frozen | Rerun |
|---|---|---|
| MOF databases / source families profiled | 9 | 8 |
| External false-elite fraction (mean; range) | 0.630; 0.31–0.89 | 0.632; 0.31–0.90 |
| AFLOW local learnability, label-enriched ρ | 0.144 | 0.143 |

## Possible fixes in the pipeline (not applied here)

- Sort the discovered file list so row order does not depend on the operating system.
- Use a stable sort with an explicit tie rule in `_v23_top_set` (for example `np.argsort(values, kind="stable")`
  on a sorted, keyed table), or report top-k metrics with ties counted explicitly.
- Record the versions of all packages used.
