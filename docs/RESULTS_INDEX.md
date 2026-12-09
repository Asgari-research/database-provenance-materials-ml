# Results and source-data guide

The `results/` directory contains the supplied frozen numerical evidence. It is version-independent of the article text.

| Figure | Main topic | Source workbook sheets |
|---|---|---|
| 1 | Study design, episode structure and claim boundary | `architecture`, `claim_gate`, `episodes` |
| 2 | MOF harmonization, representation, QMOF information scope and identity | `cp_rescue`, `representation_imprint`, `qmof_scope`, `crosswalk_summary`, `shift_vs_transfer` |
| 3 | External transfer, protocol disagreement and controlled OOD | `external_transfer`, `protocol_disagreement`, `matbench_ood`, `matbench_imprint`, `aflow_transfer`, `aflow_schema` |
| 4 | Grouped risk assessment and frozen OQMD/AFLOW evaluations | `risk_summary`, `within_domain`, `risk_coefficients`, `oqmd_frozen`, `aflow_frozen`, `aflow_frozen_summary` |
| 5 | Destination-label adaptation, local-only baselines and decision metrics | `model_averaged_episodes`, `policy_frontier`, `policy_summary`, `screening_raw`, `label_budget`, `aflow_learnability`, `local_stability`, `local_comparator_design`, `local_matched_summary` |

The workbooks retain their own field names and therefore remain the authoritative lookup for panels. CSV/Parquet and some compressed-pickle versions of the source tables are also distributed. Compressed pickle objects are provided for provenance but should only be loaded in a trusted Python environment.

`results/source_tables/` contains the source CSV tables from the uploaded submission archive: Table 1 and the S31, S52, S53, S59, S63, S63C, S64, S69B, S79, S80, S80B, S82, S87C and S88H analysis tables. Further QA tables mentioned by the *full-run* bundling script, such as S88F, S88G, S90 and S91, were not supplied as standalone CSVs. Where present, relevant summaries remain accessible as sheets in the Figure 5 source workbook. The exact complete original results tree is needed to rerun the gated presentation bundle.

Five main and eight SI figures are archived as PDF files. `scripts/plot_frozen_summaries.py` produces small, independently generated summaries from the CSV tables for quick inspection; it is not a pixel-exact figure reproduction tool.

The figures exactly as submitted with the article are redrawn from these workbooks and tables by the scripts in `publication_figures/`, which also holds the submitted PDFs.
