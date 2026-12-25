"""The two hand pictures in the guide, drawn from the solved hand poses (hand_poses.json) and the real CAD.

renders/v22_measure_your_hand.png  how to measure, and how the hand lies on the game
renders/v22_hand_fit.png           how high the wrist sits at every size, for hands of 160 to 200 mm
"""
from __future__ import annotations

import json
from functools import lru_cache
from multiprocessing import get_context
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patheffects as effects
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon as Patch

import build
import hand_model as hm
from build import P

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "hand_poses.json").read_text(encoding="utf-8"))
FIT = json.loads((ROOT / "hand_fit.json").read_text(encoding="utf-8"))
HANDS, BARS, ANGLES = DATA["hands_mm"], np.array(DATA["bars_mm"]), np.array(DATA["angles"])
SIZES = {n: r for r, n in sorted((r, n) for n, r in FIT["reach_mm"].items())}                       # S, M, L, XL
LONGEST = dict(zip(P["size_names"], P["longest_hand_mm"]))                                          # the longest hand each size is made for
STEPS = dict(zip(SIZES, ("#84b9f3", "#519ced", "#2370cd", "#0f4a96")))                             # one hue, light to dark: near to far
INK, INK2, GRID, TABLE, LOW = "#191919", "#5c5c5c", "#e6e6e2", "#efece4", "#e7f2ec"
SKIN, SLEEVE, FRAME, SLED, GRIP, KEY = "#dba783", "#8a97a3", "#2f7a77", "#56707a", "#d39a45", "#ecc27e"
FROM_RIGHT = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float)                                     # rows: screen right, screen up, toward the reader
FROM_ABOVE = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]], float)


# ---------------------------------------------------------------- drawing solids
def rgb(colour):
    return np.array([int(colour[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])


def picture(parts, view, box, scale=3.2):
    """Parallel projection with hidden surfaces removed. parts: (points, triangles, colour, smooth); box: left, right, bottom, top in mm."""
    s = 2.0 * scale                                                                                 # drawn at twice the size, then averaged
    w, h = int((box[1] - box[0]) * s) // 2 * 2, int((box[3] - box[2]) * s) // 2 * 2
    light = np.array([-0.35, 0.72, 0.60]) / np.linalg.norm([-0.35, 0.72, 0.60])
    where, depth, paint = [], [], []
    for V, F, colour, smooth in parts:
        q = np.asarray(V, float) @ view.T
        tri = q[F]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        if smooth:
            vn = np.zeros_like(q)
            for k in range(3):
                np.add.at(vn, F[:, k], n)
            normal = vn[F]
        else:
            normal = np.repeat(n[:, None], 3, axis=1)
        seen = n[:, 2] > 0                                                                          # closed solids: only faces turned to the reader
        tri, normal = tri[seen], normal[seen]
        side = np.linalg.norm(np.roll(tri, -1, axis=1) - tri, axis=2)
        turn = (side.argmin(1)[:, None] + np.arange(3)) % 3                                         # shortest side first
        tri, normal = (np.take_along_axis(a, turn[..., None], 1) for a in (tri, normal))
        steps = lambda d: np.ceil(1.15 ** np.ceil(np.log(np.maximum(1.1 * s * d, 1.0)) / np.log(1.15))).astype(int)
        nu, nv = steps(side.min(1)), steps(side.max(1))
        for a, b in np.unique(np.stack([nu, nv], 1), axis=0):
            pick = (nu == a) & (nv == b)
            u, v = (g.reshape(-1) for g in np.meshgrid(np.linspace(0, 1, a + 1), np.linspace(0, 1, b + 1)))
            mix = np.stack([(1 - v) * (1 - u), (1 - v) * u, v], 1)
            p, m = (np.einsum("kc,tcd->tkd", mix, x[pick]).reshape(-1, 3) for x in (tri, normal))
            ix, iy = np.floor((p[:, 0] - box[0]) * s).astype(int), np.floor((box[3] - p[:, 1]) * s).astype(int)
            on = (ix >= 0) & (ix < w) & (iy >= 0) & (iy < h)
            m = m[on] / np.maximum(np.linalg.norm(m[on], axis=1), 1e-12)[:, None]
            shade = 0.60 + 0.42 * np.maximum(0.0, m @ light)
            where.append(iy[on] * w + ix[on]); depth.append(p[on, 2]); paint.append(np.clip(rgb(colour) * shade[:, None], 0, 1))
    where, depth, paint = np.concatenate(where), np.concatenate(depth), np.concatenate(paint)
    order = np.argsort(depth, kind="stable")                                                        # nearest one written last
    image, z = np.ones((h * w, 4)), np.full(h * w, -1e3)
    image[:, 3] = 0.0
    image[where[order], :3], image[where[order], 3], z[where[order]] = paint[order], 1.0, depth[order]
    image, z = image.reshape(h, w, 4), z.reshape(h, w)
    edge = np.zeros((h, w), bool)                                                                   # thin outline where the depth jumps
    for d in (1, 2):
        edge[d:] |= abs(z[d:] - z[:-d]) > 2.5
        edge[:, d:] |= abs(z[:, d:] - z[:, :-d]) > 2.5
    image[edge & (image[..., 3] > 0), :3] *= 0.55
    a = image[..., 3:]
    small = np.concatenate([image[..., :3] * a, a], -1).reshape(h // 2, 2, w // 2, 2, 4).mean((1, 3))
    small[..., :3] /= np.maximum(small[..., 3:], 1e-9)
    return np.clip(small, 0, 1)


def show(ax, parts, view, box):
    ax.imshow(picture(parts, view, box), extent=box, interpolation="antialiased", zorder=3)
    ax.set_xlim(box[0], box[1])
    ax.set_ylim(box[2], box[3])
    ax.set_aspect("equal")
    ax.axis("off")


# ---------------------------------------------------------------- the scene, seen by the player: right, forward from the wrist edge, up
def hand(length, bar):
    """The posed hand as the viewer draws it: skin and sleeve."""
    i, h = HANDS.index(length), hm.Hand(length)
    h.VH[:, :3] = hm.with_belly(h.V, h.k)
    k = min(int((bar - BARS[0]) / (BARS[1] - BARS[0])), len(BARS) - 2)
    f = (bar - BARS[k]) / (BARS[1] - BARS[0])
    X = h.skin(ANGLES[i][k:k + 2])[0]
    X, cut = X[0] * (1 - f) + X[1] * f, len(h.F) - hm.SLEEVE
    X[:, 2] = np.maximum(X[:, 2], 0.0)                                                              # the arm rests on the table
    return [(X, h.F[:cut], SKIN, True), (X, h.F[cut:], SLEEVE, True)]


@lru_cache(None)
def solids():
    a, b = build.build_frame_halves()
    return a + b, build.build_grip(), build.build_lock_key(), build.build_sled()


def game(reach, open_side=True):
    """One player's end at a reach setting; the side toward the reader is cut away so the slope and the bar can be seen."""
    frame, grip, key, sled = solids()
    posed = [(frame, FRAME), (build.pose_grip_for_reach(grip, int(reach), +1), GRIP), (build.pose_key_for_reach(key, int(reach), +1), KEY), (sled, SLED)]
    out = []
    for m, colour in posed:
        m = m.rotate([0.0, 0.0, 180.0]).translate([0.0, P["palm_rear_y_mm"], 0.0])
        if open_side:
            m = m ^ build.box(-200.0, P["crimp_width_mm"] / 2.0 + 1.0, -50.0, 400.0, -10.0, 60.0)
        q = m.to_mesh()
        out.append((np.array(q.vert_properties)[:, :3], np.array(q.tri_verts).astype(int), colour, False))
    return out


def wrist(length, size):
    row = next(r for r in FIT["hands"] if r["hand_length_mm"] == length)
    return row[size]["wrist_above_table_mm"]["start"]


def inches(mm):
    e = round(mm / 25.4 * 8)
    return f"{e // 8}{['', '⅛', '¼', '⅜', '½', '⅝', '¾', '⅞'][e % 8]} in"


def label(ax, text, at, to, ha="center"):
    ax.annotate(text, xy=to, xytext=at, ha=ha, va="center", fontsize=11, color=INK, zorder=6, linespacing=1.35,
                arrowprops=dict(arrowstyle="-", color=INK, lw=1.1, shrinkA=3, shrinkB=0, path_effects=[effects.withStroke(linewidth=3.2, foreground="white")]))
    ax.plot(*to, "o", ms=6, color=INK, mec="white", mew=1.1, zorder=7)


def table(ax, box):
    ax.axhspan(box[2], 0.0, color=TABLE, zorder=1)
    ax.axhline(0.0, color=INK2, lw=1.0, zorder=2)


# ---------------------------------------------------------------- figure 1
def measure_figure():
    fig = plt.figure(figsize=(14.6, 5.7), facecolor="white")
    ax = fig.add_axes([0.012, 0.03, 0.235, 0.86])
    q = np.array([[float(v) for v in p.split()] for p in DATA["outline"][1:-1].split("L")]) * [1, -1]
    ax.add_patch(Patch(q, facecolor=SKIN, edgecolor=INK, lw=1.4))
    ax.plot([-26, 26], [0, 0], color=INK, lw=2.4)
    for y, x in ((100.0, 0.0), (0.0, -26.0)):
        ax.plot([-52, x], [y, y], color=INK2, lw=0.9, ls=(0, (4, 3)))
    ax.annotate("", xy=(-48, 100), xytext=(-48, 0), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.8, shrinkA=0, shrinkB=0))
    ax.text(-52, 50, "hand length", rotation=90, ha="right", va="center", fontsize=13, color=INK, fontweight="bold")
    ax.text(28, 0, "wrist crease\nnearest the palm", ha="left", va="center", fontsize=10.5, color=INK2)
    ax.set(xlim=(-64, 66), ylim=(-22, 106), aspect="equal")
    ax.axis("off")

    reach, length = SIZES["XL"], LONGEST["XL"]
    ax, box = fig.add_axes([0.268, 0.03, 0.440, 0.86]), (-190.0, 142.0, -44.0, 126.0)
    show(ax, hand(length, reach) + game(reach), FROM_RIGHT, box)
    table(ax, box)
    label(ax, "forearm on the table", (-142, 98), (-138, 12))
    label(ax, "wrist about\n2 cm up", (-77, 98), (-62, 21))
    label(ax, "palm against the block", (0, 119), (9, 32))
    label(ax, "four fingertips press on\nthe far side of the bar", (100, 106), (reach + 1.0, 33))
    ax.annotate("", xy=(0, -14), xytext=(reach, -14), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.6, shrinkA=0, shrinkB=0), zorder=6)
    for x in (0.0, reach):
        ax.plot([x, x], [-18, 26 if x else 0], color=INK2, lw=0.9, ls=(0, (4, 3)), zorder=6)
    ax.text(reach / 2, -20, f"reach: S {SIZES['S']:.0f}, M {SIZES['M']:.0f}, L {SIZES['L']:.0f}, XL {SIZES['XL']:.0f} mm", ha="center", va="top", fontsize=11, color=INK, fontweight="bold", zorder=6)

    ax, box = fig.add_axes([0.722, 0.03, 0.27, 0.86]), (-124.0, 124.0, -108.0, 154.0)
    show(ax, hand(length, reach) + game(reach, open_side=False), FROM_ABOVE, box)
    label(ax, "thumb on the wrist\nside of its wing", (-74, -72), (-92, -5))
    for x, title in ((0.13, "1. Measure"), (0.485, "2. Lay the arm down (side view, game cut open)"), (0.857, "3. Thumb on the wing (from above)")):
        fig.text(x, 0.945, title, ha="center", va="center", fontsize=14.5, color=INK, fontweight="bold")
    fig.savefig(ROOT / "renders" / "v22_measure_your_hand.png", dpi=150, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- figure 2
def fit_figure():
    fig = plt.figure(figsize=(14.6, 9.4), facecolor="white")
    own, shortest = [r[r["own_size"]]["wrist_above_table_mm"]["start"] for r in FIT["hands"]], min(FIT["pull_to_the_wall_mm"].values())
    fig.text(0.055, 0.962, "At its own size, every hand starts about 2 cm up", fontsize=18, fontweight="bold", color=INK, va="center")
    fig.text(0.055, 0.926, "Gap under the wrist when the game starts. Thick lines: the hands each size is made for. "
             f"Hollow points: the fingers slip before the bar is dragged out {shortest:.0f} mm, the shortest pull.", fontsize=12, color=INK2, va="center")
    ax = fig.add_axes([0.055, 0.445, 0.872, 0.40])
    ax.axhspan(min(own), max(own), color=LOW, zorder=0)
    x = np.array([r["hand_length_mm"] for r in FIT["hands"]])
    first = x[0]
    for size, colour in STEPS.items():
        y, ok = (np.array([f(r[size]) for r in FIT["hands"]]) for f in (lambda c: c["wrist_above_table_mm"]["start"], lambda c: c["holds_until_dragged_out_mm"] >= shortest))
        ax.plot(x, y, color=colour, lw=1.6, zorder=3)
        for good, face in ((True, colour), (False, "white")):
            ax.plot(x[ok == good], y[ok == good], "o", ms=6, mfc=face, mec=colour, mew=1.6, zorder=4)
        mine = (x >= first) & (x <= LONGEST[size])
        ax.plot(x[mine], y[mine], color=colour, lw=6.5, solid_capstyle="round", zorder=5)
        ax.text(0.5 * (first + LONGEST[size]), 39.6, size, ha="center", va="center", fontsize=15, fontweight="bold", color=INK)
        ax.text(200.7, y[-1], f"{size}  {SIZES[size]:.0f} mm", va="center", fontsize=12.5, color=INK, fontweight="bold")
        first = LONGEST[size]
        if first < x[-1]:
            ax.plot([first, first], [0, 41.5], color=INK2, lw=0.9, ls=(0, (4, 3)), zorder=2)
    ticks = np.arange(160, 201, 10)
    ax.set(xlim=(159, 201), ylim=(-0.5, 41.5), xticks=ticks, yticks=range(0, 41, 10))
    ax.set_xticklabels([f"{t} mm\n{inches(t)}" for t in ticks], fontsize=11, color=INK2)
    ax.set_yticklabels([f"{t} mm" for t in range(0, 41, 10)], fontsize=11, color=INK2)
    ax.grid(axis="y", color=GRID, lw=1.0, zorder=1)
    ax.tick_params(length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    fig.text(0.491, 0.372, "Hand length, wrist crease to middle fingertip", ha="center", fontsize=12, color=INK2, va="center")

    fig.text(0.055, 0.318, "Four hands, each at its own size", fontsize=14.5, fontweight="bold", color=INK, va="center")
    for k, size in enumerate(SIZES):
        length = LONGEST[size]
        ax, box = fig.add_axes([0.013 + 0.2455 * k, 0.07, 0.2375, 0.21]), (-190.0, 128.0, -14.0, 102.0)
        show(ax, hand(length, SIZES[size]) + game(SIZES[size]), FROM_RIGHT, box)
        table(ax, box)
        ax.text(-31, -34, f"{size}, {length:.0f} mm hand", ha="center", va="center", fontsize=13, color=INK, fontweight="bold")
        ax.text(-31, -52, f"wrist {wrist(length, size):.0f} mm up", ha="center", va="center", fontsize=12, color=INK2)
    fig.savefig(ROOT / "renders" / "v22_hand_fit.png", dpi=150, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    jobs = [get_context("fork").Process(target=f) for f in (measure_figure, fit_figure)]
    for j in jobs:
        j.start()
    for j in jobs:
        j.join()
        assert j.exitcode == 0
    print("Wrote renders/v22_measure_your_hand.png and renders/v22_hand_fit.png")
