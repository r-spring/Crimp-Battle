"""Draw orthographic cross-sections of Crimp Battle v22 (bolt-together), including the M5 hardware."""
from __future__ import annotations

import functools
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import shapely
import trimesh
from matplotlib.patches import PathPatch
from matplotlib.path import Path as Outline

ROOT = Path(__file__).resolve().parents[1]
RENDERS = ROOT / "renders"
RENDERS.mkdir(parents=True, exist_ok=True)
P = json.loads((ROOT / "model.json").read_text(encoding="utf-8"))["parameters"]
INK, MUTED = "#173b3e", "#566d6b"


def load_asm(name: str, folder: str = "assembly") -> trimesh.Trimesh:
    return trimesh.load_mesh(ROOT / folder / f"{name}.stl", process=True)


PARTS = [
    ("Frame half A", load_asm("frame_half_a"), "#1f5e5d"),
    ("Frame half B (same part)", load_asm("frame_half_b"), "#2f8581"),
    ("Sled", load_asm("monolithic_sled"), "#4a5f66"),
    ("Grip A", load_asm("captive_grip_a"), "#c88830"),
    ("Grip B", load_asm("captive_grip_b"), "#3a73b8"),
    ("Lock key A", load_asm("reach_lock_key_a"), "#8f5a0a"),
    ("Lock key B", load_asm("reach_lock_key_b"), "#1f4f86"),
]
HARDWARE = [("M5 bolts, washers, nuts", load_asm(f"m5_{kind}_{i}", "hardware"), "#22282c") for kind in ("screw", "washer", "nutwasher", "nut") for i in (1, 2)]


def section(ax, origin, normal, axes, title, xlabel, ylabel, xlim, ylim, skip=()):
    """Cut every part with a plane and draw the cut faces. `axes` picks the coordinates that run right and up."""
    ax.set_facecolor("#fbfcf9")
    for z, (label, mesh, color) in enumerate(PARTS + HARDWARE):
        cut = None if label in skip else mesh.section(plane_origin=origin, plane_normal=normal)
        if cut is None:
            continue
        loops = [shapely.Polygon(q[:, axes]).buffer(0) for q in cut.discrete if len(q) > 3]
        area = functools.reduce(lambda a, b: a.symmetric_difference(b), loops)            # a loop inside a loop is a hole
        for poly in getattr(area, "geoms", [area]):
            if poly.is_empty or poly.area < 0.05:
                continue
            poly = shapely.geometry.polygon.orient(poly)
            rings = [np.asarray(r.coords) for r in (poly.exterior, *poly.interiors)]
            codes = [c for r in rings for c in [Outline.MOVETO] + [Outline.LINETO] * (len(r) - 2) + [Outline.CLOSEPOLY]]
            face = matplotlib.colors.to_rgba(color, 0.34 if mesh is not None and label.startswith("M5") else 0.16)
            ax.add_patch(PathPatch(Outline(np.concatenate(rings), codes), facecolor=face, edgecolor=color, lw=1.2, zorder=3 + 0.1 * z))
    ax.set(aspect="equal", xlim=xlim, ylim=ylim)
    ax.grid(True, color="#e3e8e2", lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=7.5, colors=MUTED, length=2)
    for s in ax.spines.values():
        s.set_color("#c5cfc8")
    ax.set_title(title, fontsize=9.6, fontweight="bold", color=INK, loc="left")
    ax.set_xlabel(xlabel, fontsize=8, color=MUTED)
    ax.set_ylabel(ylabel, fontsize=8, color=MUTED)


def note(ax, text, xy, at, **kw):
    ax.annotate(text, xy, at, fontsize=7.8, color=INK, ha=kw.pop("ha", "center"), va="center", zorder=20,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8, shrinkA=1, shrinkB=0), **kw)


def main():
    bolt_x, tilt = P["bolt_x_mm"][0], math.radians(P["bolt_tilt_deg"])
    fig = plt.figure(figsize=(16.0, 13.6), dpi=150)
    grid = fig.add_gridspec(4, 6, height_ratios=[2.7, 2.35, 1.75, 2.5], hspace=0.42, wspace=0.42, left=0.045, right=0.985, top=0.93, bottom=0.075)

    ax = fig.add_subplot(grid[0, :3])
    section(ax, [bolt_x, 0, 0], [1, 0, 0], [1, 2], f"Along the hidden bolt in the side rail, X = {bolt_x:.2f} mm", "Y, pull axis (mm)", "Z (mm)", (-36, 68), (-17, 27))
    along = lambda y, z: (y * math.cos(tilt) + z * math.sin(tilt), P["bolt_z_mm"] - y * math.sin(tilt) + z * math.cos(tilt))
    r, y0 = P["bolt_hex_key_mm"] / 2.0, P["bolt_head_seat_y_mm"] + P["washer_t_mm"] + P["bolt_head_h_mm"] - P["bolt_hex_depth_mm"]
    key = np.array([along(*q) for q in [(y0, -r), (y0, r), (y0 + 25, r), (y0 + 25, -40), (y0 + 25 - 2 * r, -40), (y0 + 25 - 2 * r, -r), (y0, -r)]])
    ax.plot(*key.T, color="#8a4b00", lw=1.2, ls=(0, (4, 2)), zorder=15)
    note(ax, "M5×30 Allen bolt", along(13.5, 3.0), (19, 23.5))
    note(ax, "washer", along(10.5, 4.0), (5, 23.5))
    note(ax, "washer", along(-10.5, 4.0), (-8, 23.5))
    note(ax, "nyloc nut", along(-13.5, 4.0), (-21, 23.5))
    note(ax, "4 mm Allen key from below,\nswings over 100°", along(y0 + 25 - r, -14), (54, -11))

    ax = fig.add_subplot(grid[1, :3])
    section(ax, [0, 0, 6.5], [0, 0, 1], [1, 0], "Same rail from above, cut at Z = 6.5 mm", "Y, pull axis (mm)", "X (mm)", (-36, 68), (39, 65))
    note(ax, "sled", (-28, 43.0), (-28, 43.0))
    note(ax, "joint", (0, 60.6), (-7, 63.2))
    note(ax, "outside of the game: straight, nothing sticks out", (31, 61.0), (31, 63.0))

    ax = fig.add_subplot(grid[0:2, 3:])
    section(ax, [0, 0, 2.0], [0, 0, 1], [1, 0], "Whole frame from above, cut at Z = 2 mm: two identical halves, one turned 180°", "Y, pull axis (mm)", "X (mm)", (-141, 141), (-99, 99))
    note(ax, "tongue in its socket", (4, 22), (32, 30))
    note(ax, "tongue in its socket", (-4, -22), (-32, -30))
    note(ax, "trough for bolt and Allen key", (45, 51), (52, 76))
    note(ax, "trough for bolt and Allen key", (-45, -51), (-52, -76))
    note(ax, "thumb wing", (118, 84), (76, 90))

    for i, (y, title, notes) in enumerate([
        (14.0, "Across, Y = +14 mm: bolt head on the right, nut on the left", [("bolt head", (55, 7.5), (52, 27)), ("nut", (-55, 10.5), (-52, 27))]),
        (-4.0, "Across, Y = −4 mm: half B's tongues in half A's sockets", [("tongue", (38, 2), (24, -7)), ("tongue", (-22, 2), (-36, -7)), ("raised arrow", (49, 21.8), (49, 27.5))]),
        (43.0, "Across, Y = +43 mm: hollow for the long arm of the key", [("45° roof, prints without support", (51, 9), (22, -7))]),
    ]):
        ax = fig.add_subplot(grid[2, 2 * i:2 * i + 2])
        section(ax, [0, y, 0], [0, 1, 0], [0, 2], title, "X (mm)", "Z (mm)", (-66, 66), (-10, 31), skip=("Lock key A",))
        for text, xy, at in notes:
            note(ax, text, xy, at)

    ax = fig.add_subplot(grid[3, :])
    section(ax, [8.5, 0, 0], [1, 0, 0], [1, 2], "Along the pull, X = +8.5 mm, both players at L: nothing in the way, the nose of each grip runs 36.8 mm to the rear wall", "Y, pull axis (mm)", "Z (mm)", (-141, 141), (-4, 45))
    note(ax, "rear wall", (115.8, 24), (101, 38))
    note(ax, "rear wall", (-115.8, 24), (-101, 38))

    handles = [plt.Line2D([], [], color=c, lw=6, alpha=0.75, label=n) for n, _, c in [*PARTS, HARDWARE[0]]] + [plt.Line2D([], [], color="#8a4b00", lw=1.2, ls=(0, (4, 2)), label="4 mm Allen key")]
    fig.legend(handles=handles, loc="lower center", ncol=9, fontsize=8.4, frameon=False, labelcolor=INK)
    fig.suptitle("Crimp Battle v22: cross-sections from the CAD", fontsize=14, fontweight="bold", color=INK, x=0.045, ha="left", y=0.975)
    fig.savefig(RENDERS / "v22_cross_sections.png", dpi=150)
    plt.close(fig)
    print("Wrote v22/renders/v22_cross_sections.png")


if __name__ == "__main__":
    main()
