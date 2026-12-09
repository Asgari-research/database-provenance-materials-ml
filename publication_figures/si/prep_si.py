"""Assemble the plotted values for Supplementary Figures S1-S8 into one CSV per panel (si_source/).
Every value comes from a frozen v30.6 table; the two exceptions (S1, S2) are noted in their files.
Usage: python3 prep_si.py <package_root> <v30_6_bundle_root> <out_dir>"""
import sys
from pathlib import Path
import pandas as pd

pkg, bundle, out = map(Path, sys.argv[1:4])
out.mkdir(parents=True, exist_ok=True)
st, pub, met = pkg / "source_tables", pkg / "source_data" / "publication", bundle / "metrics" / "publication"
NOTE_PDF = ("read back from the vector graphics of the frozen v30.6 Figure S{n} (the per-file "
            "profile / pairwise table behind it is not part of the frozen package)")

# S1: profiled files and median sampled missingness (%) per operational source label
s1 = pd.DataFrame({
    "source_label": ["core_mof_2024", "mofsimplify", "arc_mof", "mosaec_db", "qmof", "unknown",
                     "csd_mof_collection", "core_mof_2025", "csd_modified"],
    "profiled_files": [395, 49, 27, 21, 7, 6, 4, 2, 2],
    "median_sampled_missingness_pct": [0, 0, 0, 0, 0, 0, 0, 0.01262, 0.00477],
})
s1["provenance"] = NOTE_PDF.format(n=1)
s1.to_csv(out / "S1_provenance_coverage.csv", index=False)

# S2: the 10 pairwise MOF source comparisons (AUROC, mean |SMD|)
s2 = pd.DataFrame({
    "source_separability_auc": [0.5646, 0.7408, 0.7587, 0.7770, 0.8043, 0.8194, 0.9796, 0.9825, 0.9992, 0.9994],
    "mean_abs_smd": [0.1329, 0.3075, 0.7873, 0.9139, 0.9114, 1.4303, 1.1936, 1.1948, 1.4478, 1.3874],
})
s2["provenance"] = NOTE_PDF.format(n=2)
s2.to_csv(out / "S2_mof_pairwise_shift.csv", index=False)

# S3: Cp transfer penalty (Table S59)
cp = pd.read_csv(st / "Table_S59_Cp_harmonization_rescue_v26.csv")
cp.groupby(["target_canonical", "transfer_mode"]).transfer_penalty.mean().reset_index() \
  .to_csv(out / "S3a_cp_penalty_by_temperature.csv", index=False)
g = cp.groupby("transfer_mode").transfer_penalty
pd.DataFrame({"mean": g.mean(), "sd": g.std(), "n": g.size()}).reset_index() \
  .to_csv(out / "S3b_cp_penalty_by_representation.csv", index=False)

# S4: QMOF feature-scope audit
pd.read_csv(pub / "Figure_S4_QMOF_scope_summary.csv").to_csv(out / "S4_qmof_scope.csv", index=False)

# S5: external directional transfer (Figure 3 source data, sheet external_transfer)
ext = pd.read_excel(pub / "Figure_3_SourceData.xlsx", sheet_name="external_transfer")
ext.groupby(["source_database", "target_database", "property", "model"]).transfer_penalty_spearman.mean() \
   .reset_index().to_csv(out / "S5_external_penalty_by_direction_model.csv", index=False)

ext.groupby("model").transfer_penalty_spearman.agg(mean_penalty="mean", n_runs="size").reset_index() \
   .to_csv(out / "S5_external_runs_by_model.csv", index=False)

# S6: Matbench controlled OOD by representation (Table S53)
mb = pd.read_csv(st / "Table_S53_matbench_representation_robustness.csv")
mb.groupby(["task", "representation", "split"])[["spearman", "selection_regret_norm"]].mean().reset_index() \
  .to_csv(out / "S6_matbench_representation.csv", index=False)

# S7: grouped risk validation (Table S63) and task-held-out calibration (risk_calibration_v27)
s63 = pd.read_csv(st / "Table_S63_grouped_risk_validation_model_averaged_and_conditional.csv")
s63[(s63.analysis_type == "database_imprint_model_averaged") & (s63.model == "full_imprint") & s63.spearman.notna()] \
  [["outcome_axis", "validation_scheme", "n_episodes", "n_groups", "spearman", "spearman_ci95_low", "spearman_ci95_high"]] \
  .to_csv(out / "S7a_grouped_validation.csv", index=False)
pd.read_csv(met / "risk_calibration_v27.csv").to_csv(out / "S7b_calibration.csv", index=False)

# S8: common-candidate threshold sensitivity (all_deployment_rows_v27, non-MOF rows, as in the
# original figure code) and the validation-cost frontier (policy_audit_v27)
raw = pd.read_csv(met / "all_deployment_rows_v27.csv", low_memory=False)
raw = raw[~raw.domain_family.astype(str).eq("mof_cross_database")]
rows = []
for k, pct in [("01pct", 1), ("02pct", 2), ("05pct", 5), ("10pct", 10), ("20pct", 20)]:
    r = pd.to_numeric(raw[f"topk_recall_true_{k}"], errors="coerce")
    q = pd.to_numeric(raw[f"selection_regret_norm_{k}"], errors="coerce")
    rows.append({"screening_fraction_pct": pct, "mean_topk_recall": r.mean(), "n_recall": int(r.notna().sum()),
                 "mean_selection_regret_norm": q.mean(), "n_regret": int(q.notna().sum())})
pd.DataFrame(rows).to_csv(out / "S8a_threshold_sensitivity.csv", index=False)
pd.read_csv(met / "policy_audit_v27.csv").to_csv(out / "S8b_validation_cost_frontier.csv", index=False)
print("wrote", len(list(out.glob("*.csv"))), "files to", out)
