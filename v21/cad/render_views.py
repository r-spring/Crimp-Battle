"""Generate high-resolution orthographic cross-sections of Crimp Battle v21."""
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


def load_asm(name: str) -> trimesh.Trimesh:
    return trimesh.load_mesh(ROOT / "assembly" / f"{name}.stl", process=True)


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
    ax.legend(loc="upper right", fontsize=7.2, framealpha=0.92)


def main():
    parts = [
        ("Frame Half A", load_asm("frame_half_a"), "#1f5e5d", 1.4),
        ("Frame Half B", load_asm("frame_half_b"), "#2f8581", 1.4),
        ("Captured Sled", load_asm("monolithic_sled"), "#4a5f66", 1.4),
        ("Grip A", load_asm("captive_grip_a"), "#c88830", 1.4),
        ("Grip B", load_asm("captive_grip_b"), "#3a73b8", 1.4),
        ("Lock Key A", load_asm("reach_lock_key_a"), "#d9534f", 1.5),
        ("Lock Key B", load_asm("reach_lock_key_b"), "#2d8a4e", 1.5),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(15.5, 10.5), dpi=160)
    plot_section(axes[0, 0], parts, [8.5, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1],
                 "Longitudinal Section at X = +8.5 mm (2-Piece Seam, Center Pocket C, Big 83.6 mm Travel, 15 mm Anti-Pinch Nose)",
                 "Y Pull Axis (mm)", "Z Height (mm)", (-142, 142), (-3, 45))
    plot_section(axes[0, 1], parts, [0, 0, 10.0], [0, 0, 1], [1, 0, 0], [0, 1, 0],
                 "Horizontal Plan Section at Z = 10.0 mm (234 mm Thumb Braces, 45° Diagonal Braces, Solid 9 mm Seam Sockets)",
                 "X Width (mm)", "Y Pull Axis (mm)", (-122, 122), (-142, 142))
    plot_section(axes[1, 0], parts, [0, 28.5, 0], [0, 1, 0], [1, 0, 0], [0, 0, 1],
                 "Transverse Section at Y = +28.5 mm (45° Guide Lips, Continuous 45° Dovetails, Key B in Center Pocket C)",
                 "X Width (mm)", "Z Height (mm)", (-66, 66), (-3, 38))
    plot_section(axes[1, 1], parts, [0, 59.0, 0], [0, 1, 0], [1, 0, 0], [0, 0, 1],
                 "Transverse Section at Y = +59.0 mm (45° Vaulted Zero-Sag Grip Ceilings & 88 mm Crimp Bar)",
                 "X Width (mm)", "Z Height (mm)", (-66, 66), (-3, 40))
    fig.suptitle("Crimp Battle v21 — Two-Piece Heavy-Duty PETG Exact CAD Cross-Sections (Thumb Braces + Big Travel)", fontsize=13, fontweight="bold", color="#173b3e")
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(RENDERS / "v21_cross_sections.png", dpi=160)
    plt.close(fig)
    print("Wrote v21/renders/v21_cross_sections.png")


if __name__ == "__main__":
    main()
