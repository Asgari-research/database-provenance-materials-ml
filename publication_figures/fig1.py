"""Figure 1: conceptual schematic (provenance -> what changes -> scientific outcome; validation ladder)."""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, Rectangle, Circle, Polygon, Arc, FancyArrowPatch
from matplotlib.lines import Line2D

from figstyle import P, LIGHT, MM, bf, sc, tx, it

W, H = 183.0, 118.0
YB = 7.0                     # canvas starts at y = YB (mm); drawing coordinates unchanged


def _box(ax, x, y, w, h, edge, fill, lw=0.7, r=1.6, z=1):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                facecolor=fill, edgecolor=edge, lw=lw, zorder=z))


def _arrow(ax, x0, y0, x1, y1, color=None, lw=0.8, ms=7, z=2):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=ms,
                                 color=color or P["grey"], lw=lw, shrinkA=0, shrinkB=0, zorder=z))


def mtext(ax, x, y, s, fontsize, lh=1.32, **kw):
    """Multi-line text with explicit line height (LaTeX ignores Matplotlib's linespacing)."""
    kw.pop("linespacing", None)
    lines = str(s).split("\n")
    step = fontsize * 0.3528 * lh          # pt -> mm
    y0 = y + step * (len(lines) - 1) / 2
    for i, line in enumerate(lines):
        ax.text(x, y0 - i * step, tx(line), fontsize=fontsize, **kw)


# ---------------------------------------------------------------- icons (centre cx, cy; size s mm)
def icon_database(ax, cx, cy, s, c):
    w, h, e = s * 0.78, s * 0.62, s * 0.22
    x0, y0 = cx - w / 2, cy - h / 2
    ax.add_patch(Rectangle((x0, y0), w, h, facecolor="white", edgecolor="none", zorder=3))
    for xx in (x0, x0 + w):
        ax.add_line(Line2D([xx, xx], [y0, y0 + h], color=c, lw=0.8, zorder=4))
    ax.add_patch(Arc((cx, y0), w, e, theta1=180, theta2=360, color=c, lw=0.8, zorder=4))
    ax.add_patch(Arc((cx, y0 + h / 2), w, e, theta1=180, theta2=360, color=c, lw=0.5, alpha=0.6, zorder=4))
    ax.add_patch(Ellipse((cx, y0 + h), w, e, facecolor="white", edgecolor=c, lw=0.8, zorder=5))


def icon_network(ax, cx, cy, s, c):
    pts = np.array([[0, .42], [-.42, .12], [.42, .12], [-.26, -.40], [.26, -.40]]) * s + [cx, cy]
    for i, j in [(0, 1), (0, 2), (1, 3), (2, 4), (0, 3), (0, 4), (3, 4)]:
        ax.add_line(Line2D(*zip(pts[i], pts[j]), color=c, lw=0.6, zorder=3))
    for p in pts:
        ax.add_patch(Circle(p, s * 0.09, facecolor="white", edgecolor=c, lw=0.7, zorder=4))


def icon_eye(ax, cx, cy, s, c):
    t = np.linspace(-1, 1, 60)
    up = np.c_[t * s * .5, s * .26 * (1 - t ** 2)] + [cx, cy]
    lo = np.c_[t * s * .5, -s * .26 * (1 - t ** 2)] + [cx, cy]
    ax.add_patch(Polygon(np.r_[up, lo[::-1]], closed=True, facecolor="white", edgecolor=c, lw=0.8, zorder=3))
    ax.add_patch(Circle((cx, cy), s * .16, facecolor="white", edgecolor=c, lw=0.8, zorder=4))
    ax.add_patch(Circle((cx, cy), s * .06, facecolor=c, edgecolor="none", zorder=5))


def icon_target(ax, cx, cy, s, c):
    for r in (.42, .25):
        ax.add_patch(Circle((cx, cy), s * r, facecolor="none", edgecolor=c, lw=0.7, zorder=3))
    ax.add_patch(Circle((cx, cy), s * .07, facecolor=c, edgecolor="none", zorder=4))
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        ax.add_line(Line2D([cx + dx * s * .30, cx + dx * s * .54], [cy + dy * s * .30, cy + dy * s * .54],
                           color=c, lw=0.7, zorder=3))


def _hexagon(cx, cy, r):
    a = np.deg2rad(np.arange(0, 360, 60))
    return np.c_[cx + r * np.cos(a), cy + r * np.sin(a)]


def icon_identity_hex(ax, cx, cy, s, c):
    r = s * 0.30
    ax.add_patch(Polygon(_hexagon(cx - r * .55, cy + r * .2, r), facecolor="white", edgecolor=c, lw=0.8, zorder=3))
    ax.add_patch(Polygon(_hexagon(cx + r * .55, cy - r * .2, r), facecolor="white", edgecolor=c, lw=0.8, zorder=4, alpha=.95))
    ax.text(cx + r * .55, cy - r * .2, bf("?"), ha="center", va="center", fontsize=6.0, color=P["ink"], zorder=5)


def icon_prediction(ax, cx, cy, s, c):
    xs = np.linspace(-.42, .42, 5) * s
    ys = xs * .55 + np.array([-.05, .07, -.06, .05, -.02]) * s
    ax.add_line(Line2D(cx + xs * 1.08, cy + xs * 1.08 * .55, color=c, lw=0.6, alpha=.55, zorder=3))
    for x, y in zip(xs, ys):
        ax.add_patch(Circle((cx + x, cy + y), s * .07, facecolor="white", edgecolor=c, lw=0.7, zorder=4))


def icon_ranking(ax, cx, cy, s, c):
    for k, L in enumerate([.90, .68, .48, .28]):
        y = cy + s * (.30 - k * .20)
        ax.add_patch(FancyBboxPatch((cx - s * .45, y - 0.27), L * s, 0.54, boxstyle="round,pad=0,rounding_size=0.27",
                                    facecolor=c, edgecolor="none", lw=0, zorder=3))


def icon_funnel(ax, cx, cy, s, c):
    pts = np.array([[-.48, .38], [.48, .38], [.10, -.05], [.10, -.42], [-.10, -.42], [-.10, -.05]]) * s + [cx, cy]
    ax.add_patch(Polygon(pts, closed=True, facecolor="white", edgecolor=c, lw=0.8, zorder=3))


def icon_identity_circles(ax, cx, cy, s, c):
    r = s * .26
    for dx in (-.6, .6):
        ax.add_patch(Circle((cx + dx * r, cy), r, facecolor=c, alpha=.16, edgecolor="none", zorder=3))
        ax.add_patch(Circle((cx + dx * r, cy), r, facecolor="none", edgecolor=c, lw=0.8, zorder=4))


# ---------------------------------------------------------------- figure
def figure1(out_base):
    fig = plt.figure(figsize=(W * MM, (H - YB) * MM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(YB, H); ax.set_aspect("equal"); ax.axis("off")

    # Column frame (shared by headers and content)
    LX0, LX1 = 4.0, 40.0             # provenance column
    MX0, MX1 = 46.0, 130.0           # what changes
    RX0, RX1 = 136.0, 179.0          # outcomes
    TOP, BOT = 103.0, 67.0           # row a content band

    hdr_y = 108.6
    ax.text(0.5, 115.0, bf("a"), fontsize=8, va="top", ha="left")
    for x, s in [((LX0 + LX1) / 2, "Data-generating provenance"), ((MX0 + MX1) / 2, "What changes?"),
                 ((RX0 + RX1) / 2, "Scientific outcome")]:
        ax.text(x, hdr_y, sc(s), fontsize=7.0, color=P["muted"], va="center", ha="center")

    # -- provenance box
    _box(ax, LX0, BOT, LX1 - LX0, TOP - BOT, P["blue"], LIGHT["blue"], lw=0.8)
    cxm = (LX0 + LX1) / 2
    icon_database(ax, cxm - 8.9, 94.6, 9.0, P["blue"])
    icon_database(ax, cxm + 8.9, 94.6, 9.0, P["teal"])
    ax.text(cxm - 8.9, 86.8, bf("Database A"), ha="center", va="center", fontsize=6.0, color=P["ink"])
    ax.text(cxm + 8.9, 86.8, bf("Database B"), ha="center", va="center", fontsize=6.0, color=P["ink"])
    ax.add_line(Line2D([LX0 + 4, LX1 - 4], [81.6, 81.6], color=P["grid"], lw=0.5))
    mtext(ax, cxm, 74.0, "different structures,\nschemas, protocols\nand target definitions", 6.3,
          ha="center", va="center", color=P["ink"])

    # -- what changes: 2 x 2 tiles
    gap = 2.4
    tw = (MX1 - MX0 - gap) / 2
    th = (TOP - BOT - gap) / 2
    tiles = [
        ("Representation", "descriptors\nand schema", "blue", icon_network),
        ("Information scope", "features available\nat deployment", "magenta", icon_eye),
        ("Target / protocol", "target definition\nand calculation", "amber", icon_target),
        ("Identity", "is it the same\nmaterial?", "teal", icon_identity_hex),
    ]
    for k, (head, sub, col, icon) in enumerate(tiles):
        r, cidx = divmod(k, 2)
        x = MX0 + cidx * (tw + gap)
        y = TOP - (r + 1) * th - r * gap
        _box(ax, x, y, tw, th, P[col], LIGHT[col], lw=0.8)
        icon(ax, x + 7.0, y + th / 2, 7.8, P[col])
        ax.text(x + 13.2, y + th / 2 + 4.0, bf(head), ha="left", va="center", fontsize=7.0, color=P["ink"])
        mtext(ax, x + 13.2, y + th / 2 - 2.8, sub, 6.0, ha="left", va="center", color=P["ink"])

    # -- outcomes box
    _box(ax, RX0, BOT, RX1 - RX0, TOP - BOT, P["muted"], "white", lw=0.6)
    outs = [
        ("Prediction", "numerical error,\ncalibration", "blue", icon_prediction),
        ("Ranking", "global ordering", "teal", icon_ranking),
        ("Screening", "elite selection,\nregret", "amber", icon_funnel),
        ("Identity", "material\nequivalence", "magenta", icon_identity_circles),
    ]
    cw, ch = (RX1 - RX0) / 2, (TOP - BOT) / 2
    for k, (head, sub, col, icon) in enumerate(outs):
        r, cidx = divmod(k, 2)
        cx = RX0 + cw * (cidx + .5)
        cyc = TOP - ch * (r + .5)
        icon(ax, cx, cyc + 5.4, 7.4, P[col])
        ax.text(cx, cyc - 0.9, bf(head), ha="center", va="center", fontsize=7.0, color=P["ink"])
        mtext(ax, cx, cyc - 6.2, sub, 5.6, ha="center", va="center", color=P["ink"])
    ax.add_line(Line2D([RX0 + 3, RX1 - 3], [(TOP + BOT) / 2] * 2, color=P["grid"], lw=0.5))
    ax.add_line(Line2D([(RX0 + RX1) / 2] * 2, [BOT + 3, TOP - 3], color=P["grid"], lw=0.5))

    # -- flow arrows
    ymid = (TOP + BOT) / 2
    _arrow(ax, LX1 + 1.0, ymid, MX0 - 1.0, ymid, lw=0.9, ms=8)
    _arrow(ax, MX1 + 1.0, ymid, RX0 - 1.0, ymid, lw=0.9, ms=8)

    # -- key message
    _box(ax, LX0, 55.0, RX1 - LX0, 8.6, P["blue"], LIGHT["blue"], lw=0.6, r=1.2)
    ax.text((LX0 + RX1) / 2, 61.0, tx("A provenance change can alter different scientific decisions through different mechanisms."),
            ha="center", va="center", fontsize=7.0)
    ax.text((LX0 + RX1) / 2, 57.3,
            bf("Distinct validation outcomes"),
            ha="center", va="center", fontsize=7.0, color=P["ink"])

    # ---------------------------------------------------------------- b: validation ladder
    ax.text(0.5, 50.0, bf("b"), fontsize=8, va="top", ha="left")
    ax.text((LX0 + RX1) / 2, 46.4, sc("Validate the decision under increasingly realistic deployment"),
            fontsize=7.0, color=P["muted"], va="center", ha="center")
    steps = [
        ("Internal", "random split", "grey"),
        ("Unseen task", "leave task family out", "blue"),
        ("Unseen provenance", "leave database pair out", "amber"),
        ("Unseen domain", "leave domain family out", "magenta"),
        ("Frozen external", "OQMD and AFLOW-2", "teal"),
    ]
    xs = np.linspace(LX0 + 13, RX1 - 13, len(steps))
    yl = 38.5
    # realism wedge: a thin band that widens towards external testing
    wedge = Polygon([[xs[0], yl - .35], [xs[-1], yl - 1.9], [xs[-1], yl + 1.9], [xs[0], yl + .35]],
                    closed=True, facecolor="#E6EAF0", edgecolor="none", zorder=1)
    ax.add_patch(wedge)
    for i in range(len(steps) - 1):
        _arrow(ax, xs[i] + 3.2, yl, xs[i + 1] - 3.2, yl, color=P["muted"], lw=0.6, ms=6)
    for k, (x, (head, sub, col)) in enumerate(zip(xs, steps)):
        filled = k > 0
        ax.add_patch(Circle((x, yl), 2.5, facecolor=P[col] if filled else "white", edgecolor=P[col],
                            lw=0.9, zorder=4, alpha=1.0))
        ax.text(x, yl, tx(str(k + 1)) if False else "", ha="center", va="center")
        ax.text(x, yl - 5.4, bf(head), ha="center", va="center", fontsize=7.0, color=P["ink"])
        ax.text(x, yl - 9.0, tx(sub), ha="center", va="center", fontsize=5.9, color=P["ink"])
    ax.text(xs[-1] + 3.6, yl + 3.6, it("more realistic"), ha="right", va="bottom", fontsize=5.6, color=P["muted"])
    ax.text(xs[0] - 3.6, yl + 3.6, it("optimistic"), ha="left", va="bottom", fontsize=5.6, color=P["muted"])

    # -- diagnose, validate, act
    by0, bh = 9.0, 15.0
    bx0, bx1 = LX0, RX1
    _box(ax, bx0, by0, bx1 - bx0, bh, P["grid"], "#FAFBFC", lw=0.6, r=1.4)
    dva = [("1", "Diagnose", "provenance and representation", "blue"),
           ("2", "Validate", "the decision metric", "teal"),
           ("3", "Act", "harmonise, adapt, localise or defer", "amber")]
    cxs = np.linspace(bx0 + (bx1 - bx0) / 6, bx1 - (bx1 - bx0) / 6, 3)
    cy = by0 + 10.6
    for k, (x, (n, head, sub, col)) in enumerate(zip(cxs, dva)):
        ax.add_patch(Circle((x, cy), 2.5, facecolor="white", edgecolor=P[col], lw=0.9, zorder=4))
        ax.text(x, cy, bf(n), ha="center", va="center", fontsize=6.6, color=P["ink"], zorder=5)
        ax.text(x, cy - 5.0, bf(head), ha="center", va="center", fontsize=7.0, color=P["ink"])
        ax.text(x, cy - 8.3, tx(sub), ha="center", va="center", fontsize=5.9, color=P["ink"])
        if k < 2:
            _arrow(ax, x + 3.4, cy, cxs[k + 1] - 3.4, cy, color=P["muted"], lw=0.6, ms=6)
    fig._letter_texts = [t for t in ax.texts if t.get_text() in (bf("a"), bf("b"))]
    from figstyle import save
    save(fig, out_base)
    return fig
