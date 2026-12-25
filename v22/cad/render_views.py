"""Generate orthographic cross-sections of Crimp Battle v22 (bolt-together), including the M6 hardware."""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
RENDERS = ROOT / "renders"
RENDERS.mkdir(parents=True, exist_ok=True)


def load_asm(name: str, folder: str = "assembly") -> trimesh.Trimesh:
    return trimesh.load_mesh(ROOT / folder / f"{name}.stl", process=True)


def plot_section(ax, parts, origin, normal, u_axis, v_axis, title, xlabel, ylabel, xlim, ylim):
    ax.set_facecolor("#f8faf6")
    for label, mesh, color, lw in parts:
        sl = mesh.section(plane_origin=origin, plane_normal=normal)
        if sl is None:
            continue
        first = True
        for pts in sl.discrete:
            u = pts @ np.asarray(u_axis)
            v = pts @ np.asarray(v_axis)
            ax.plot(u, v, color=color, lw=lw, label=label if first else None)
            ax.fill(u, v, color=color, alpha=0.14)
            first = False
    ax.set_aspect("equal")
    ax.grid(True, color="#dce3dc", lw=0.6)
    ax.set_title(title, fontsize=9.8, fontweight="bold", color="#173b3e")
    ax.set_xlabel(xlabel, fontsize=8.5)
    ax.set_ylabel(ylabel, fontsize=8.5)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.0), ncol=4, fontsize=7.2, framealpha=0.92, borderaxespad=5.0)


def main():
    parts = [
        ("Frame Half A", load_asm("frame_half_a"), "#1f5e5d", 1.4),
        ("Frame Half B (same part)", load_asm("frame_half_b"), "#2f8581", 1.4),
        ("Captured Sled", load_asm("monolithic_sled"), "#4a5f66", 1.4),
        ("Grip A", load_asm("captive_grip_a"), "#c88830", 1.4),
        ("Grip B", load_asm("captive_grip_b"), "#3a73b8", 1.4),
        ("Lock Key A", load_asm("reach_lock_key_a"), "#d9534f", 1.5),
        ("Lock Key B", load_asm("reach_lock_key_b"), "#2d8a4e", 1.5),
    ]
    hw = trimesh.util.concatenate([load_asm(f"m6_{k}_{i}", "hardware") for k in ("screw", "washer", "nutwasher", "nut") for i in (1, 2)])
    parts.append(("M6 x 30 bolts, washers, nuts", hw, "#111111", 1.3))
    fig, axes = plt.subplots(2, 3, figsize=(22.0, 11.0), dpi=150)
    plot_section(axes[0, 0], parts, [70.0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1],
                 "Section along the bolt axis, X = +70 mm\n(head + washer in Half B counterbore, washer + nyloc nut captive in Half A)",
                 "Y Pull Axis (mm)", "Z Height (mm)", (-36, 36), (-3, 24))
    plot_section(axes[0, 1], parts, [0, 0, 10.0], [0, 0, 1], [1, 0, 0], [0, 1, 0],
                 "Plan section at Z = 10 mm, +X seam boss\n(M6 bolt, washer + nut slot, alignment tongue in its socket)",
                 "X Width (mm)", "Y Pull Axis (mm)", (40, 100), (-34, 34))
    plot_section(axes[0, 2], parts, [0, 0, 10.0], [0, 0, 1], [1, 0, 0], [0, 1, 0],
                 "Plan section at Z = 10 mm, whole device\n(two identical halves, one turned 180 deg)",
                 "X Width (mm)", "Y Pull Axis (mm)", (-122, 122), (-141, 141))
    plot_section(axes[1, 0], parts, [0, 14.0, 0], [0, 1, 0], [1, 0, 0], [0, 0, 1],
                 "Transverse section at Y = +14 mm (Half B)\nleft: drop-in nut slot, right: teardrop counterbore",
                 "X Width (mm)", "Z Height (mm)", (-104, 104), (-3, 30))
    plot_section(axes[1, 1], parts, [0, -4.0, 0], [0, 1, 0], [1, 0, 0], [0, 0, 1],
                 "Transverse section at Y = -4 mm (Half A)\nright: Half B tongue in Half A socket (0.25 mm fit, 45 deg roof)",
                 "X Width (mm)", "Z Height (mm)", (-104, 104), (-3, 30))
    plot_section(axes[1, 2], parts, [8.5, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1],
                 "Longitudinal section at X = +8.5 mm, both players at L (reach 85)\n(nothing in the way: the nose of each grip runs 36.8 mm to the rear wall)",
                 "Y Pull Axis (mm)", "Z Height (mm)", (-141, 141), (-3, 45))
    fig.suptitle("Crimp Battle v22 Bolt-Together Edition: CAD cross-sections", fontsize=14, fontweight="bold", color="#173b3e")
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(RENDERS / "v22_cross_sections.png", dpi=150)
    plt.close(fig)
    print("Wrote v22/renders/v22_cross_sections.png")


if __name__ == "__main__":
    main()
