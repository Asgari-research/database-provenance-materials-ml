# Database provenance: rerun vs frozen results

Rerun: `rerun_v30_5`

Status counts: CLOSE 2, DIFFERENT 34, IDENTICAL 22, MISSING 1

IDENTICAL: every cell equal (numbers within relative 1e-09; folder prefixes ignored). CLOSE: numbers within relative 0.0001. DIFFERENT: anything else; first differing cells are in `diffs/`.

## Headline checks (scripts/check_release.py)

| Check | Frozen | Rerun |
|---|---|---|
| identity audit: 30 cases | PASS | PASS |
| identity audit: 2 matched / 26 unmatched / 2 insufficient | PASS | PASS |
| QMOF full-feature rank > 0.999 | PASS | PASS |
| QMOF filtered rank in (0.19, 0.23) | PASS | PASS |
| QMOF geometry-only rank in (0.09, 0.14) | PASS | PASS |
| Cp: 18 rows, 6 strict pairs | PASS | PASS |
| Cp transfer rescue 85-88 % | PASS | PASS |
| OQMD frozen: 4 episodes | PASS | PASS |
| AFLOW frozen: 4 episodes | PASS | PASS |
| OQMD frozen Spearman = 0.4 | PASS | PASS |
| AFLOW frozen Spearman = -0.8 | PASS | PASS |
| OQMD RMSE > null RMSE | PASS | PASS |
| AFLOW RMSE > null RMSE | PASS | PASS |
| task-held-out Spearman in (0.39, 0.40) | PASS | PASS |
| pair-held-out Spearman in (-0.24, -0.20) | PASS | PASS |
| domain-held-out Spearman in (-0.24, -0.20) | PASS | PASS |
| adaptation budgets 0-1000 present | PASS | PASS |

## Tables and source data

| Item | Status | Detail | Expected difference |
|---|---|---|---|
| `source_data/publication/Figure_2a_mof_pca_final.csv` | DIFFERENT | 20000 cells differ; max relative numeric difference 2.00e+00 |  |
| `source_data/publication/Figure_2d_qmof_scope_final.csv` | DIFFERENT | 40 cells differ; max relative numeric difference 4.26e-12 |  |
| `source_data/publication/Figure_5_label_budget_summary_extra_trees_matched_final.csv` | DIFFERENT | 1103 cells differ; max relative numeric difference 2.00e+00 |  |
| `source_data/publication/oqmd_diagnostic_trace_v28.csv` | DIFFERENT | columns only in frozen: ['transfer_rows', 'contains_oqmd']; rows 12 frozen vs 6 rerun | Run-history log: one row per event, timestamps and cache reuse differ between runs by design. |
| `source_tables/Table_1_study_architecture_and_headline_results.csv` | DIFFERENT | 7 cells differ; max relative numeric difference 1.11e-01 |  |
| `source_data/publication/mof_representation_specific_imprints_v27.csv` | DIFFERENT | 18 cells differ; max relative numeric difference 5.42e-04 |  |
| `source_tables/Table_S87C_AFLOW2_local_learnability_sensitivity_summary.csv` | DIFFERENT | 24 cells differ; max relative numeric difference 4.83e-02 |  |
| `Figure_1_SourceData.xlsx [architecture]` | DIFFERENT | 5 cells differ; max relative numeric difference 1.11e-01 |  |
| `source_tables/Table_S80B_AFLOW2_download_provenance.csv` | DIFFERENT | 1 cells differ; max relative numeric difference 0.00e+00 | Provenance text (local paths). |
| `source_tables/Table_S82_AFLOW2_frozen_external_validation.csv` | DIFFERENT | 6 cells differ; max relative numeric difference 6.57e-04 |  |
| `source_tables/Table_S88H_destination_label_budget_ExtraTrees_matched_summary.csv` | DIFFERENT | 1103 cells differ; max relative numeric difference 2.00e+00 |  |
| `source_tables/Table_S69B_model_averaged_deployment_episode_atlas.csv` | DIFFERENT | 129 cells differ; max relative numeric difference 6.22e-01 |  |
| `source_tables/Table_S63_grouped_risk_validation_model_averaged_and_conditional.csv` | DIFFERENT | 82 cells differ; max relative numeric difference 9.76e-02 |  |
| `source_tables/Table_S64_OQMD_frozen_external_validation.csv` | DIFFERENT | 6 cells differ; max relative numeric difference 1.31e-04 |  |
| `source_tables/Table_S53_matbench_representation_robustness.csv` | DIFFERENT | 295 cells differ; max relative numeric difference 2.86e-01 |  |
| `source_tables/Table_S31_QMOF_leakage_audit.csv` | DIFFERENT | 62 cells differ; max relative numeric difference 4.26e-12 |  |
| `Figure_4_SourceData.xlsx [aflow_frozen]` | DIFFERENT | 30 cells differ; max relative numeric difference 6.22e-01 |  |
| `Figure_4_SourceData.xlsx [aflow_frozen_summary]` | DIFFERENT | 6 cells differ; max relative numeric difference 6.57e-04 |  |
| `Figure_5_SourceData.xlsx [model_averaged_episodes]` | DIFFERENT | 129 cells differ; max relative numeric difference 6.22e-01 |  |
| `Figure_5_SourceData.xlsx [policy_frontier]` | DIFFERENT | 73 cells differ; max relative numeric difference 1.28e-03 |  |
| `Figure_5_SourceData.xlsx [policy_summary]` | DIFFERENT | 1 cells differ; max relative numeric difference 6.76e-04 |  |
| `Figure_5_SourceData.xlsx [screening_raw]` | DIFFERENT | 518 cells differ; max relative numeric difference 5.00e-01 |  |
| `Figure_5_SourceData.xlsx [label_budget]` | DIFFERENT | 5542 cells differ; max relative numeric difference 1.97e+00 |  |
| `Figure_4_SourceData.xlsx [oqmd_frozen]` | DIFFERENT | 36 cells differ; max relative numeric difference 9.95e-03 |  |
| `Figure_3_SourceData.xlsx [matbench_ood]` | DIFFERENT | 120 cells differ; max relative numeric difference 2.50e-01 |  |
| `Figure_3_SourceData.xlsx [aflow_transfer]` | DIFFERENT | 210 cells differ; max relative numeric difference 5.00e-01 |  |
| `Figure_4_SourceData.xlsx [risk_coefficients]` | DIFFERENT | 1229 cells differ; max relative numeric difference 6.64e-01 |  |
| `Figure_4_SourceData.xlsx [risk_summary]` | DIFFERENT | 82 cells differ; max relative numeric difference 9.76e-02 |  |
| `Figure_3_SourceData.xlsx [external_transfer]` | DIFFERENT | 568 cells differ; max relative numeric difference 5.00e-01 |  |
| `Figure_2_SourceData.xlsx [qmof_scope]` | DIFFERENT | 65 cells differ; max relative numeric difference 4.26e-12 |  |
| `Figure_2_SourceData.xlsx [representation_imprint]` | DIFFERENT | 18 cells differ; max relative numeric difference 5.42e-04 |  |
| `Figure_1_SourceData.xlsx [episodes]` | DIFFERENT | 129 cells differ; max relative numeric difference 6.22e-01 |  |
| `Figure_5_SourceData.xlsx [local_matched_summary]` | DIFFERENT | 1103 cells differ; max relative numeric difference 2.00e+00 |  |
| `Figure_5_SourceData.xlsx [aflow_learnability]` | DIFFERENT | 24 cells differ; max relative numeric difference 4.83e-02 |  |
| `source_data/publication/Figure_S4_QMOF_scope_summary.csv` | MISSING |  | Made for the later SI Figure S4 refinement, not by the pipeline. |
| `source_tables/Table_S63C_claim_strength_gate.csv` | CLOSE | max relative difference 3.17e-05 in 1 cells |  |
| `Figure_1_SourceData.xlsx [claim_gate]` | CLOSE | max relative difference 3.17e-05 in 1 cells |  |
| `source_data/publication/matbench_mp_gap_local_loader_audit.csv` | IDENTICAL |  |  |
| `source_tables/Table_S59_Cp_harmonization_rescue_v26.csv` | IDENTICAL |  |  |
| `source_tables/Table_S52_matbench_complete_imprint_diagnostics.csv` | IDENTICAL |  |  |
| `source_data/publication/external_schema_audit.csv` | IDENTICAL |  |  |
| `source_data/publication/external_cfid_feature_indices.csv` | IDENTICAL |  |  |
| `source_data/publication/Figure_2b_mof_transfer_rescue_final.csv` | IDENTICAL |  |  |
| `source_data/publication/jarvis_mp_composition_matched_label_disagreement.csv` | IDENTICAL |  |  |
| `source_data/publication/matbench_split_registry.csv` | IDENTICAL |  |  |
| `source_data/publication/matbench_mp_e_form_local_loader_audit.csv` | IDENTICAL |  |  |
| `source_data/publication/matbench_imprint_diagnostics_v26.csv` | IDENTICAL |  |  |
| `source_data/publication/Figure_2c_shift_vs_transfer_final.csv` | IDENTICAL |  |  |
| `source_tables/Table_S79_crosswalk_final_human_audit.csv` | IDENTICAL |  |  |
| `source_tables/Table_S80_AFLOW2_schema_and_harmonization_status.csv` | IDENTICAL |  |  |
| `Figure_3_SourceData.xlsx [matbench_imprint]` | IDENTICAL |  |  |
| `Figure_3_SourceData.xlsx [aflow_schema]` | IDENTICAL |  |  |
| `Figure_2_SourceData.xlsx [cp_rescue]` | IDENTICAL |  |  |
| `Figure_2_SourceData.xlsx [crosswalk_summary]` | IDENTICAL |  |  |
| `Figure_2_SourceData.xlsx [shift_vs_transfer]` | IDENTICAL |  |  |
| `Figure_3_SourceData.xlsx [protocol_disagreement]` | IDENTICAL |  |  |
| `Figure_4_SourceData.xlsx [within_domain]` | IDENTICAL |  |  |
| `Figure_5_SourceData.xlsx [local_stability]` | IDENTICAL |  |  |
| `Figure_5_SourceData.xlsx [local_comparator_design]` | IDENTICAL |  |  |

## Main figures

- Figure 1: rendered frozen and rerun
- Figure 2: rendered frozen and rerun
- Figure 3: rendered frozen and rerun
- Figure 4: rendered frozen and rerun
- Figure 5: rendered frozen and rerun

Side-by-side PNGs are in `figures/` (frozen = repository PDF after the v30.6 presentation pass).
