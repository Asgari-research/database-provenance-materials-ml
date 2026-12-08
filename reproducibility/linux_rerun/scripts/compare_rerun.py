#!/usr/bin/env python3
"""Compare a fresh database-provenance rerun with the frozen results in the repository.

For every frozen CSV table and source-data workbook sheet, the matching rerun
file is compared cell by cell: numbers within tolerance, text after removing
machine-specific folder prefixes. Also re-applies the repository's headline
checks (scripts/check_release.py) to the rerun, and renders the main figures
side by side. Writes REPRODUCIBILITY_REPORT.md, summary.csv and diffs/.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RTOL_IDENTICAL = 1e-9
RTOL_CLOSE = 1e-4
EXPECTED = {
    "oqmd_diagnostic_trace_v28": "Run-history log: one row per event, timestamps and cache reuse differ between runs by design.",
    "Table_S80B_AFLOW2_download_provenance": "Provenance text (local paths).",
    "Figure_S4_QMOF_scope_summary": "Made for the later SI Figure S4 refinement, not by the pipeline.",
}
MAIN_FIGS = {1: "Figure_1_database_imprint_framework", 2: "Figure_2_mof_failure_rescue_boundary",
             3: "Figure_3_external_and_ood_generalization", 4: "Figure_4_predeployment_failure_prediction",
             5: "Figure_5_decision_stability_atlas"}
PATHLIKE = re.compile(r"^[A-Za-z]:\\|^/|\\\\|/home/|/Users/")


def norm_text(v):
    if v is None or (isinstance(v, float) and np.isnan(v)) or v is pd.NA:
        return ""
    s = str(v).strip()
    if PATHLIKE.search(s):
        s = s.replace("\\", "/")
        if "data_raw/" in s:
            s = "<DATA>/" + s.split("data_raw/", 1)[1]
        elif "/" in s:
            s = "<PATH>/" + s.rstrip("/").rsplit("/", 1)[-1]
    return s


def frame_compare(a: pd.DataFrame, b: pd.DataFrame, ignore_cols=()):
    """Return (status, detail, diff_rows) for frozen frame a vs rerun frame b."""
    detail = []
    ca, cb = list(a.columns), list(b.columns)
    if ca != cb:
        miss, extra = [c for c in ca if c not in cb], [c for c in cb if c not in ca]
        if miss:
            detail.append(f"columns only in frozen: {miss[:8]}")
        if extra:
            detail.append(f"columns only in rerun: {extra[:8]}")
        common = [c for c in ca if c in cb]
    else:
        common = ca
    if len(a) != len(b):
        return "DIFFERENT", "; ".join(detail + [f"rows {len(a)} frozen vs {len(b)} rerun"]), []
    cols = [c for c in common if c not in ignore_cols]
    diffs, worst = [], 0.0
    n_cells_bad = 0
    for c in cols:
        x, y = a[c], b[c]
        is_bool = x.dtype == bool or y.dtype == bool
        xn = pd.to_numeric(x, errors="coerce").astype(float) if not is_bool else x
        yn = pd.to_numeric(y, errors="coerce").astype(float) if not is_bool else y
        numeric = (not is_bool) and x.notna().sum() > 0 and xn.notna().sum() >= max(1, int(0.9 * x.notna().sum()))
        if numeric:
            nan_mismatch = xn.isna() != yn.isna()
            both = xn.notna() & yn.notna()
            scale = np.maximum(np.abs(xn[both]), np.abs(yn[both])).clip(lower=1e-12)
            rel = (np.abs(xn[both] - yn[both]) / scale).fillna(0)
            worst = max(worst, float(rel.max()) if len(rel) else 0.0)
            bad_idx = list(nan_mismatch[nan_mismatch].index) + list(rel[rel > RTOL_IDENTICAL].index)
        else:
            xs, ys = x.map(norm_text), y.map(norm_text)
            bad_idx = list(xs[xs != ys].index)
        n_cells_bad += len(bad_idx)
        for i in bad_idx[:5]:
            diffs.append({"row": i, "column": c, "frozen": a.at[i, c], "rerun": b.at[i, c]})
    if n_cells_bad == 0 and not detail:
        return "IDENTICAL", "", []
    text_bad = any(not isinstance(d["frozen"], (int, float, np.number)) for d in diffs)
    if worst <= RTOL_CLOSE and not text_bad and not detail and n_cells_bad:
        return "CLOSE", f"max relative difference {worst:.2e} in {n_cells_bad} cells", diffs
    detail.append(f"{n_cells_bad} cells differ; max relative numeric difference {worst:.2e}")
    return "DIFFERENT", "; ".join(detail), diffs


def compare_with_sort(a, b, ignore_cols=()):
    st, det, diffs = frame_compare(a.reset_index(drop=True), b.reset_index(drop=True), ignore_cols)
    if st == "DIFFERENT" and len(a) == len(b) and list(a.columns) == list(b.columns):
        keys = list(a.columns)
        try:
            sa = a.astype(str).sort_values(keys).index
            sb = b.astype(str).sort_values(keys).index
            st2, det2, d2 = frame_compare(a.loc[sa].reset_index(drop=True), b.loc[sb].reset_index(drop=True), ignore_cols)
            if st2 in ("IDENTICAL", "CLOSE"):
                return st2, (det2 + "; " if det2 else "") + "same rows in a different order", d2
        except Exception:
            pass
    return st, det, diffs


def find_rerun(run: Path, frozen_rel: Path):
    name = frozen_rel.name
    if frozen_rel.parts[0] == "source_tables":
        for sub in ("tables_main", "tables_si"):
            p = run / sub / name
            if p.is_file():
                return p
    p = run / frozen_rel
    if p.is_file():
        return p
    hits = [h for h in run.rglob(name) if "presentation_freeze_backup" not in h.parts and "repro_compare" not in h.parts]
    return hits[0] if hits else None


def headline_checks(get):
    """The frozen-claim checks from scripts/check_release.py, applied to any result tree."""
    out = []

    def chk(name, fn):
        try:
            ok = bool(fn())
            out.append((name, "PASS" if ok else "FAIL", ""))
        except Exception as exc:
            out.append((name, "ERROR", str(exc)[:120]))
    cw = lambda: get("Table_S79_crosswalk_final_human_audit")
    chk("identity audit: 30 cases", lambda: len(cw()) == 30)
    chk("identity audit: 2 matched / 26 unmatched / 2 insufficient", lambda: tuple(
        cw().manual_match_status_normalized.value_counts().get(k, 0) for k in ("matched", "unmatched", "insufficient_evidence")) == (2, 26, 2))
    sc = lambda: get("Figure_2d_qmof_scope_final").query("target_canonical == 'bandgap'").groupby("ablation").spearman.mean()
    chk("QMOF full-feature rank > 0.999", lambda: sc()["full_features"] > 0.999)
    chk("QMOF filtered rank in (0.19, 0.23)", lambda: 0.19 < sc()["remove_same_functional_outputs"] < 0.23)
    chk("QMOF geometry-only rank in (0.09, 0.14)", lambda: 0.09 < sc()["geometry_only"] < 0.14)
    cp = lambda: get("Table_S59_Cp_harmonization_rescue_v26")
    chk("Cp: 18 rows, 6 strict pairs", lambda: len(cp()) == 18 and int(cp().transfer_mode.eq("strict_shared_geometry").sum()) == 6)
    chk("Cp transfer rescue 85-88 %", lambda: 85 < 100 * (1 - cp()[cp().transfer_mode.eq("expanded_geometry_harmonized")].transfer_penalty.mean()
                                                         / cp()[cp().transfer_mode.eq("strict_shared_geometry")].transfer_penalty.mean()) < 88)
    oq = lambda: get("Table_S64_OQMD_frozen_external_validation").iloc[0]
    af = lambda: get("Table_S82_AFLOW2_frozen_external_validation").iloc[0]
    chk("OQMD frozen: 4 episodes", lambda: int(oq().n_external_episodes) == 4)
    chk("AFLOW frozen: 4 episodes", lambda: int(af().n_external_episodes) == 4)
    chk("OQMD frozen Spearman = 0.4", lambda: abs(float(oq().spearman) - 0.4) < 1e-9)
    chk("AFLOW frozen Spearman = -0.8", lambda: abs(float(af().spearman) + 0.8) < 1e-9)
    chk("OQMD RMSE > null RMSE", lambda: float(oq().rmse) > float(oq().null_rmse))
    chk("AFLOW RMSE > null RMSE", lambda: float(af().rmse) > float(af().null_rmse))

    def rs():
        r = get("Table_S63_grouped_risk_validation_model_averaged_and_conditional")
        r = r[r.model.eq("full_imprint") & r.outcome_axis.eq("prediction_loss") & r.analysis_type.eq("database_imprint_model_averaged")]
        return r.groupby("validation_scheme").spearman.max()
    chk("task-held-out Spearman in (0.39, 0.40)", lambda: 0.39 < rs()["leave_one_task_family_out"] < 0.40)
    chk("pair-held-out Spearman in (-0.24, -0.20)", lambda: -0.24 < rs()["leave_one_database_pair_out"] < -0.20)
    chk("domain-held-out Spearman in (-0.24, -0.20)", lambda: -0.24 < rs()["leave_one_domain_family_out"] < -0.20)
    chk("adaptation budgets 0-1000 present", lambda: {0, 25, 50, 100, 250, 500, 1000} <= set(
        get("Table_S88H_destination_label_budget_ExtraTrees_matched_summary").budget.astype(int)))
    return out


def render_figures(frozen: Path, run: Path, out: Path):
    try:
        import pymupdf as fitz
    except ImportError:
        return ["pymupdf not installed; figures not rendered"]
    out.mkdir(parents=True, exist_ok=True)
    notes = []
    for i, stem in MAIN_FIGS.items():
        a = frozen / "figures" / "main" / f"Figure_{i}.pdf"
        b = run / "figures_main" / f"{stem}.pdf"
        imgs = []
        for p in (a, b):
            if p.is_file():
                with fitz.open(p) as d:
                    pix = d[0].get_pixmap(dpi=110)
                    imgs.append(pix)
        if len(imgs) == 2:
            for tag, pix in zip(("frozen", "rerun"), imgs):
                pix.save(str(out / f"Figure_{i}_{tag}.png"))
            notes.append(f"Figure {i}: rendered frozen and rerun")
        else:
            notes.append(f"Figure {i}: rerun PDF {'found' if b.is_file() else 'missing'} ({b.name})")
    return notes


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--run", required=True, help="rerun output root")
    ap.add_argument("--out", default="", help="report folder (default RUN/repro_compare)")
    a = ap.parse_args()
    repo, run = Path(a.repo).expanduser().resolve(), Path(a.run).expanduser().resolve()
    frozen = repo / "results"
    out = Path(a.out).expanduser().resolve() if a.out else run / "repro_compare"
    (out / "diffs").mkdir(parents=True, exist_ok=True)
    rows = []
    for f in sorted(list((frozen / "source_tables").glob("*.csv")) + list((frozen / "source_data" / "publication").glob("*.csv"))):
        rel = f.relative_to(frozen)
        r = find_rerun(run, rel)
        if r is None:
            rows.append({"item": str(rel), "status": "MISSING", "detail": "", "rerun_file": ""})
            continue
        a_df, b_df = pd.read_csv(f, low_memory=False), pd.read_csv(r, low_memory=False)
        ign = ("timestamp",) if f.stem == "oqmd_diagnostic_trace_v28" else ()
        st, det, diffs = compare_with_sort(a_df, b_df, ign)
        if diffs:
            pd.DataFrame(diffs).to_csv(out / "diffs" / f"{f.stem}.csv", index=False)
        rows.append({"item": str(rel), "status": st, "detail": det, "rerun_file": str(r.relative_to(run))})
    for wb in sorted((frozen / "source_data" / "publication").glob("Figure_*_SourceData.xlsx")):
        r = run / "source_data" / "publication" / wb.name
        xa = pd.ExcelFile(wb)
        xb = pd.ExcelFile(r) if r.is_file() else None
        for sh in xa.sheet_names:
            item = f"{wb.name} [{sh}]"
            if xb is None or sh not in xb.sheet_names:
                rows.append({"item": item, "status": "MISSING", "detail": "", "rerun_file": ""})
                continue
            st, det, diffs = compare_with_sort(pd.read_excel(wb, sheet_name=sh), pd.read_excel(r, sheet_name=sh))
            if diffs:
                pd.DataFrame(diffs).to_csv(out / "diffs" / f"{wb.stem}__{sh}.csv", index=False)
            rows.append({"item": item, "status": st, "detail": det, "rerun_file": str(r.relative_to(run))})
        if xb is not None:
            for sh in xb.sheet_names:
                if sh not in xa.sheet_names:
                    rows.append({"item": f"{wb.name} [{sh}]", "status": "EXTRA_IN_RERUN", "detail": "", "rerun_file": str(r.relative_to(run))})
    summ = pd.DataFrame(rows)
    summ["expected_difference"] = summ["item"].map(lambda s: next((v for k, v in EXPECTED.items() if k in s), ""))
    summ.to_csv(out / "summary.csv", index=False)

    def getter(base_is_run):
        def get(stem):
            if base_is_run:
                for sub in ("tables_main", "tables_si", "source_data/publication"):
                    p = run / sub / f"{stem}.csv"
                    if p.is_file():
                        return pd.read_csv(p, low_memory=False)
                raise FileNotFoundError(stem)
            for sub in ("source_tables", "source_data/publication"):
                p = frozen / sub / f"{stem}.csv"
                if p.is_file():
                    return pd.read_csv(p, low_memory=False)
            raise FileNotFoundError(stem)
        return get
    hf, hr = headline_checks(getter(False)), headline_checks(getter(True))
    fig_notes = render_figures(frozen, run, out / "figures")

    counts = summ["status"].value_counts().to_dict()
    md = ["# Database provenance: rerun vs frozen results", "",
          f"Rerun: `{run.name}`", "",
          "Status counts: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())), "",
          f"IDENTICAL: every cell equal (numbers within relative {RTOL_IDENTICAL:g}; folder prefixes ignored). "
          f"CLOSE: numbers within relative {RTOL_CLOSE:g}. DIFFERENT: anything else; first differing cells are in `diffs/`.", "",
          "## Headline checks (scripts/check_release.py)", "", "| Check | Frozen | Rerun |", "|---|---|---|"]
    for (n, s1, e1), (_, s2, e2) in zip(hf, hr):
        md.append(f"| {n} | {s1} | {s2}{(' ' + e2) if e2 else ''} |")
    md += ["", "## Tables and source data", "", "| Item | Status | Detail | Expected difference |", "|---|---|---|---|"]
    order = {"DIFFERENT": 0, "MISSING": 1, "CLOSE": 2, "EXTRA_IN_RERUN": 3, "IDENTICAL": 4}
    for _, r in summ.sort_values("status", key=lambda s: s.map(order)).iterrows():
        md.append(f"| `{r['item']}` | {r['status']} | {r['detail']} | {r['expected_difference']} |")
    md += ["", "## Main figures", ""] + [f"- {n}" for n in fig_notes]
    md += ["", "Side-by-side PNGs are in `figures/` (frozen = repository PDF after the v30.6 presentation pass)."]
    (out / "REPRODUCIBILITY_REPORT.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:8]))
    print(f"\nHeadline checks on the rerun: {sum(s == 'PASS' for _, s, _ in hr)} of {len(hr)} PASS")
    print(f"Report: {out / 'REPRODUCIBILITY_REPORT.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
