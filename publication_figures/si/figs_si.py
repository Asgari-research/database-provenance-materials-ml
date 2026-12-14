"""Supplementary Figures S1-S8, drawn to the same specification as the main figures
(Helvetica 5-7 pt, ink text, semantic palette, 183 mm canvas) from the per-panel CSV files
written by prep_si.py. No values are recomputed beyond grouping and averaging.
Usage: python3 figs_si.py <si_source_dir> <out_dir> <package_root> [1..8]"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import figstyle
from figstyle import P, WIDTH_MM, DB_LABEL, tx, it, title, grid, zero, save
from figs2_5 import fig_mm, distribute, label_panels, swatch_label

SRC_LABEL = DB_LABEL | {"core_mof_2025": "CoRE MOF 2025", "csd_mof_collection": "CSD MOF collection",
                        "unknown": "unassigned"}
REP = {  # Cp representations: colour = meaning (amber failure, teal harmonized rescue, magenta scope)
    "strict_shared_geometry": ("strict shared geometry", P["amber"]),
    "expanded_geometry_harmonized": ("expanded geometry, harmonised", P["teal"]),
    "expanded_property_aware": ("expanded property-aware (upper bound)", P["magenta"]),
}
SPLITS = [("random", "random"), ("structure_cluster_holdout", "structure\ncluster"),
          ("composition_cluster_holdout", "composition\ncluster"), ("element_holdout", "element"),
          ("property_tail_holdout", "property\ntail")]
TASK = {"matbench_mp_e_form": ("formation energy", P["blue"]), "matbench_mp_gap": ("band gap", P["amber"])}
REPR_LS = {"composition_only": ("composition only", "-", "o"),
           "composition_plus_structure": ("composition + structure", (0, (3.0, 1.4)), "s")}
POLICY = {"always_transfer": ("always transfer", P["amber"], "-", None),
          "always_validate": ("always validate", P["grey"], "-", None),
          "oracle": ("oracle", P["ink"], (0, (1.2, 1.2)), None),
          "risk_guided": ("risk guided", P["blue"], "-", "o")}

TICK = 5.6
AX_H = 36  # plot height (mm) shared by the two-panel figures


def two_panel(h_mm=53, ratios=(1, 1), wspace=0.55, left=0.12, right=0.98, top_mm=10, bottom_mm=13):
    fig = fig_mm(WIDTH_MM, h_mm)
    gs = fig.add_gridspec(1, len(ratios), width_ratios=ratios, left=left, right=right,
                          top=1 - top_mm / h_mm, bottom=bottom_mm / h_mm, wspace=wspace)
    return fig, [fig.add_subplot(gs[0, i]) for i in range(len(ratios))]


def finish(fig, axes, out, **kw):
    distribute(fig, axes, **kw)
    label_panels(fig, [(a, l) for a, l in zip(axes, "abcdef")])
    save(fig, out)


def pct_fmt(v, _):
    return tx(f"{v:g}")


# ---------------------------------------------------------------------------------------- S1
def s1(src: Path, out: Path):
    d = pd.read_csv(src / "S1_provenance_coverage.csv")
    fig, (a, b) = two_panel(ratios=(1, 1), wspace=0.75, left=0.17)
    o = d.sort_values("profiled_files").reset_index(drop=True)
    y = np.arange(len(o))
    a.barh(y, o.profiled_files, 0.68, color=P["blue"], zorder=2)
    for yi, v in zip(y, o.profiled_files):
        a.text(v + 6, yi, tx(f"{v}"), va="center", ha="left", fontsize=5.4, color=P["ink"])
    a.set_yticks(y); a.set_yticklabels([tx(SRC_LABEL[s]) for s in o.source_label], fontsize=TICK)
    a.set_xlim(0, 450); a.set_xlabel(tx("profiled files"))
    a.set_ylim(-0.6, len(o) - 0.4)
    title(a, "Files per operational source label"); grid(a, "x")

    o = d.sort_values(["median_sampled_missingness_pct", "profiled_files"]).reset_index(drop=True)
    b.barh(y, o.median_sampled_missingness_pct, 0.68, color=P["amber"], zorder=2)
    for yi, v in zip(y, o.median_sampled_missingness_pct):
        b.text(v + 0.0003, yi, tx("0" if v == 0 else f"{v:.4f}"), va="center", ha="left", fontsize=5.4, color=P["ink"])
    b.set_yticks(y); b.set_yticklabels([tx(SRC_LABEL[s]) for s in o.source_label], fontsize=TICK)
    b.set_xlim(0, 0.016); b.set_xticks([0, 0.005, 0.010, 0.015])
    b.xaxis.set_major_formatter(FuncFormatter(lambda v, _: tx(f"{v:.3f}")))
    b.set_xlabel(tx("median sampled missingness (%)"))
    b.set_ylim(-0.6, len(o) - 0.4)
    title(b, "Sampled missingness"); grid(b, "x")
    finish(fig, [a, b], out)


# ---------------------------------------------------------------------------------------- S2
def s2(src: Path, out: Path):
    d = pd.read_csv(src / "S2_mof_pairwise_shift.csv")
    fig, (a, b) = two_panel(wspace=0.5, left=0.09)
    auc = d.source_separability_auc.to_numpy()
    cnt, edges = np.histogram(auc, bins=15)          # same binning as the frozen figure
    a.bar(edges[:-1], cnt, width=np.diff(edges), align="edge", color=P["blue"], edgecolor="white", lw=0.4, zorder=2)
    a.axvline(0.5, color=P["muted"], lw=0.5, ls=(0, (2, 1.5)), zorder=1)
    a.text(0.505, 4.25, tx("chance"), fontsize=5.4, color=P["muted"], ha="left", va="center")
    a.set_xlim(0.45, 1.02); a.set_ylim(0, 4.6); a.set_yticks(range(5))
    a.set_xlabel(tx("source-separability AUROC")); a.set_ylabel(tx("pairwise comparisons"))
    title(a, "Separability of the 10 MOF source pairs"); grid(a, "y")

    b.scatter(d.source_separability_auc, d.mean_abs_smd, s=16, color=P["blue"], edgecolor="white", lw=0.4, zorder=3)
    b.set_xlim(0.45, 1.02); b.set_ylim(0, 1.6)
    b.set_xlabel(tx("source-separability AUROC")); b.set_ylabel(tx("mean |SMD|"))
    title(b, "Complementary shift measures"); grid(b, "both")
    finish(fig, [a, b], out)


# ---------------------------------------------------------------------------------------- S3
def s3(src: Path, out: Path, pkg: Path):
    t = pd.read_csv(src / "S3a_cp_penalty_by_temperature.csv")
    s = pd.read_csv(src / "S3b_cp_penalty_by_representation.csv").set_index("transfer_mode")
    raw = pd.read_csv(pkg / "source_tables" / "Table_S59_Cp_harmonization_rescue_v26.csv")
    fig, (a, b) = two_panel(ratios=(1, 1.05), wspace=0.6, left=0.09)
    temps = ["heat_capacity_300k", "heat_capacity_350k", "heat_capacity_400k"]
    x = np.arange(3); w = 0.26
    for k, m in enumerate(REP):
        v = [float(t[(t.target_canonical == tt) & (t.transfer_mode == m)].transfer_penalty.iloc[0]) for tt in temps]
        a.bar(x + (k - 1) * w, v, w * 0.92, color=REP[m][1], zorder=2)
    a.set_xticks(x); a.set_xticklabels([tx(f"{tt[-4:-1]} K") for tt in temps])
    a.set_ylim(0, 0.265); a.set_yticks([0, 0.05, 0.10, 0.15, 0.20, 0.25])
    a.set_ylabel(tx("transfer penalty")); a.set_xlabel(tx(r"heat-capacity target"))
    for i, m in enumerate(REP):
        swatch_label(a, 0.03, 0.955 - i * 0.075, REP[m][1], tx(REP[m][0]))
    title(a, "Cp transfer penalty by temperature"); grid(a, "y")

    order = list(REP)[::-1]
    y = np.arange(len(order))
    for yi, m in zip(y, order):
        b.barh(yi, s.loc[m, "mean"], 0.58, color=REP[m][1], zorder=2)
        b.errorbar(s.loc[m, "mean"], yi, xerr=s.loc[m, "sd"], fmt="none", ecolor=P["ink"], elinewidth=0.6,
                   capsize=1.6, capthick=0.6, zorder=3)
        pts = raw[raw.transfer_mode == m].transfer_penalty.to_numpy()
        jit = np.linspace(-0.16, 0.16, len(pts))
        b.scatter(pts, yi + jit, s=5, color="white", edgecolor=P["ink"], lw=0.4, zorder=4)
    b.set_yticks(y); b.set_yticklabels([tx(REP[m][0].replace(" (upper bound)", "\n(upper bound)").replace(", ", ",\n")) for m in order], fontsize=TICK)
    b.set_xlim(0, 0.24); b.set_xticks([0, 0.05, 0.10, 0.15, 0.20])
    b.set_xlabel(tx("Spearman transfer penalty (mean ± s.d., n = 6)"))
    title(b, "Representation-level summary"); grid(b, "x")
    finish(fig, [a, b], out)


# ---------------------------------------------------------------------------------------- S4
def s4(src: Path, out: Path):
    d = pd.read_csv(src / "S4_qmof_scope.csv").iloc[::-1].reset_index(drop=True)
    fig = fig_mm(WIDTH_MM, 44)
    ax = fig.add_axes([0.45, 13 / 44, 0.44, 1 - 23 / 44])
    col = [P["teal"] if s.startswith("geometry") else (P["magenta"] if s.startswith("remove") else P["blue"]) for s in d.scope]
    y = np.arange(len(d))
    ax.barh(y, d.mean_spearman, 0.62, color=col, zorder=2)
    for yi, v in zip(y, d.mean_spearman):
        ax.text(v + 0.015, yi, tx(f"{v:.3f}" if v < 0.99 else "1.000"), va="center", ha="left", fontsize=5.4, color=P["ink"])
    ax.set_yticks(y)
    ax.set_yticklabels([tx(l.replace("Without band-gap / energy / HOMO-LUMO-like outputs",
                                     "Without band-gap/energy/HOMO–LUMO-like outputs")) for l in d.display_label], fontsize=TICK)
    ax.set_xlim(0, 1.12); ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_xlabel(tx("mean Spearman rank correlation"))
    title(ax, "QMOF feature-scope audit"); grid(ax, "x")
    save(fig, out)


# ---------------------------------------------------------------------------------------- S5
def s5(src: Path, out: Path):
    d = pd.read_csv(src / "S5_external_penalty_by_direction_model.csv")
    short = figstyle.EXT_SHORT
    prop = {"formation_energy": "formation energy", "band_gap": "band gap"}
    dirs = d.groupby(["source_database", "target_database", "property"]).transfer_penalty_spearman.mean().reset_index()
    dirs = dirs.sort_values(["property", "transfer_penalty_spearman"], ascending=[False, True]).reset_index(drop=True)
    fig, (a, b) = two_panel(h_mm=66, ratios=(1.45, 1), wspace=0.55, left=0.2, top_mm=10, bottom_mm=12)
    y = np.arange(len(dirs))
    mcol = {"ridge": P["grey"], "extra_trees": P["teal"], "hist_gradient_boosting": P["magenta"]}
    mmk = {"ridge": "o", "extra_trees": "s", "hist_gradient_boosting": "^"}
    mlab = {"ridge": "Ridge", "extra_trees": "ExtraTrees", "hist_gradient_boosting": "hist. gradient boosting"}
    pcol = {"formation_energy": P["blue"], "band_gap": P["amber"]}
    for yi, (_, r) in zip(y, dirs.iterrows()):
        a.barh(yi, r.transfer_penalty_spearman, 0.62, color=pcol[r.property], alpha=0.35, zorder=2, lw=0)
        sub = d[(d.source_database == r.source_database) & (d.target_database == r.target_database) & (d.property == r.property)]
        for _, m in sub.iterrows():
            a.scatter(m.transfer_penalty_spearman, yi, s=9, marker=mmk[m.model], color=mcol[m.model],
                      edgecolor=P["ink"], lw=0.3, zorder=4)
    zero(a, "x")
    a.set_yticks(y)
    a.set_yticklabels([tx(f"{short[r.source_database]} → {short[r.target_database]}") + "  " + it(prop[r.property]) for _, r in dirs.iterrows()], fontsize=TICK)
    a.set_ylim(-0.6, len(dirs) - 0.4)
    a.set_xlim(-0.12, 0.6); a.set_xlabel(tx("Spearman transfer penalty"))
    h = [Line2D([], [], ls="none", marker=mmk[m], color=mcol[m], mec=P["ink"], mew=0.3, ms=3.2, label=tx(mlab[m])) for m in mcol]
    h += [plt.Rectangle((0, 0), 1, 1, color=pcol[p], alpha=0.35, lw=0, label=tx(f"{prop[p]} (mean)")) for p in pcol]
    a.legend(handles=h, loc="lower right", fontsize=5.3, handlelength=1.0, borderaxespad=0.3)
    title(a, "Directional penalties by model family"); grid(a, "x")

    models = ["ridge", "extra_trees", "hist_gradient_boosting"]
    x = np.arange(3)
    per = d.groupby(["model", "source_database", "target_database", "property"]).transfer_penalty_spearman.mean().reset_index()
    runs = pd.read_csv(src / "S5_external_runs_by_model.csv").set_index("model")   # row-weighted, as in the frozen figure
    for xi, m in zip(x, models):
        v = per[per.model == m].transfer_penalty_spearman.to_numpy()
        mu = float(runs.loc[m, "mean_penalty"])
        b.bar(xi, mu, 0.6, color=mcol[m], zorder=2)
        b.scatter(xi + np.linspace(-0.18, 0.18, len(v)), v, s=5, color="white", edgecolor=P["ink"], lw=0.4, zorder=4)
        b.text(xi, 0.53, tx(f"{mu:.3f}"), ha="center", va="bottom", fontsize=5.4, color=P["ink"])
    zero(b, "y")
    b.set_xticks(x); b.set_xticklabels([tx(mlab[m]).replace("hist. gradient boosting", "hist. gradient\nboosting") if not figstyle.USETEX else figstyle.stack(mlab[m].replace("hist. gradient boosting", "hist. gradient\nboosting"), "c") for m in models])
    b.set_ylim(-0.05, 0.58); b.set_ylabel(tx("Spearman transfer penalty"))
    title(b, "Mean over all transfer runs"); grid(b, "y")
    finish(fig, [a, b], out)


# ---------------------------------------------------------------------------------------- S6
def s6(src: Path, out: Path):
    d = pd.read_csv(src / "S6_matbench_representation.csv")
    fig, (a, b) = two_panel(h_mm=51, wspace=0.42, left=0.08, bottom_mm=13)
    x = np.arange(len(SPLITS))
    for ax, col in [(a, "spearman"), (b, "selection_regret_norm")]:
        for t, (tl, tc) in TASK.items():
            for r, (rl, ls, mk) in REPR_LS.items():
                s = d[(d.task == t) & (d.representation == r)].set_index("split")
                v = [s.loc[k, col] for k, _ in SPLITS]
                ax.plot(x, v, ls=ls, marker=mk, color=tc, lw=0.9, ms=3.0, mec="white", mew=0.4, zorder=3)
        ax.set_xticks(x)
        ax.set_xticklabels([figstyle.stack(l, "c") for _, l in SPLITS], fontsize=TICK)
        ax.set_xlim(-0.35, len(SPLITS) - 0.65)
    zero(a, "y")
    a.set_ylim(-0.3, 1.0); a.set_ylabel(tx("Spearman (test split)"))
    title(a, "OOD hierarchy survives representation changes"); grid(a, "y")
    b.set_yscale("log"); b.set_ylim(0.2, 150)
    b.yaxis.set_major_locator(FixedLocator([0.3, 1, 3, 10, 30, 100])); b.yaxis.set_minor_locator(NullLocator())
    b.yaxis.set_major_formatter(FuncFormatter(lambda v, _: tx(f"{v:g}")))
    b.set_ylabel(tx("selection regret (log)"))
    title(b, "Decision loss across representations"); grid(b, "y")
    h = [Line2D([], [], color=tc, lw=0.9, label=tx(tl)) for tl, tc in TASK.values()]
    h += [Line2D([], [], color=P["ink"], ls=ls, marker=mk, lw=0.9, ms=3.0, label=tx(rl)) for rl, ls, mk in REPR_LS.values()]
    b.legend(handles=h, loc="upper left", fontsize=5.3, handlelength=2.0, ncol=2, columnspacing=1.0, borderaxespad=0.3)
    finish(fig, [a, b], out)


# ---------------------------------------------------------------------------------------- S7
def s7(src: Path, out: Path):
    g = pd.read_csv(src / "S7a_grouped_validation.csv")
    c = pd.read_csv(src / "S7b_calibration.csv")
    fig, (a, b) = two_panel(h_mm=55, ratios=(1.25, 1), wspace=0.45, left=0.2)
    name = {"leave_one_task_family_out": "task family", "leave_one_database_pair_out": "database pair",
            "leave_one_domain_family_out": "domain family",
            "leave_one_task_family_out_excluding_target_tail": "task family, excl. target tail"}
    out_col = {"prediction_loss": P["blue"], "screening_loss": P["amber"]}
    g = g.sort_values("spearman").reset_index(drop=True)
    y = np.arange(len(g))
    for yi, (_, r) in zip(y, g.iterrows()):
        col = out_col[r.outcome_axis]
        if pd.notna(r.spearman_ci95_low):
            a.hlines(yi, r.spearman_ci95_low, r.spearman_ci95_high, color=col, lw=0.9, alpha=0.55)
        a.scatter(r.spearman, yi, s=16, color=col, zorder=3, lw=0)
    zero(a, "x")
    a.set_yticks(y)
    a.set_yticklabels([tx(r.outcome_axis.replace("_loss", "")) + " | " + it(name[r.validation_scheme] + " held out") for _, r in g.iterrows()], fontsize=TICK)
    a.set_xlim(-1, 1); a.set_ylim(-0.6, len(g) - 0.4)
    a.set_xlabel(tx("out-of-fold Spearman (95% CI)"))
    title(a, "Grouped-validation sensitivity"); grid(a, "x")

    b.plot([0, 1], [0, 1], color=P["muted"], lw=0.5, ls=(0, (2, 1.5)), zorder=1)
    b.plot(c.mean_predicted_probability, c.observed_failure_fraction, "-o", color=P["blue"], lw=0.9, ms=3.2,
           mec="white", mew=0.4, zorder=3)
    offs = [((0, 5.5), "center"), ((-5, 0), "right"), ((5, 0), "left"), ((1, 5.5), "right"), ((-1, 5.5), "left")]
    for (_, r), (xy, ha) in zip(c.sort_values("mean_predicted_probability").iterrows(), offs):
        b.annotate(tx(f"n = {int(r.n)}"), (r.mean_predicted_probability, r.observed_failure_fraction),
                   xytext=xy, textcoords="offset points", ha=ha, va="center", fontsize=5.0, color=P["ink"])
    b.text(0.86, 0.95, tx("ideal"), fontsize=5.2, color=P["muted"], ha="right", va="center")
    b.set_xlim(0, 1); b.set_ylim(0, 1); b.set_aspect("equal", adjustable="box")
    b.set_xlabel(tx("predicted failure probability")); b.set_ylabel(tx("observed failure fraction"))
    title(b, "Task-held-out calibration (prediction loss)"); grid(b, "both")
    finish(fig, [a, b], out)


# ---------------------------------------------------------------------------------------- S8
def s8(src: Path, out: Path):
    t = pd.read_csv(src / "S8a_threshold_sensitivity.csv")
    p = pd.read_csv(src / "S8b_validation_cost_frontier.csv")
    fig, (a, b, c) = two_panel(h_mm=52, ratios=(1, 1, 1.25), wspace=0.6, left=0.07)
    x = t.screening_fraction_pct
    for ax, col, lab, colr in [(a, "mean_topk_recall", "mean true-top-$k$ recall" if figstyle.USETEX else "mean true-top-k recall", P["blue"]),
                               (b, "mean_selection_regret_norm", "mean normalised regret", P["amber"])]:
        ax.plot(x, t[col], "-o", color=colr, lw=0.9, ms=3.2, mec="white", mew=0.4, zorder=3)
        ax.set_xscale("log"); ax.xaxis.set_major_locator(FixedLocator([1, 2, 5, 10, 20])); ax.xaxis.set_minor_locator(NullLocator())
        ax.xaxis.set_major_formatter(FuncFormatter(pct_fmt)); ax.set_xlim(0.8, 25)
        ax.set_xlabel(tx("screening fraction (%)")); ax.set_ylabel(lab if figstyle.USETEX else tx(lab))
        grid(ax, "y")
    a.set_ylim(0, 0.6); title(a, "Elite-set recall")
    b.set_ylim(0, 3.5); title(b, "Selection regret")
    for k, (lab, col, ls, mk) in POLICY.items():
        s = p[p.policy == k].sort_values("validation_cost")
        c.plot(s.validation_cost, s.mean_policy_cost, ls=ls, marker=mk, color=col, lw=0.9, ms=2.6, mec="white", mew=0.3,
               zorder=3 if k == "risk_guided" else 2, label=tx(lab))
    c.set_xscale("log"); c.xaxis.set_major_locator(FixedLocator([0.025, 0.05, 0.1, 0.25, 0.5, 1.0])); c.xaxis.set_minor_locator(NullLocator())
    c.xaxis.set_major_formatter(FuncFormatter(lambda v, _: tx(f"{v:g}")))
    c.set_xlim(0.02, 1.25); c.set_ylim(0, 1.1)
    c.set_xlabel(tx("validation cost (normalised)")); c.set_ylabel(tx("mean policy cost"))
    c.legend(loc="upper left", fontsize=5.3, handlelength=1.8, borderaxespad=0.3)
    title(c, "Validation-cost frontier"); grid(c, "both")
    finish(fig, [a, b, c], out)


if __name__ == "__main__":
    figstyle.setup()
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    pkg = Path(sys.argv[3])
    which = [w for w in sys.argv[4:] if w.isdigit()] or list("12345678")
    fns = {"1": lambda: s1(src, out / "Figure_S1"), "2": lambda: s2(src, out / "Figure_S2"),
           "3": lambda: s3(src, out / "Figure_S3", pkg), "4": lambda: s4(src, out / "Figure_S4"),
           "5": lambda: s5(src, out / "Figure_S5"), "6": lambda: s6(src, out / "Figure_S6"),
           "7": lambda: s7(src, out / "Figure_S7"), "8": lambda: s8(src, out / "Figure_S8")}
    for k in which:
        print("Figure S" + k); fns[k]()
