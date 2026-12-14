"""Shared visual style for the main figures: LaTeX (Computer Modern) typography, journal widths,
and the paper's semantic colour palette.

Text is rendered by LaTeX when a TeX installation is available (``latex`` on PATH), which gives
Computer Modern with embedded Type 1 fonts. Without LaTeX the figures fall back to Matplotlib's
built-in Computer Modern (cmr10 / mathtext ``cm``), so they can still be regenerated anywhere.
"""
from __future__ import annotations

import re
import os
import shutil
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

MM = 1 / 25.4                      # inches per millimetre
WIDTH_MM = 183.0                   # double-column width
USETEX = bool(shutil.which("latex") and shutil.which("dvipng")) and os.environ.get("FIG_NO_TEX") != "1"
# Typeface: "sans" (Helvetica; Nature figure specification, default) or "cm" (Computer Modern).
FONT = os.environ.get("FIG_FONT", "sans").lower()

# Semantic palette (unchanged from the paper): colours encode meaning, not datasets.
P = {
    "ink": "#20262E",
    "muted": "#667085",
    "grid": "#D8DEE6",
    "blue": "#3B6FB6",            # prediction / reference
    "teal": "#2A9D8F",            # validated / adapted information
    "magenta": "#A95C8D",         # information scope / model conditionality
    "amber": "#D39A2C",           # caution / unresolved / failure
    "grey": "#AAB4C0",            # baseline
    "light_blue": "#F2F7FB",
    "light_teal": "#F0F8F6",
    "light_magenta": "#FAF3F7",
    "light_amber": "#FFF9EE",
}
LIGHT = {"blue": P["light_blue"], "teal": P["light_teal"], "magenta": P["light_magenta"],
         "amber": P["light_amber"], "grey": "#F6F7F9", "ink": "#F6F7F9"}

# MOF source databases, drawn from the same palette (Figure 2).
DB_COLOR = {
    "arc_mof": P["blue"], "core_mof_2024": "#8FB0DC", "csd_modified": P["amber"],
    "mofsimplify": P["teal"], "mosaec_db": P["magenta"], "qmof": "#4A5563",
}
DB_LABEL = {
    "arc_mof": "ARC-MOF", "core_mof_2024": "CoRE MOF 2024", "csd_modified": "CSD-modified",
    "mofsimplify": "MOFSimplify", "mosaec_db": "MOSAEC-DB", "qmof": "QMOF",
}
EXT_SHORT = {"JARVIS-DFT": "JARVIS", "MP-derived": "MP", "OQMD": "OQMD", "AFLOW-2": "AFLOW-2"}

_TEX_ESC = {"_": r"\_", "%": r"\%", "&": r"\&", "#": r"\#"}


def tx(s: str) -> str:
    """Escape plain text for LaTeX (leaves $...$ maths untouched)."""
    if not USETEX:
        return s
    parts = re.split(r"(\$[^$]*\$)", str(s))
    out = []
    for p in parts:
        if p.startswith("$") and p.endswith("$") and len(p) > 1:
            out.append(p)
        else:
            for k, v in _TEX_ESC.items():
                p = p.replace(k, v)
            out.append(p)
    return "".join(out)


def _wrap(cmd: str, s: str) -> str:
    # LaTeX groups cannot span the line breaks Matplotlib inserts, so wrap each line separately.
    return "\n".join(r"\%s{" % cmd + tx(line) + "}" for line in str(s).split("\n"))


def bf(s: str) -> str:
    """Bold text (LaTeX \\textbf, or plain text in the fallback)."""
    return _wrap("textbf", s) if USETEX else s


def sc(s: str) -> str:
    """Small capitals for section headers."""
    if FONT == "sans":           # Helvetica has no small capitals: plain sentence-case text
        return tx(s)
    return _wrap("textsc", s) if USETEX else s.upper()


def it(s: str) -> str:
    return _wrap("textit", s) if USETEX else s


def setup() -> None:
    base = {
        "font.size": 7.0,
        "axes.titlesize": 7.0,
        "axes.labelsize": 7.0,
        "xtick.labelsize": 6.2,
        "ytick.labelsize": 6.2,
        "legend.fontsize": 6.0,
        "axes.titlepad": 4.0,
        "axes.labelpad": 2.5,
        "axes.edgecolor": P["ink"],
        "axes.labelcolor": P["ink"],
        "axes.linewidth": 0.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.color": P["ink"],
        "ytick.color": P["ink"],
        "xtick.major.width": 0.5,
        "ytick.major.width": 0.5,
        "xtick.major.size": 2.2,
        "ytick.major.size": 2.2,
        "xtick.major.pad": 2.0,
        "ytick.major.pad": 2.0,
        "lines.linewidth": 0.9,
        "legend.frameon": False,
        "legend.handlelength": 1.4,
        "legend.borderaxespad": 0.2,
        "figure.dpi": 150,
        "savefig.dpi": 600,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "path",
        "text.color": P["ink"],
        "axes.unicode_minus": True,
    }
    if USETEX and FONT == "sans":
        base.update({
            "text.usetex": True,
            "font.family": "sans-serif",
            "text.latex.preamble": (r"\usepackage[T1]{fontenc}\usepackage[scaled=1.0]{helvet}"
                                    r"\renewcommand{\familydefault}{\sfdefault}\usepackage{amsmath}\usepackage{amssymb}"
                                    r"\usepackage[eulergreek]{sansmath}\sansmath"),
        })
    elif USETEX:
        base.update({
            "text.usetex": True,
            "font.family": "serif",
            "font.serif": ["Computer Modern Roman"],
            "text.latex.preamble": r"\usepackage[T1]{fontenc}\usepackage{amsmath}\usepackage{amssymb}",
        })
    elif FONT == "sans":
        base.update({
            "font.family": "sans-serif",
            "font.sans-serif": ["Helvetica", "Arial", "Liberation Sans", "Nimbus Sans", "DejaVu Sans"],
            "mathtext.fontset": "custom",
            "mathtext.rm": "sans", "mathtext.it": "sans:italic", "mathtext.bf": "sans:bold",
            "axes.formatter.use_mathtext": True,
        })
    else:
        base.update({
            "font.family": "serif",
            "font.serif": ["cmr10"],
            "mathtext.fontset": "cm",
            "axes.formatter.use_mathtext": True,
            "axes.unicode_minus": False,
        })
    plt.rcParams.update(base)


def panel(ax, label: str, x: float = -0.02, y: float = 1.0, transform=None) -> None:
    """Bold lowercase panel label at the top left of an axes."""
    ax.text(x, y, bf(label), transform=transform or ax.transAxes, ha="right", va="bottom",
            fontsize=8.5, color=P["ink"])


def stack(s: str, align: str = "l") -> str:
    """Multi-line label set by LaTeX itself (even line spacing); plain newlines in the fallback."""
    lines = str(s).split("\n")
    if not USETEX or len(lines) == 1:
        return tx(s)
    return r"\begin{tabular}{@{}%s@{}}" % align + r"\\".join(tx(l) for l in lines) + r"\end{tabular}"


def title(ax, s: str) -> None:
    ax.set_title(stack(s, "c"), loc="center", fontsize=7.0, color=P["ink"], va="bottom", pad=4.0)


def grid(ax, axis: str = "y") -> None:
    ax.grid(True, axis=axis, color=P["grid"], lw=0.4, alpha=0.7)
    ax.set_axisbelow(True)


def zero(ax, axis: str = "x") -> None:
    (ax.axvline if axis == "x" else ax.axhline)(0, color=P["ink"], lw=0.5, zorder=1)


MIN_CLEARANCE_MM = 3.0


def panel_gaps(fig):
    """Clearance (mm) between every pair of registered panels that face each other.
    Panels are registered by label_panels as fig._panels = [(letter, [artists...])]."""
    panels = getattr(fig, "_panels", None)
    if not panels:
        return []
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    k = 25.4 / fig.dpi
    boxes = []
    for letter, arts in panels:
        bbs = [a.get_tightbbox(r) if hasattr(a, "get_tightbbox") else a.get_window_extent(r) for a in arts]
        bbs = [b for b in bbs if b is not None and b.width > 0]
        x0 = min(b.x0 for b in bbs); x1 = max(b.x1 for b in bbs)
        y0 = min(b.y0 for b in bbs); y1 = max(b.y1 for b in bbs)
        boxes.append((letter, x0 * k, x1 * k, y0 * k, y1 * k))
    out = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            hov = min(a[2], b[2]) - max(a[1], b[1])   # horizontal overlap (>0 means stacked vertically)
            vov = min(a[4], b[4]) - max(a[3], b[3])   # vertical overlap (>0 means side by side)
            if vov > 0 and hov <= 0:
                out.append((a[0], b[0], -hov))
            elif hov > 0 and vov <= 0:
                out.append((a[0], b[0], -vov))
            elif hov > 0 and vov > 0:
                out.append((a[0], b[0], -min(hov, vov)))
    return out


def legend_collisions(fig):
    """Report legends (inside axes) that cover plotted points or line vertices of the same axes."""
    import numpy as np
    from matplotlib.collections import PathCollection
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    msgs = []
    for ax in fig.axes:
        leg = ax.get_legend()
        if leg is None:
            continue
        bb = leg.get_window_extent(r)
        pts = []
        for c in ax.collections:
            if isinstance(c, PathCollection) and len(c.get_offsets()):
                pts.append(c.get_offset_transform().transform(c.get_offsets()))
        for ln in ax.lines:
            xy = ln.get_xydata()
            if len(xy) and ln.get_visible():
                # sample along the line so long segments are caught too
                xy = np.asarray(xy, float)
                if len(xy) >= 2:
                    t = np.linspace(0, 1, 25)[:, None]
                    xy = np.vstack([a + t * (b - a) for a, b in zip(xy[:-1], xy[1:])])
                pts.append(ln.get_transform().transform(xy))
        if not pts:
            continue
        P_ = np.vstack([p for p in pts if len(p)])
        inside = (P_[:, 0] > bb.x0) & (P_[:, 0] < bb.x1) & (P_[:, 1] > bb.y0) & (P_[:, 1] < bb.y1)
        if inside.any():
            t = ax.title.get_text().replace("\\", " ")[:40]
            msgs.append(f"legend covers {int(inside.sum())} plotted points/line samples in panel '{t}'")
    return msgs


def spec_audit(fig):
    """Nature artwork specification: text 5-7 pt (panel letters 8 pt bold), no coloured text,
    line weights 0.25-1 pt. Returns a list of problems."""
    import matplotlib.colors as mc
    from matplotlib.text import Text
    from matplotlib.lines import Line2D
    from matplotlib.collections import LineCollection
    ok_cols = {mc.to_hex(c) for c in (P["ink"], P["muted"], "white", "black")}
    probs = []
    letters = {id(t) for t in getattr(fig, "_letter_texts", [])}
    for t in fig.findobj(Text):
        if not t.get_visible() or not t.get_text().strip():
            continue
        size = t.get_fontsize()
        if id(t) in letters:
            if abs(size - 8) > 0.01:
                probs.append(f"panel letter at {size:.1f} pt")
            continue
        if size < 5 - 1e-6 or size > 7 + 1e-6:
            probs.append(f"text {size:.1f} pt: {t.get_text()[:40]!r}")
        if mc.to_hex(t.get_color()) not in ok_cols:
            probs.append(f"coloured text {mc.to_hex(t.get_color())}: {t.get_text()[:40]!r}")
    for ln in fig.findobj(Line2D):
        lw = ln.get_linewidth()
        if ln.get_visible() and ln.get_linestyle() not in ("None", "", " ") and lw > 0 and not (0.25 - 1e-6 <= lw <= 1.0 + 1e-6):
            probs.append(f"line {lw:.2f} pt")
    for lc in fig.findobj(LineCollection):
        for lw in set(np.atleast_1d(lc.get_linewidths())):
            if lw > 0 and not (0.25 - 1e-6 <= lw <= 1.0 + 1e-6):
                probs.append(f"line collection {lw:.2f} pt")
    return probs


def save(fig, out_base: Path) -> None:
    """Save on the fixed journal canvas (183 mm wide) so every figure prints at the same type size.
    Warns if any artist runs off the canvas."""
    out_base.parent.mkdir(parents=True, exist_ok=True)
    fig.canvas.draw()
    tb = fig.get_tightbbox(fig.canvas.get_renderer())  # inches
    W, H = fig.get_figwidth(), fig.get_figheight()
    over = {"left": -tb.x0, "right": tb.x1 - W, "bottom": -tb.y0, "top": tb.y1 - H}
    over = {k: round(v * 25.4, 2) for k, v in over.items() if v * 25.4 > 0.05}
    if over:
        print(f"  WARNING {out_base.name}: content outside canvas (mm): {over}")
    probs = spec_audit(fig)
    if probs:
        from collections import Counter
        for msg, k in Counter(probs).most_common(12):
            print(f"  SPEC {out_base.name}: {msg}" + (f"  (x{k})" if k > 1 else ""))
    for msg in legend_collisions(fig):
        print(f"  WARNING {out_base.name}: {msg}")
    gaps = panel_gaps(fig)
    if gaps:
        worst = min(gaps, key=lambda g: g[2])
        print(f"  {out_base.name}: min panel clearance {worst[2]:.1f} mm ({worst[0]}-{worst[1]})")
        for a_, b_, g in gaps:
            if g < MIN_CLEARANCE_MM:
                print(f"  WARNING {out_base.name}: panels {a_}/{b_} only {g:.1f} mm apart")
    for ext in (".pdf", ".svg"):
        fig.savefig(out_base.with_suffix(ext), facecolor="white")
    fig.savefig(out_base.with_suffix(".png"), dpi=600, facecolor="white")
    plt.close(fig)
