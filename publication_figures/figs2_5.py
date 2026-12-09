"""Figures 2-5, drawn from the publication source-data workbooks (Figure_N_SourceData.xlsx)
and the companion CSV files in source_data/publication. No values are recomputed beyond the
grouping and averaging used by the original figure code."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle
from matplotlib.ticker import FixedLocator, NullFormatter

from figstyle import USETEX
from figstyle import P, LIGHT, MM, WIDTH_MM, DB_COLOR, DB_LABEL, EXT_SHORT, bf, tx, it, sc, stack, title, grid, zero, save

# PCA explained-variance fractions are not stored in the source data; they are taken from the
# frozen Figure 2a axis labels (PC1 18.4%, PC2 14.3%).
PCA_VAR = (18.4, 14.3)


class Data:
    def __init__(self, root: Path):
        self.pub = Path(root) / "source_data" / "publication"
        self._x = {}

    def sheet(self, fig: int, name: str) -> pd.DataFrame:
        key = (fig, name)
        if key not in self._x:
            self._x[key] = pd.read_excel(self.pub / f"Figure_{fig}_SourceData.xlsx", sheet_name=name)
        return self._x[key].copy()

    def csv(self, stem: str) -> pd.DataFrame:
        return pd.read_csv(self.pub / f"{stem}.csv", low_memory=False)


def rows_mm(axes_mm, top_mm, bottom_mm, gap_mm, n=2):
    """Figure height and gridspec fractions for n rows of axes_mm-tall plots, with fixed
    millimetre margins (titles above, tick/axis labels below) and a fixed gap between rows."""
    H = top_mm + bottom_mm + n * axes_mm + (n - 1) * gap_mm
    return H, dict(top=1 - top_mm / H, bottom=bottom_mm / H, hspace=gap_mm / axes_mm)


def fig_mm(w, h):
    return plt.figure(figsize=(w * MM, h * MM))


def distribute(fig, row, left_mm=1.0, right_mm=1.0, letter_mm=3.4, fixed_first=False):
    """Shift the panels of one row horizontally so that the visible gaps between them (tick labels,
    axis labels and centred titles included) are all equal. Each item is an axes or a list of axes
    that move together; letter_mm reserves room for the panel letter. With fixed_first, the first
    panel stays put and the rest are spread over the remaining width."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    W = fig.get_figwidth() * 25.4
    k = 25.4 / fig.dpi
    groups = [g if isinstance(g, (list, tuple)) else [g] for g in row]
    ext = []
    for g in groups:
        bbs = [a.get_tightbbox(r) for a in g]
        ext.append((min(b.x0 for b in bbs) * k - letter_mm, max(b.x1 for b in bbs) * k))
    widths = [e[1] - e[0] for e in ext]
    start = ext[0][1] if fixed_first else left_mm
    todo = range(1, len(groups)) if fixed_first else range(len(groups))
    span = (W - right_mm) - start
    n_gaps = len(todo) if fixed_first else len(todo) - 1
    gap = (span - sum(widths[i] for i in todo)) / max(n_gaps, 1)
    x = start + (gap if fixed_first else 0.0)
    for i in todo:
        dx = (x - ext[i][0]) / W
        for a in groups[i]:
            p = a.get_position()
            a.set_position([p.x0 + dx, p.y0, p.width, p.height])
        x += widths[i] + gap
    return gap


def swatch_label(ax, x, y, color, text, ytrans="axes", size=5.2):
    """Ink label keyed to a colour by a small square swatch (Nature: avoid coloured text).
    x in axes coordinates; y in axes or data coordinates."""
    tr = ax.transAxes if ytrans == "axes" else ax.get_yaxis_transform()
    ax.add_patch(Rectangle((x, y), 0.035, 0, transform=tr, lw=0))          # anchor for tight bbox
    ax.plot([x + 0.012], [y], marker="s", ms=3.2, color=color, transform=tr, clip_on=False, zorder=6, ls="none")
    ax.annotate(text, (x + 0.012, y), xycoords=tr, xytext=(4.0, 0), textcoords="offset points",
                ha="left", va="center", fontsize=size, color=P["ink"], zorder=6)


def label_panels(fig, axes_letters, gap_mm=1.2):
    """Bold panel letter at the top-left of each panel (left of its y-axis label), top-aligned with
    the centred panel title. Each item is (ax, letter) or ([ax, ax2, ...], letter); the first axes
    carries the title. Panels are registered on the figure for the clearance check in save()."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    inv = fig.transFigure.inverted()
    W = fig.get_figwidth() * 25.4
    Hmm = fig.get_figheight() * 25.4
    fig._panels = []
    for axs, letter in axes_letters:
        axs = axs if isinstance(axs, (list, tuple)) else [axs]
        ax = axs[0]
        t = ax.title
        pos = ax.get_position()
        def left_edge(a):
            bbs = [a.get_window_extent(r), a.yaxis.get_tightbbox(r), a.xaxis.get_tightbbox(r)]
            bbs += [c.get_tightbbox(r) for c in a.child_axes]
            return min(b.x0 for b in bbs if b is not None and b.width > 0)
        x0 = inv.transform((min(left_edge(a) for a in axs), 0))[0]
        lt = fig.text(x0, 0, bf(letter), fontsize=8.0, ha="left", va="top")
        fig.__dict__.setdefault("_letter_texts", []).append(lt)
        lw = inv.transform((lt.get_window_extent(r).width, 0))[0] - inv.transform((0, 0))[0]
        if t.get_text():
            tb = t.get_window_extent(r)
            tx0 = inv.transform((tb.x0, 0))[0]
            if tx0 < x0 + lw + gap_mm / W:          # wide title: keep letter clear of it
                lt.set_x(tx0 - lw - gap_mm / W)
            ytop = inv.transform((0, tb.y1))[1]
        else:
            ytop = pos.y1 + 2.5 / Hmm
        lt.set_y(ytop + 0.4 / Hmm)
        fig._panels.append((letter, list(axs) + [lt]))


def short(db):
    return EXT_SHORT.get(str(db), str(db))


def arrow_text():
    return r"$\rightarrow$"


# ====================================================================== Figure 2
def figure2(d: Data, out: Path):
    H, rw = rows_mm(axes_mm=29, top_mm=11.5, bottom_mm=10.5, gap_mm=24)
    fig = fig_mm(WIDTH_MM, H)
    gs = fig.add_gridspec(2, 3, left=0.085, right=0.975, bottom=rw["bottom"], top=rw["top"],
                          width_ratios=[1.25, 1, 1], wspace=0.62, hspace=rw["hspace"])

    # a: PCA of the shared descriptor space; the dense-core zoom and the legend sit in their own row
    #    below the scatter so that nothing is drawn over the data.
    suba = gs[:, 0].subgridspec(2, 2, height_ratios=[2.4, 0.85], width_ratios=[1.0, 0.62], hspace=0.38, wspace=0.08)
    ax = fig.add_subplot(suba[0, :])
    pca = d.csv("Figure_2a_mof_pca_final")
    order = ["arc_mof", "core_mof_2024", "csd_modified", "mofsimplify", "mosaec_db", "qmof"]
    MK = {"arc_mof": "o", "core_mof_2024": "s", "csd_modified": "^", "mofsimplify": "D", "mosaec_db": "v", "qmof": "P"}
    for db in order:
        g = pca[pca.database == db]
        ax.scatter(g.PC1, g.PC2, s=1.6, color=DB_COLOR[db], alpha=0.30, lw=0, rasterized=True, zorder=2)
    for db in order:
        g = pca[pca.database == db]
        ax.scatter(np.median(g.PC1), np.median(g.PC2), s=24, marker=MK[db], color=DB_COLOR[db], edgecolor="white", lw=0.6, zorder=5)
    ax.set_xlabel(tx(f"PC1 ({PCA_VAR[0]:.1f}% variance)"), labelpad=1.5)
    ax.set_ylabel(tx(f"PC2 ({PCA_VAR[1]:.1f}% variance)"))
    title(ax, "Database identity remains visible\nin shared descriptor space")
    zx, zy = (-1.2, 0.6), (-1.15, 0.05)
    ax.add_patch(Rectangle((zx[0], zy[0]), zx[1] - zx[0], zy[1] - zy[0], fill=False, ec=P["ink"], lw=0.5, zorder=6))
    ins = fig.add_subplot(suba[1, 0])
    for db in order:
        g = pca[pca.database == db]
        ins.scatter(g.PC1, g.PC2, s=0.8, color=DB_COLOR[db], alpha=0.15, lw=0, rasterized=True)
        ins.scatter(np.median(g.PC1), np.median(g.PC2), s=13, marker=MK[db], color=DB_COLOR[db], edgecolor="white", lw=0.4, zorder=5)
    ins.set_xlim(*zx); ins.set_ylim(*zy)
    ins.tick_params(labelsize=5.2, length=1.5, pad=1)
    for sp in ins.spines.values():
        sp.set_visible(True); sp.set_linewidth(0.4); sp.set_color(P["muted"])
    ins.set_title(it("dense core (boxed above), medians"), fontsize=5.6, pad=2, color=P["muted"])
    lax = fig.add_subplot(suba[1, 1]); lax.axis("off")
    handles = [Line2D([], [], ls="none", marker=MK[db], ms=3.6, color=DB_COLOR[db], label=tx(DB_LABEL[db])) for db in order]
    lax.legend(handles=handles, loc="center left", ncol=1, handletextpad=0.3, labelspacing=0.45, fontsize=5.9,
               borderaxespad=0, bbox_to_anchor=(0.0, 0.5))
    ax_a = [ax, ins, lax]

    # b: Cp rescue (paired)
    ax = fig.add_subplot(gs[0, 1])
    b = d.csv("Figure_2b_mof_transfer_rescue_final")
    s_, h_ = "strict_shared_geometry", "expanded_geometry_harmonized"
    for _, r in b.iterrows():
        ax.plot([0, 1], [r[s_], r[h_]], color=P["grey"], lw=0.8, alpha=0.9, zorder=1)
    ax.scatter(np.zeros(len(b)), b[s_], s=18, color=P["amber"], zorder=3, lw=0)
    ax.scatter(np.ones(len(b)), b[h_], s=18, color=P["teal"], zorder=3, lw=0)
    m = b[[s_, h_]].mean()
    ax.plot([0, 1], m.values, color=P["ink"], lw=1.0, marker="o", ms=4.2, zorder=4)
    red = 100 * (1 - m[h_] / m[s_])
    ax.text(0.97, 0.97, stack(f"{red:.1f}% lower\nmean penalty", "r") if not USETEX else
            r"\begin{tabular}{@{}r@{}}" + bf(f"{red:.1f}% lower") + r"\\" + bf("mean penalty") + r"\end{tabular}",
            transform=ax.transAxes, ha="right", va="top", fontsize=6.2, color=P["ink"])
    ax.set_xticks([0, 1]); ax.set_xticklabels([tx("strict\ngeometry"), tx("expanded +\nharmonised")])
    ax.set_xlim(-0.35, 1.35); ax.set_ylim(0, 0.23)
    ax.set_ylabel(tx("Spearman transfer penalty"))
    title(ax, "Expanded, harmonised geometry\nrescues Cp transfer")
    grid(ax, "y")
    ax_b = ax

    # c: scalar shift vs transfer penalty
    ax = fig.add_subplot(gs[0, 2])
    c = d.csv("Figure_2c_shift_vs_transfer_final")
    style = {"strict_shared_geometry": ("o", P["amber"], "strict geometry"),
             "expanded_geometry_harmonized": ("s", P["teal"], "expanded + harmonised"),
             "expanded_property_aware": ("^", P["blue"], "property-aware")}
    for mode in ["strict_shared_geometry", "expanded_geometry_harmonized", "expanded_property_aware"]:
        g = c[c.transfer_mode == mode]
        mk, col, lab = style[mode]
        ax.scatter(g.mean_abs_smd, g.transfer_penalty, s=14, marker=mk, color=col, lw=0, alpha=0.9, label=tx(lab))
    ax.set_xlabel(r"mean $|$" + tx("standardised descriptor shift") + r"$|$")
    ax.set_ylabel(tx("Spearman transfer penalty"))
    ax.set_ylim(0, 0.23)
    ax.legend(loc="upper right", handletextpad=0.2, labelspacing=0.3, fontsize=5.8)
    title(ax, "Lower scalar shift does not\nguarantee safer transfer")
    grid(ax, "y")
    ax.grid(True, axis="x", color=P["grid"], lw=0.35, alpha=0.55)
    ax_c = ax

    # d: QMOF information scope
    ax = fig.add_subplot(gs[1, 1])
    q = d.csv("Figure_2d_qmof_scope_final")
    q = q[q.status.astype(str) == "evaluated"]
    sv = q.groupby("ablation").spearman.mean().reindex(["full_features", "remove_same_functional_outputs", "geometry_only"])
    cols = [P["magenta"], P["blue"], P["teal"]]
    x = np.arange(3)
    ax.bar(x, sv.values, width=0.62, color=cols, zorder=2)
    for i, v in enumerate(sv.values):
        ax.text(i, v + 0.03, bf(f"{v:.2f}"), ha="center", va="bottom", fontsize=6.6)
    ax.set_xticks(x); ax.set_xticklabels([tx("full\ninformation"), tx("scope\ncontrolled"), tx("geometry\nonly")], fontsize=5.8)
    ax.set_ylim(0, 1.12); ax.set_ylabel(tx("Spearman (QMOF band gap)"))
    title(ax, "Information scope controls\napparent QMOF performance")
    grid(ax, "y")
    ax_d = ax

    # e: identity audit
    ax = fig.add_subplot(gs[1, 2])
    cw = d.sheet(2, "crosswalk_summary").iloc[0]
    vals = [int(cw.n_confirmed_match), int(cw.n_confirmed_no_match), int(cw.n_insufficient_evidence) + int(cw.n_ambiguous)]
    labs = ["matched", "no\ncounterpart", "unresolved"]
    cols = [P["teal"], P["blue"], P["amber"]]
    ax.bar(np.arange(3), vals, width=0.55, color=cols, alpha=0.45, lw=0, zorder=2)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.6, tx(str(v)), ha="center", va="bottom", fontsize=6.0, color=P["muted"])
    ax.set_xticks(np.arange(3)); ax.set_xticklabels([tx(l) for l in labs])
    ax.set_ylim(0, 36); ax.set_ylabel(tx("audited cases"))
    ax.text(0.98, 0.97, stack(f"structured manual audit\nn = {int(cw.n_rows)}, unresolved retained", "r"),
            transform=ax.transAxes, ha="right", va="top", fontsize=5.1, color=P["muted"])
    title(ax, "Material identity is audited\nrather than forced")
    grid(ax, "y")
    ax_e = ax

    distribute(fig, [ax_a, ax_b, ax_c])
    distribute(fig, [ax_a, ax_d, ax_e], fixed_first=True)
    label_panels(fig, [(ax_a, "a"), (ax_b, "b"), (ax_c, "c"), (ax_d, "d"), (ax_e, "e")])
    save(fig, out)


# ====================================================================== Figure 3
def _seq_cmap():
    return LinearSegmentedColormap.from_list("blue_seq", ["#FFFFFF", "#DCE7F4", P["blue"], "#1F3E6B"])


def figure3(d: Data, out: Path):
    H, rw = rows_mm(axes_mm=29, top_mm=11.5, bottom_mm=12.0, gap_mm=31)
    fig = fig_mm(WIDTH_MM, H)
    gs = fig.add_gridspec(2, 3, left=0.135, right=0.945, bottom=rw["bottom"], top=rw["top"], wspace=0.85, hspace=rw["hspace"],
                          width_ratios=[1.05, 1.0, 1.1])
    ext = d.sheet(3, "external_transfer")
    q = ext[ext.source_database.astype(str) != ext.target_database.astype(str)].copy()
    dbs = ["JARVIS-DFT", "MP-derived", "OQMD", "AFLOW-2"]

    # a: directional rank transfer
    ax = fig.add_subplot(gs[0, 0])
    mat = q.pivot_table(index="source_database", columns="target_database", values="cross_spearman", aggfunc="mean").reindex(index=dbs, columns=dbs)
    data = mat.to_numpy(float)
    im = ax.imshow(np.ma.masked_invalid(data), vmin=0, vmax=1, cmap=_seq_cmap(), aspect="equal")
    ax.set_facecolor("#F3F4F6")
    for i in range(4):
        for j in range(4):
            v = data[i, j]
            if np.isfinite(v):
                ax.text(j, i, tx(f"{v:.2f}"), ha="center", va="center", fontsize=5.6, color="white" if v > 0.55 else P["ink"])
            elif i != j:
                ax.text(j, i, tx("n/a"), ha="center", va="center", fontsize=5.2, color=P["muted"])
    ax.set_xticks(range(4)); ax.set_xticklabels([tx(short(x)) for x in dbs], rotation=30, ha="right")
    ax.set_yticks(range(4)); ax.set_yticklabels([tx(short(x)) for x in dbs])
    ax.set_xlabel(tx("destination"), labelpad=1); ax.set_ylabel(tx("source"))
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    cax_cb = ax.inset_axes([0.08, -0.47, 0.84, 0.045])
    cb = fig.colorbar(im, cax=cax_cb, orientation="horizontal")
    cb.outline.set_linewidth(0.4); cb.ax.tick_params(labelsize=5.4, width=0.4, length=1.6)
    cb.set_ticks([0, 0.5, 1.0])
    cb.set_label(tx("cross-source Spearman"), fontsize=5.8, labelpad=1)
    title(ax, "Rank transfer is\ndirectional")
    ax_a = ax

    # b: false-elite fraction per relationship
    ax = fig.add_subplot(gs[0, 1])
    s = q.groupby(["source_database", "target_database"]).false_elite_rate.mean().sort_values().reset_index()
    y = np.arange(len(s))
    ax.hlines(y, 0, s.false_elite_rate, color=P["grey"], lw=0.8, zorder=1)
    ax.scatter(s.false_elite_rate, y, s=16, color=P["amber"], zorder=3, lw=0)
    for yi, v in zip(y[-3:], s.false_elite_rate.values[-3:]):
        ax.text(v + 0.03, yi, tx(f"{v:.2f}"), va="center", fontsize=5.6)
    ax.set_yticks(y)
    ax.set_yticklabels([tx(short(a)) + arrow_text() + tx(short(b)) for a, b in zip(s.source_database, s.target_database)], fontsize=5.2)
    ax.tick_params(axis="y", pad=1.5)
    ax.set_xlim(0, 1.08); ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax.set_xlabel(tx("false-elite fraction (top 5%)"))
    title(ax, "Candidate selection can fail\ndespite usable rank")
    grid(ax, "x")
    ax_b = ax

    # c: protocol disagreement on matched compositions
    sub = gs[0, 2].subgridspec(2, 1, hspace=1.3)
    dis = d.sheet(3, "protocol_disagreement")
    specs = [("formation_energy", "formation energy", r"eV atom$^{-1}$", P["magenta"]), ("band_gap", "band gap", "eV", P["teal"])]
    cax = []
    for k, (prop, lab, unit, col) in enumerate(specs):
        ax = fig.add_subplot(sub[k])
        v = pd.to_numeric(dis.loc[dis.property == prop, "difference_mp_minus_jarvis"], errors="coerce").abs().dropna()
        med, p90 = float(v.median()), float(v.quantile(0.90))
        xmax = p90 * 1.42
        ax.barh(0, p90, height=0.22, left=0, color=P["grey"], lw=0, zorder=1)
        ax.scatter([med], [0], s=22, color=col, zorder=3, lw=0)
        ax.vlines(p90, -0.28, 0.28, color=P["ink"], lw=0.9, zorder=3)
        ax.text(0, 1.05, tx(f"median {med:.3g}"), ha="left", va="bottom", fontsize=5.6, color=P["ink"])
        ax.text(0, 0.38, tx(f"90th pct. {p90:.3g}"), ha="left", va="bottom", fontsize=5.6, color=P["ink"])
        ax.set_xlim(0, xmax); ax.set_ylim(-0.5, 2.0); ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.set_xlabel(r"$|\Delta_{\mathrm{MP-JARVIS}}|$ " + tx(lab.replace("formation energy", "E_form").replace("band gap", "gap")) + " (" + unit + ")" if False else
                      r"$|$" + tx("MP") + r"$-$" + tx("JARVIS") + r"$|$ " + tx(lab) + " (" + unit + ")", fontsize=5.6, labelpad=1.5)
        ax.tick_params(axis="x", labelsize=5.6)
        ax.xaxis.set_major_locator(__import__("matplotlib").ticker.MaxNLocator(3))
        ax.text(p90 + 0.04 * xmax, 0, tx(f"n = {len(v):,}"), ha="left", va="center", fontsize=5.4, color=P["muted"])
        ax.grid(True, axis="x", color=P["grid"], lw=0.35, alpha=0.6); ax.set_axisbelow(True)
        cax.append(ax)
    title(cax[0], "Matched compositions retain\nprotocol imprint")
    ax_c = cax

    # d: Matbench structured OOD
    ax = fig.add_subplot(gs[1, 0])
    mb = d.sheet(3, "matbench_ood")
    s = mb.groupby("split").spearman.mean().sort_values(ascending=True)
    names = {"random": "random", "structure_cluster_holdout": "structure cluster", "composition_cluster_holdout": "composition cluster",
             "element_holdout": "element", "property_tail_holdout": "property tail"}
    y = np.arange(len(s))
    ax.hlines(y, 0, s.values, color=P["grey"], lw=0.8)
    ax.scatter(s.values, y, s=16, color=[P["grey"] if k == "random" else P["blue"] for k in s.index], zorder=3, lw=0)
    for yi, v in zip(y, s.values):
        ax.text(v + (0.04 if v >= 0 else -0.04), yi, tx(f"{v:.2f}"), va="center", ha="left" if v >= 0 else "right", fontsize=5.6)
    zero(ax, "x")
    ax.set_yticks(y); ax.set_yticklabels([tx(names.get(k, k)) for k in s.index])
    ax.set_xlim(-0.5, 1.0); ax.set_xlabel(tx("mean Spearman (Matbench)"))
    title(ax, "Structured OOD overturns\nrandom-split conclusions")
    grid(ax, "x")
    ax_d = ax

    # e: measurable shift vs held-out rank
    ax = fig.add_subplot(gs[1, 1])
    mi = d.sheet(3, "matbench_imprint")
    a = mi.groupby("split").source_separability_auc.mean()
    common = a.index.intersection(s.index)
    ax.scatter(a.loc[common], s.loc[common], s=18, color=[P["grey"] if k == "random" else P["teal"] for k in common], zorder=3, lw=0)
    offs = {"random": (4, 0), "structure_cluster_holdout": (-5, 6), "composition_cluster_holdout": (-5, 0),
            "element_holdout": (-5, -6), "property_tail_holdout": (-5, 3)}
    for k in common:
        dx, dy = offs.get(k, (4, 2))
        ax.annotate(tx(names.get(k, k)), (a[k], s[k]), xytext=(dx, dy), textcoords="offset points",
                    ha="left" if dx > 0 else "right", va="center", fontsize=5.6, color=P["ink"])
    ax.set_xlim(0.45, 1.03); ax.set_ylim(-0.25, 0.9)
    zero(ax, "y")
    ax.set_xlabel(stack("source-separability AUC\n(pre-deployment)", "c"))
    ax.set_ylabel(tx("held-out Spearman"))
    title(ax, "Measurable shift is not a\nuniversal loss calibration")
    grid(ax, "both")
    ax_e = ax

    # f: external rank vs elite selection
    ax = fig.add_subplot(gs[1, 2])
    qq = q[q.target_database.isin(["OQMD", "AFLOW-2"]) & q.source_database.isin(["JARVIS-DFT", "MP-derived"])]
    s2 = qq.groupby(["property", "source_database", "target_database"]).agg(rho=("cross_spearman", "mean"), fe=("false_elite_rate", "mean")).reset_index()
    s2 = s2.sort_values(["property", "source_database"], ascending=[False, True]).reset_index(drop=True)
    y = np.arange(len(s2))[::-1]
    for yi, (_, r) in zip(y, s2.iterrows()):
        ax.barh(yi, abs(r.fe - r.rho), height=0.16, left=min(r.rho, r.fe), color=P["grid"], lw=0, zorder=1)
    ax.scatter(s2.rho, y, s=18, color=P["blue"], zorder=3, lw=0, label=tx("cross-source Spearman"))
    ax.scatter(s2.fe, y, s=18, color=P["amber"], zorder=3, lw=0, label=tx("false-elite fraction"))
    ax.set_yticks(y)
    ax.set_yticklabels([tx(short(r.source_database)) + arrow_text() + tx(r.target_database) + "\n" + tx(r.property.replace("_", " "))
                        for _, r in s2.iterrows()], fontsize=5.3)
    ax.set_xlim(0, 1.0); ax.set_ylim(-0.7, len(s2) - 0.3)
    ax.set_xlabel(tx("Spearman or false-elite fraction"))
    ax.legend(loc="upper right", ncol=1, handletextpad=0.1, fontsize=5.6, borderaxespad=0.1)
    ax.set_ylim(-0.6, len(s2) + 0.5)
    title(ax, "External rank and elite-selection\nreliability diverge")
    grid(ax, "x")
    ax_f = ax

    distribute(fig, [ax_a, ax_b, ax_c])
    distribute(fig, [ax_d, ax_e, ax_f])
    label_panels(fig, [(ax_a, "a"), (ax_b, "b"), (ax_c, "c"), (ax_d, "d"), (ax_e, "e"), (ax_f, "f")])
    save(fig, out)


# ====================================================================== Figure 4
def figure4(d: Data, out: Path):
    H, rw = rows_mm(axes_mm=29, top_mm=12.0, bottom_mm=17.5, gap_mm=17)
    fig = fig_mm(WIDTH_MM, H)
    # rows get their own column spacing: the bottom row carries long tick labels
    h = 29 / H
    gtop = fig.add_gridspec(1, 3, left=0.145, right=0.97, bottom=rw["top"] - h, top=rw["top"], wspace=1.0)
    gbot = fig.add_gridspec(1, 3, left=0.145, right=0.97, bottom=rw["bottom"], top=rw["bottom"] + h, wspace=1.4)
    gs = {(0, i): gtop[0, i] for i in range(3)} | {(1, i): gbot[0, i] for i in range(3)}
    rs = d.sheet(4, "risk_summary")
    rs = rs[pd.to_numeric(rs.spearman, errors="coerce").notna()]
    scheme_name = {"leave_one_task_family_out": "task family", "leave_one_database_pair_out": "database pair",
                   "leave_one_domain_family_out": "domain family"}
    out_col = {"prediction_loss": P["blue"], "screening_loss": P["amber"]}

    # a: held-out Spearman with 95% CI
    ax = fig.add_subplot(gs[0, 0])
    a = rs[(rs.analysis_type == "database_imprint_model_averaged") & (rs.model == "full_imprint") & rs.validation_scheme.isin(scheme_name)].copy()
    a = a.sort_values("spearman").reset_index(drop=True)
    y = np.arange(len(a))
    for yi, (_, r) in zip(y, a.iterrows()):
        col = out_col[r.outcome_axis]
        if pd.notna(r.spearman_ci95_low):
            ax.hlines(yi, r.spearman_ci95_low, r.spearman_ci95_high, color=col, lw=0.9, alpha=0.55)
        ax.scatter(r.spearman, yi, s=18, color=col, zorder=3, lw=0)
    zero(ax, "x")
    ax.set_yticks(y)
    ax.set_yticklabels([tx(r.outcome_axis.replace("_loss", "")) + "\n" + it(scheme_name[r.validation_scheme] + " held out") for _, r in a.iterrows()], fontsize=5.8)
    ax.set_xlim(-1, 1); ax.set_xlabel(tx("held-out Spearman (95% CI)"))
    title(ax, "Generalisation depends on\nwhat is held out")
    grid(ax, "x")
    ax_a = ax

    # b: database-only vs + model family (task family held out)
    ax = fig.add_subplot(gs[0, 1])
    t = rs[rs.validation_scheme == "leave_one_task_family_out"]
    vals = {}
    for o in ["prediction_loss", "screening_loss"]:
        for mdl in ["full_imprint", "full_imprint_plus_model"]:
            r = t[(t.outcome_axis == o) & (t.model == mdl)]
            vals[(o, mdl)] = (float(r.iloc[0].spearman), float(r.iloc[0].spearman_ci95_low), float(r.iloc[0].spearman_ci95_high)) if len(r) else (np.nan,) * 3
    x = np.arange(2); w = 0.34
    for k, (mdl, col, lab) in enumerate([("full_imprint", P["blue"], "database diagnostics only"), ("full_imprint_plus_model", P["teal"], "+ model family")]):
        v = [vals[(o, mdl)] for o in ["prediction_loss", "screening_loss"]]
        xx = x + (k - 0.5) * w
        mids = np.array([u[0] for u in v])
        ax.bar(xx, np.nan_to_num(mids), w * 0.92, color=col, zorder=2, label=tx(lab))
        for xi, (mu, lo, hi) in zip(xx, v):
            if np.isfinite(mu) and np.isfinite(lo):
                ax.errorbar(xi, mu, yerr=[[mu - lo], [hi - mu]], fmt="none", ecolor=P["ink"], elinewidth=0.6, capsize=1.6, capthick=0.6, zorder=3)
            if not np.isfinite(mu):
                ax.text(xi, 0.03, tx("n/a"), ha="center", va="bottom", fontsize=5.6, color=P["muted"])
    zero(ax, "y")
    ax.set_xticks(x); ax.set_xticklabels([tx("prediction"), tx("screening")])
    ax.set_ylim(0, 1.32); ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0]); ax.set_ylabel(tx("task-held-out Spearman"))
    ax.legend(loc="upper left", fontsize=5.7, handlelength=1.0)
    title(ax, "Model family is a\nconditional factor")
    grid(ax, "y")
    ax_b = ax

    # c: within-domain association
    ax = fig.add_subplot(gs[0, 2])
    wd = d.sheet(4, "within_domain").sort_values("spearman_within_domain").reset_index(drop=True)
    dom = {"inorganic_cross_database": "inorganic", "matbench_controlled_ood": "Matbench OOD",
           "mof_cross_database": "MOF"}
    y = np.arange(len(wd))
    for yi, (_, r) in zip(y, wd.iterrows()):
        col = out_col[r.outcome_axis]
        ax.hlines(yi, 0, r.spearman_within_domain, color=P["grey"], lw=0.8)
        ax.scatter(r.spearman_within_domain, yi, s=18, color=col, zorder=3, lw=0)
    zero(ax, "x")
    ax.set_yticks(y)
    ax.set_yticklabels([tx(dom.get(r.domain_family, r.domain_family)) + "\n" + it(r.outcome_axis.replace("_loss", "") + f", n = {int(r.n)}") for _, r in wd.iterrows()], fontsize=5.8)
    ax.set_xlim(-1.5, 1.05); ax.set_xticks([-1, 0, 1]); ax.set_xlabel(tx("within-domain Spearman (loss)"))
    handles = [Line2D([], [], ls="none", marker="o", ms=3.5, color=out_col[o], label=tx(o.replace("_loss", ""))) for o in out_col]
    ax.set_ylim(-0.6, len(wd) - 1 + 1.75)          # an empty band above the top row holds the legend
    ax.legend(handles=handles, loc="upper left", fontsize=5.6, handletextpad=0.1, borderaxespad=0.15, labelspacing=0.25)
    title(ax, "Association changes\nacross domains")
    grid(ax, "x")
    ax_c = ax

    # d: frozen external tests
    ax = fig.add_subplot(gs[1, 0])
    gate = d.sheet(1, "claim_gate").iloc[0]
    for sheet, lab, mk, col, rho, n in [("oqmd_frozen", "OQMD", "o", P["teal"], gate.oqmd_external_spearman, gate.oqmd_external_n),
                                         ("aflow_frozen", "AFLOW-2", "s", P["amber"], gate.aflow_external_spearman, gate.aflow_external_n)]:
        g = d.sheet(4, sheet).dropna(subset=["prediction_loss", "predicted_prediction_loss_frozen"])
        ax.scatter(g.prediction_loss, g.predicted_prediction_loss_frozen, s=20, marker=mk, color=col, lw=0, zorder=3,
                   label=(r"\begin{tabular}{@{}l@{}}" + tx(f"{lab}, n = {int(n)}") + r"\\$\rho_{\mathrm{S}}=" + f"{float(rho):+.2f}" + r"$\end{tabular}") if USETEX else tx(f"{lab}, n = {int(n)}, rho = {float(rho):+.2f}"))
    ax.plot([0, 1], [0, 1], ls=(0, (3, 2)), color=P["grey"], lw=0.7, zorder=1)
    ax.text(0.0, 1.075, tx("JARVIS, MP") + arrow_text() + tx("AFLOW-2"), ha="left", va="bottom", fontsize=5.2, color=P["ink"])
    ax.set_xlim(-0.03, 1.03); ax.set_ylim(0.0, 1.2); ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_xlabel(tx("realised prediction loss")); ax.set_ylabel(tx("frozen-model predicted loss"))
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.25), ncol=2, fontsize=5.3, handletextpad=0.1,
              columnspacing=0.8, borderaxespad=0)
    title(ax, "Two independent frozen\nprovenance tests")
    grid(ax, "both")
    ax_d = ax

    # e: ridge coefficients with 95% CI
    ax = fig.add_subplot(gs[1, 1])
    co = d.sheet(4, "risk_coefficients")
    co = co[(co.analysis_type == "database_imprint_model_averaged") & (co.outcome_axis == "prediction_loss") &
            (co.validation_scheme == "leave_one_task_family_out") & (co.feature_class == "database_imprint")]
    co = co.sort_values("abs_coefficient").tail(8).reset_index(drop=True)
    y = np.arange(len(co))
    vv = co.standardized_ridge_coefficient.to_numpy(float)
    ax.barh(y, vv, height=0.55, color=[P["amber"] if v > 0 else P["blue"] for v in vv], alpha=0.45, lw=0, zorder=2)
    lo, hi = co.coefficient_ci95_low.to_numpy(float), co.coefficient_ci95_high.to_numpy(float)
    ok = np.isfinite(lo) & np.isfinite(hi)
    ax.errorbar(vv[ok], y[ok], xerr=[vv[ok] - lo[ok], hi[ok] - vv[ok]], fmt="none", ecolor=P["muted"], elinewidth=0.45, capsize=1.0, capthick=0.45, zorder=3)
    zero(ax, "x")
    ax.set_yticks(y); ax.set_yticklabels([tx(f.replace("_", " ")) for f in co.feature], fontsize=5.2)
    ax.tick_params(axis="y", pad=1.5)
    ax.set_xlabel(tx("standardised coefficient, logit(loss)"))
    title(ax, "Diagnostics remain descriptive,\nnot universal laws")
    grid(ax, "x")
    ax_e = ax

    # f: across regimes
    ax = fig.add_subplot(gs[1, 2])
    vv = []
    for sch in ["leave_one_task_family_out", "leave_one_database_pair_out", "leave_one_domain_family_out"]:
        r = rs[(rs.analysis_type == "database_imprint_model_averaged") & (rs.model == "full_imprint") & (rs.outcome_axis == "prediction_loss") & (rs.validation_scheme == sch)]
        vv.append(float(r.iloc[0].spearman))
    vv += [float(gate.oqmd_external_spearman), float(gate.aflow_external_spearman)]
    labels = ["task family held out", "database pair held out", "domain family held out", "OQMD frozen", "AFLOW-2 frozen"]
    cols = [P["blue"], P["amber"], P["magenta"], P["teal"], P["amber"]]
    y = np.array([4.6, 3.6, 2.6, 1.0, 0.0])
    ax.barh(y, vv, height=0.62, color=cols, zorder=2)
    for yi, v in zip(y, vv):
        ax.text(v + (0.04 if v >= 0 else -0.04), yi, tx(f"{v:+.2f}"), ha="left" if v >= 0 else "right", va="center", fontsize=5.6)
    zero(ax, "x")
    ax.axhline(1.8, color=P["grid"], lw=0.6, ls=(0, (2, 2)))
    ax.set_yticks(y); ax.set_yticklabels([tx(l) for l in labels], fontsize=5.2)
    ax.tick_params(axis="y", pad=1.5)
    ax.set_xlim(-1.35, 1.05); ax.set_xlabel(tx("Spearman (prediction loss)"))
    title(ax, "No single provenance-risk\ncalibration survives every regime")
    grid(ax, "x")
    ax_f = ax

    distribute(fig, [ax_a, ax_b, ax_c])
    distribute(fig, [ax_d, ax_e, ax_f])
    label_panels(fig, [(ax_a, "a"), (ax_b, "b"), (ax_c, "c"), (ax_d, "d"), (ax_e, "e"), (ax_f, "f")])
    save(fig, out)


# ====================================================================== Figure 5
STRAT = {
    "source_only": ("source only", P["grey"], (0, (1.2, 1.2))),
    "output_calibration": ("output calibration", P["magenta"], (0, (3.5, 1.5))),
    "target_augmented_retrain": ("target-augmented retraining", P["blue"], "-"),
    "target_only_local": ("target-only local model", P["teal"], (0, (4, 1.2, 1, 1.2))),
}
BUDGET_TICKS = [0, 25, 100, 500, 1000]


def _dodge(b, k, n=4):
    """Small horizontal offset per strategy so error bars at the same budget do not overlap.
    Multiplicative on the log part of the axis, additive near zero (symlog, linthresh 25)."""
    off = (k - (n - 1) / 2)
    return np.where(b > 0, b * (1 + 0.055 * off), off * 2.2)


def _budget_axis(ax):
    ax.set_xscale("symlog", linthresh=25, linscale=0.6)
    ax.xaxis.set_major_locator(FixedLocator(BUDGET_TICKS))
    ax.set_xticklabels([tx(str(t)) for t in BUDGET_TICKS])
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlim(-2, 1250)
    ax.set_xlabel(tx("destination labels"))


def figure5(d: Data, out: Path):
    H, rw = rows_mm(axes_mm=29, top_mm=18.5, bottom_mm=10.0, gap_mm=24)
    fig = fig_mm(WIDTH_MM, H)
    gs = fig.add_gridspec(2, 3, left=0.075, right=0.985, bottom=rw["bottom"], top=rw["top"], wspace=0.50, hspace=rw["hspace"])

    # a: prediction vs screening degradation
    ax = fig.add_subplot(gs[0, 0])
    m = d.sheet(5, "model_averaged_episodes")[["prediction_loss", "screening_loss", "domain_family"]].dropna()
    dcol = {"inorganic_cross_database": (P["blue"], "o", "inorganic"),
            "matbench_controlled_ood": (P["amber"], "s", "Matbench OOD"),
            "mof_cross_database": (P["magenta"], "^", "MOF cross-database")}
    for dom, g in m.groupby("domain_family"):
        col, mk, lab = dcol.get(str(dom), (P["grey"], "o", str(dom)))
        ax.scatter(g.prediction_loss, g.screening_loss, s=14, marker=mk, color=col, lw=0, alpha=0.9, label=tx(lab), zorder=3)
    ax.plot([0, 1], [0, 1], ls=(0, (3, 2)), color=P["grey"], lw=0.6, zorder=1)
    ax.set_xlim(-0.03, 1.03); ax.set_ylim(-0.03, 1.08)
    ax.set_xlabel(tx("prediction loss")); ax.set_ylabel(tx("screening loss"))
    ax.legend(loc="lower right", fontsize=5.6, handletextpad=0.2)
    title(ax, "Prediction and decision\ndegradation separate")
    grid(ax, "both")
    ax_a = ax

    lb = d.sheet(5, "local_matched_summary")
    oq = lb[(lb.target_database.astype(str) == "OQMD") & (lb.property.astype(str) == "formation_energy") & pd.to_numeric(lb.budget, errors="coerce").ge(0)]
    panels = [(gs[0, 1], "mean_metric_rmse", "test RMSE (eV atom$^{-1}$)", "OQMD formation energy:\nnumerical scale"),
              (gs[0, 2], "mean_metric_spearman", "test Spearman", "OQMD formation energy:\nglobal rank"),
              (gs[1, 0], "mean_metric_false_elite_rate", "false-elite fraction (top 5%)", "OQMD formation energy:\nelite selection")]
    axes_bcd = []
    for pos, metric, ylab, ttl in panels:
        ax = fig.add_subplot(pos)
        base = metric.replace("mean_", "")
        s = oq.groupby(["strategy", "budget"], as_index=False).agg(y=(metric, "mean"), lo=(f"ci95_low_{base}", "mean"), hi=(f"ci95_high_{base}", "mean"))
        for k_st, st in enumerate(["source_only", "output_calibration", "target_augmented_retrain", "target_only_local"]):
            g = s[s.strategy == st].sort_values("budget")
            if g.empty:
                continue
            lab, col, ls = STRAT[st]
            xb = _dodge(g.budget.to_numpy(float), k_st)
            hero = metric != "mean_metric_rmse"   # c and d carry the central contrast
            ax.plot(xb, g.y, color=col, ls=ls, lw=1.0 if hero else 0.6, zorder=3, label=tx(lab))
            ax.errorbar(xb, g.y, yerr=[g.y - g.lo, g.hi - g.y], fmt="o", ms=2.8 if hero else 1.9, color=col, ecolor=col,
                        elinewidth=0.6 if hero else 0.4, capsize=1.3, capthick=0.6, zorder=4)
        _budget_axis(ax)
        ax.set_ylabel(tx(ylab))
        title(ax, ttl)
        grid(ax, "y")
        axes_bcd.append(ax)
    lo_, hi_ = axes_bcd[2].get_ylim(); axes_bcd[2].set_ylim(lo_, hi_ + 0.06)
    axes_bcd[2].text(0.97, 0.97, it("rank recovery does not imply\nelite-selection recovery"), transform=axes_bcd[2].transAxes,
                     ha="right", va="top", fontsize=5.6, color=P["ink"])
    handles = [Line2D([], [], color=STRAT[k][1], ls=STRAT[k][2], lw=1.0, marker="o", ms=2.2, label=tx(STRAT[k][0])) for k in STRAT]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 0.995), ncol=4, fontsize=6.0,
               handlelength=2.4, columnspacing=1.6, frameon=False)

    # e: AFLOW-2 observed local-model performance
    ax = fig.add_subplot(gs[1, 1])
    af = lb[(lb.target_database.astype(str) == "AFLOW-2") & (lb.property.astype(str) == "band_gap") & pd.to_numeric(lb.budget, errors="coerce").isin([0, 25, 50, 100, 250, 500, 1000])]
    s = af.groupby(["strategy", "budget"], as_index=False).agg(rho=("mean_metric_spearman", "mean"))
    for st in ["source_only", "output_calibration", "target_augmented_retrain", "target_only_local"]:
        g = s[s.strategy == st].sort_values("budget")
        if g.empty:
            continue
        lab, col, ls = STRAT[st]
        ax.plot(g.budget, g.rho, color=col, ls=ls, lw=1.0, marker="o", ms=2.2, zorder=3)
    learn = d.sheet(5, "aflow_learnability")
    for variant, col, lab in [("frozen_reservoir", P["amber"], "frozen local model"), ("label_enriched_sensitivity", P["teal"], "50k-label sensitivity")]:
        e = learn[learn.dataset_variant.astype(str) == variant]
        if e.empty:
            continue
        mu, lo, hi = float(e.iloc[0].mean_spearman), float(e.iloc[0].ci95_low_spearman), float(e.iloc[0].ci95_high_spearman)
        ax.axhspan(lo, hi, color=col, alpha=0.12, lw=0, zorder=0)
        ax.axhline(mu, color=col, lw=0.7, zorder=1)
        txt = tx(f"{lab}, ") + r"$\rho_{\mathrm{S}}\approx" + f"{mu:.2f}" + "$"
        if variant == "label_enriched_sensitivity":   # above its own band, clear of every curve
            swatch_label(ax, 0.04, hi + 0.0025, col, txt, ytrans="data")
        else:                                          # in the empty strip below the curves, keyed by a swatch
            swatch_label(ax, 0.30, 0.06, col, txt, ytrans="axes")
    _budget_axis(ax)
    lo_, hi_ = ax.get_ylim(); ax.set_ylim(lo_ - 0.012, max(hi_, 0.156))
    ax.set_ylabel(tx("test Spearman"))
    title(ax, "AFLOW-2: observed\nlocal-model performance")
    grid(ax, "y")
    ax_e = ax

    # f: deployment principle
    ax = fig.add_subplot(gs[1, 2])
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    title(ax, "Deployment\nprinciple")
    steps = [(0.5, 0.93, "1", "Diagnose", "provenance and representation", "blue"),
             (0.5, 0.70, "2", "Validate", "the decision metric", "teal"),
             (0.5, 0.47, "3", "Act", "transfer, adapt, localise, defer", "amber")]
    for x, y, n, h, sub, col in steps:
        ax.add_patch(Circle((0.10, y), 0.062, transform=ax.transAxes, facecolor="white", edgecolor=P[col], lw=0.9))
        ax.text(0.10, y, bf(n), ha="center", va="center", fontsize=6.6, color=P["ink"])
        ax.text(0.20, y + 0.045, bf(h), ha="left", va="center", fontsize=6.8, color=P["ink"])
        ax.text(0.20, y - 0.055, tx(sub), ha="left", va="center", fontsize=5.5, color=P["ink"])
    for ya, yb in [(0.865, 0.765), (0.635, 0.535)]:
        ax.add_patch(FancyArrowPatch((0.10, ya), (0.10, yb), transform=ax.transAxes, arrowstyle="-|>", mutation_scale=6,
                                     color=P["muted"], lw=0.6))
    note = ax.text(0.5, 0.09, stack("Validate the scientific decision itself;\nimprovement on a proxy metric\nis not sufficient.", "c"),
                   transform=ax.transAxes, ha="center", va="center", fontsize=5.6, zorder=3)
    fig.canvas.draw()
    nb = note.get_window_extent(fig.canvas.get_renderer()).transformed(ax.transAxes.inverted())
    px, py = 0.035, 0.035                      # box sized from the text it holds
    ax.add_patch(FancyBboxPatch((nb.x0 - px, nb.y0 - py), nb.width + 2 * px, nb.height + 2 * py,
                                boxstyle="round,pad=0,rounding_size=0.035", transform=ax.transAxes, clip_on=False,
                                facecolor=P["light_blue"], edgecolor=P["blue"], lw=0.5, zorder=2))
    ax_f = ax

    distribute(fig, [ax_a, axes_bcd[0], axes_bcd[1]])
    distribute(fig, [axes_bcd[2], ax_e, ax_f])
    label_panels(fig, [(ax_a, "a"), (axes_bcd[0], "b"), (axes_bcd[1], "c"), (axes_bcd[2], "d"), (ax_e, "e"), (ax_f, "f")])
    save(fig, out)
