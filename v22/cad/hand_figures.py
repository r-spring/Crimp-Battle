"""Pictures and 3D hands from the hand model in hand_fit.py.

Writes renders/v22_measure_your_hand.png, renders/v22_hand_fit.png and hand_poses.json (hands for the 3D viewer).
"""
from __future__ import annotations

import json
import math
from concurrent.futures import ProcessPoolExecutor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

import hand_fit as hf
from build import P, palm_profile

ROOT = hf.ROOT
INK, INK2, GRID, BLUE, BLUE_L, ORANGE, BODY = "#191919", "#666666", "#e4e7e4", "#1b64be", "#9dc8f7", "#f47230", "#d5dcd8"
BREADTH = 0.445                                    # hand breadth / hand length, average of men and women
VIEW_HL = np.arange(140, 221, 5)
VIEW_STEP = np.array([-27.0, -18.0, -9.0, 0.0, 9.0, 18.0, 27.0])
# Finger radii for drawing, fraction of hand length: knuckle, middle joint, end joint, tip
R_FINGER, R_THUMB = (0.056, 0.050, 0.043, 0.037), (0.075, 0.064, 0.055, 0.045)


# ---------------------------------------------------------------- postures
def smooth_poses(job):
    """One hand on one setting: posture at each step of the stroke, chosen so the wrist moves smoothly."""
    hl, reach = job
    hb = BREADTH * hl
    cost, pick, _ = hf.solve_hand(hl, hb, reach + VIEW_STEP)
    n_r, n_t = cost.shape[:2]
    best = None
    for j in range(len(hf.HEEL)):
        for y in range(len(hf.YAW)):
            c = np.minimum(np.nan_to_num(cost[:, :, j, y], nan=1e3, posinf=1e3), 1e3)
            step = ((hf.THETA[:, None] - hf.THETA[None]) / 7.5) ** 2
            acc, back = c[0].copy(), []
            for i in range(1, n_r):
                m = acc[:, None] + step
                back.append(m.argmin(0))
                acc = m.min(0) + c[i]
            if best is None or acc.min() < best[0]:
                path = [int(acc.argmin())]
                for b in reversed(back):
                    path.append(int(b[path[-1]]))
                best = (float(acc.min()), j, y, path[::-1])
    _, j, y, path = best
    ok = [bool(np.isfinite(cost[i, path[i], j, y])) for i in range(n_r)]
    if not any(ok):
        return dict(ok=ok, poses=None)
    poses, last_x = [], None
    for i in range(n_r):
        q = min((k for k in range(n_r) if ok[k]), key=lambda k: (abs(k - i), abs(k - 3)))      # slipped: hold the last posture that worked
        poses.append(pose_3d(hl, hb, reach + VIEW_STEP[q], path[q], j, y, {f: pick[f][q, path[q], j, y] for f in hf.FINGERS}, last_x))
        last_x = poses[-1].pop("thumb_x")
    return dict(ok=ok, poses=poses)


def pose_3d(hl, hb, reach, t, j, y, tips, last_x=None):
    theta, xc, yaw = float(hf.THETA[t]), float(hf.HEEL[j]), float(hf.YAW[y])
    thumbs = hf.thumb_fit(hl, hb, theta, xc, yaw)
    if thumbs:
        a, p, tx, side = thumbs[0] if last_x is None else min(thumbs, key=lambda q: abs(q[2] - last_x) + 0.2 * (abs(q[0] - 45) + abs(q[1] - 33)))
    else:
        a, p, tx, side = 45.0, 25.0, last_x, 1.0
    w, D, N, E = hf.palm_frame(hl, hb, theta, xc, yaw, side)
    w2, d2, n2 = hf.seat_palm(hl, math.radians(theta), xc * hl)
    fingers = {}
    for name, f in hf.FINGERS.items():
        jt = hf.finger_joints(hl, hb, name, w2, d2, n2, reach, *tips[name], yaw)
        x = w[0] + f["x"] * hl * D[0] - f["z"] * hb * math.cos(math.radians(yaw))
        pts = [np.array([x, *jt[k]]) for k in ("mcp", "pip", "dip", "tip")]
        u = (pts[3] - pts[2]) / np.linalg.norm(pts[3] - pts[2])
        pts[3] = pts[3] - R_FINGER[3] * hl * u
        fingers[name] = pts
    ra, rp = math.radians(a), math.radians(p)
    u = math.cos(rp) * (math.cos(ra) * D + math.sin(ra) * E) - math.sin(rp) * N
    base = w - hf.THUMB["z"] * hb * E + hf.THUMB["x"] * hl * D + 0.08 * hl * N
    s = np.cumsum([0.0, hf.THUMB["seg"][0], hf.THUMB["seg"][1], hf.THUMB["seg"][2] - 0.02]) * hl * 0.96
    thumb = [base + k * u for k in s]
    joint = w + 0.10 * hl * N
    beta = math.asin(np.clip((joint[2] - 0.23 * hl) / (1.40 * hl), -1.0, 1.0))
    back = np.array([math.sin(math.radians(yaw)) * math.cos(beta), math.cos(math.radians(yaw)) * math.cos(beta), math.sin(beta)])
    return dict(w=w, D=D, N=N, E=E, fingers=fingers, thumb=thumb, wrist=joint, arm=joint - 0.42 * hl * back, thumb_x=tx)


def palm_spheres():
    """Palm as spheres (along, toward thumb, out of the back, radius) in units of hand length; their hull is the drawn palm."""
    s = [(f["x"] - 0.012, -f["z"] * BREADTH, r, r) for f, r in zip(hf.FINGERS.values(), (0.078, 0.080, 0.075, 0.066))]
    return s + [(0.015, 0.075, 0.095, 0.088), (0.015, -0.075, 0.095, 0.088), (0.13, 0.125, 0.080, 0.085), (0.13, -0.120, 0.080, 0.082)]


def palm_mesh():
    ball = trimesh.creation.icosphere(subdivisions=2)
    pts = np.concatenate([ball.vertices * r + (x, e, n) for x, e, n, r in palm_spheres()])
    return trimesh.convex.convex_hull(pts)


# ---------------------------------------------------------------- outlines
def capsule(p, q, r0, r1):
    c0, c1 = Point(*p).buffer(r0, 24), Point(*q).buffer(r1, 24)
    return unary_union([c0, c1]).convex_hull


def flat_hand(hl):
    """Outline of a flat hand, palm toward the reader: wrist crease at y = 0, middle fingertip at y = hl, thumb at +x."""
    fan = {"index": 7.0, "middle": 0.0, "ring": -6.0, "little": -15.0}
    parts = []
    for name, f in hf.FINGERS.items():
        r = 0.455 * hf.PIP_BREADTH * {"index": 1.00, "middle": 1.01, "ring": 0.94, "little": 0.82}[name]
        a = np.array([-f["z"] * BREADTH, f["x"]])
        t = math.radians(fan[name])
        b = a + (sum(f["seg"]) + hf.TIP - 0.9 * r) * np.array([math.sin(t), math.cos(t)])
        parts.append(capsule(a, b, r * 1.04, r * 0.90))
    palm = unary_union([Point(x, y).buffer(r, 24) for x, y, r in ((0.095, 0.455, 0.062), (-0.155, 0.40, 0.056), (0.105, 0.14, 0.066), (-0.120, 0.12, 0.068), (0.085, 0.04, 0.055), (-0.085, 0.04, 0.055))]).convex_hull
    thumb = [capsule((0.085, 0.11), (0.210, 0.28), 0.085, 0.060), capsule((0.210, 0.28), (0.290, 0.415), 0.058, 0.050), capsule((0.290, 0.415), (0.345, 0.520), 0.050, 0.043)]
    arm = Polygon([(-0.137, 0.06), (0.137, 0.06), (0.142, -0.24), (-0.142, -0.24)])
    g = unary_union(parts + thumb + [palm, arm])
    g = g.buffer(0.010, 24).buffer(-0.022, 24).buffer(0.012, 24)
    xy = np.asarray(g.exterior.coords)
    return xy * hl * np.array([1.0, 1.0 / xy[:, 1].max()])


def side_hand(pose, hl):
    """Side silhouette of a posture as a shapely shape in (s, z)."""
    M = np.stack([pose["D"], pose["E"], pose["N"]])
    ball = [(pose["w"] + hl * (x * M[0] + e * M[1] + n * M[2]), r * hl) for x, e, n, r in palm_spheres()]
    shapes = [unary_union([Point(c[1], c[2]).buffer(r, 24) for c, r in ball]).convex_hull,
              capsule(pose["wrist"][1:], pose["arm"][1:], 0.105 * hl, 0.115 * hl)]
    for pts in pose["fingers"].values():
        shapes += [capsule(a[1:], b[1:], ra * hl, rb * hl) for a, b, ra, rb in zip(pts, pts[1:], R_FINGER, R_FINGER[1:])]
    return unary_union(shapes)


def fill(ax, shape, **kw):
    for g in ([shape] if shape.geom_type == "Polygon" else shape.geoms):
        ax.fill(*np.asarray(g.exterior.coords).T, **kw)


def device(ax, reach, d=0.0):
    """Side section of one player's end. d = how far the bar has moved from its start position."""
    hy, far, line = P["palm_rear_y_mm"], 176.0, dict(ec="#8a9691", lw=1.0)
    stop = hy - P["sled_stop_y_mm"]
    block = Polygon(palm_profile(24))
    base = unary_union([block, Polygon([(0, 0), (far, 0), (far, 6), (0, 6)]),
                        Polygon([(stop - P["sled_stop_length_mm"], 5), (stop, 5), (stop, P["sled_stop_top_z_mm"]), (stop - P["sled_stop_length_mm"], P["sled_stop_top_z_mm"])])])
    end = hy - P["sled_length_mm"] / 2.0 + d
    nose, tail = (reach + P["crimp_front_local_y_mm"] - P[k] for k in ("grip_nose_y_mm", "grip_tail_y_mm"))
    fill(ax, base, fc=BODY, zorder=1, **line)
    fill(ax, Polygon([(end, 6.4), (far, 6.4), (far, 19.8), (end, 19.8)]), fc="#aebbb5", zorder=1.5, **line)
    fill(ax, Polygon([(nose, 12.6), (nose, 25), (tail, 25), (tail, 12.6)]), fc="#e8ece9", zorder=2, **line)
    bar = Polygon(hf.bar_outline(reach))
    fill(ax, bar, fc=ORANGE, ec="none", zorder=5)
    return unary_union([block, bar])


# ---------------------------------------------------------------- figures
def style(ax):
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0, labelsize=10, labelcolor=INK2)


def dim(ax, p, q, text, at, **kw):
    ax.annotate("", p, q, arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.4, shrinkA=0, shrinkB=0, mutation_scale=13), zorder=8)
    ax.text(*at, text, color=INK, fontsize=12, fontweight="bold", zorder=8, **kw)


def draw_hand(ax, pose, hl, touching):
    fill(ax, side_hand(pose, hl).difference(touching), fc=BLUE_L, ec=BLUE, lw=1.3, alpha=0.62, zorder=4)      # skin flattens against the block and the bar


def fig_measure(pose, hl, reach):
    fig = plt.figure(figsize=(14.6, 7.4), dpi=150)
    a, b = fig.add_axes([0.005, 0.0, 0.39, 0.92]), fig.add_axes([0.40, 0.0, 0.60, 0.92])
    for x, text in ((0.015, "1. Lay your hand flat and measure"), (0.415, "2. Set the bar to half of it")):
        fig.text(x, 0.955, text, fontsize=16, fontweight="bold", color=INK, va="center")
    hand = flat_hand(hl)
    a.fill(*hand.T, fc=BLUE_L, ec=BLUE, lw=1.6)
    a.plot([-30, 38], [0, 0], color=INK, lw=2.2)
    for y, x1 in ((hl, -4), (0, -30)):
        a.plot([x1, -98], [y, y], color=INK2, lw=0.9, ls=(0, (4, 3)))
    dim(a, (-92, 0), (-92, hl), "Hand\nlength", (-97, hl / 2), ha="right", va="center")
    a.text(42, 0, "wrist crease\nnearest the palm", ha="left", va="center", fontsize=11, color=INK)
    a.text(0, hl + 6, "tip of the middle finger (not the nail)", ha="center", va="bottom", fontsize=11, color=INK)
    a.set_xlim(-130, 112); a.set_ylim(-44, hl + 20); a.set_aspect("equal"); a.axis("off")

    draw_hand(b, pose, hl, device(b, reach))
    for x in (0, reach):
        b.plot([x, x], [-24, 25], color=INK2, lw=0.9, ls=(0, (4, 3)), zorder=7)
    dim(b, (0, -18), (reach, -18), "Reach = half your hand length", (reach / 2, -23), ha="center", va="top")
    b.annotate("crimp bar", (reach - 9, 33), (reach - 42, 47), fontsize=11, color=INK, ha="center", va="center", arrowprops=dict(arrowstyle="-", color=INK2, lw=0.9), zorder=9)
    b.annotate("palm block", (4, 14), (-36, 10), fontsize=11, color=INK, ha="center", va="center", arrowprops=dict(arrowstyle="-", color=INK2, lw=0.9), zorder=9)
    b.set_xlim(-74, 178); b.set_ylim(-112, 112); b.set_aspect("equal"); b.axis("off")
    # 145 mm: the smallest hand that holds the bar for the whole stroke (hand_fit.py)
    rows = [["Hand length", "Setting", "Reach"]] + [[f"{max(145, 2 * r - 10):.0f} to {2 * r + 10:.0f} mm", n, f"{r:.0f} mm"] for n, r in list(zip(P["size_names"], P["reach_mm"]))[::-1]]
    y0, xs = -48, (-20, 62, 112)
    for i, row in enumerate(rows):
        for x, t in zip(xs, row):
            b.text(x, y0 - 13 * i, t, fontsize=12.5 if i else 11, color=INK if i else INK2, fontweight="bold" if i and x == xs[1] else "normal", ha="left", va="center")
        b.plot([-24, 146], [y0 - 13 * i - 6.5] * 2, color=GRID, lw=1.0)
    fig.savefig(ROOT / "renders" / "v22_measure_your_hand.png")
    plt.close(fig)


def fig_fit(rows, poses, hl, reach):
    fig = plt.figure(figsize=(14.6, 9.6), dpi=150)
    ax = fig.add_axes([0.195, 0.475, 0.795, 0.40])
    for i, r in enumerate(rows):
        y = len(rows) - 1 - i
        ax.barh(y, r["holdable_to_mm"] - r["holdable_from_mm"], left=r["holdable_from_mm"], height=0.52, color=BLUE_L, label="Fingers can hold the bar, heel of the hand planted" if i == 0 else None, zorder=2)
        ax.barh(y, 2 * hf.STROKE, left=r["reach_mm"] - hf.STROKE, height=0.20, color=BLUE, label="Distance the game uses, win stop to win stop" if i == 0 else None, zorder=3)
        ax.plot(r["reach_mm"], y, "o", ms=10, color=ORANGE, mec="white", mew=2, label="Start position" if i == 0 else None, zorder=4, ls="none")
        ax.text(34.5, y, f"{r['hand']}, {r['hand_length_mm']} mm", ha="right", va="center", fontsize=11.5, color=INK)
        ax.text(147.5, y, f"{r['setting']}  {r['reach_mm']:.0f}", ha="left", va="center", fontsize=11.5, color=INK, fontweight="bold")
    ax.text(147.5, len(rows) - 0.3, "Setting", ha="left", va="center", fontsize=10.5, color=INK2)
    ax.set_xlim(36, 157); ax.set_ylim(-0.6, len(rows) - 0.05); ax.set_yticks([]); ax.set_xticks(range(40, 146, 20))
    ax.set_xlabel("Rear edge of the palm block to the pulling face of the bar (mm)", fontsize=11, color=INK2)
    ax.grid(axis="x", color=GRID, lw=1.0, zorder=0); ax.set_axisbelow(True); style(ax)
    h, l = ax.get_legend_handles_labels()
    order = [l.index(t) for t in ("Fingers can hold the bar, heel of the hand planted", "Distance the game uses, win stop to win stop", "Start position")]
    ax.legend([h[i] for i in order], [l[i] for i in order], loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=3, frameon=False, fontsize=11, labelcolor=INK, handletextpad=0.6, columnspacing=2.0, borderaxespad=0.0)
    fig.text(0.015, 0.965, "From age 10 to a large man's hand, the fingers can follow the bar for the whole stroke", fontsize=16.5, fontweight="bold", color=INK, va="center")
    fig.text(0.015, 0.375, f"Average man's hand ({hl} mm) at setting L", fontsize=13, fontweight="bold", color=INK, va="center")
    for k, (i, title) in enumerate(((0, f"Win: bar pulled in to {reach - 27:.0f} mm"), (3, f"Start: {reach:.0f} mm"), (6, f"Loss: bar dragged out to {reach + 27:.0f} mm"))):
        b = fig.add_axes([0.012 + 0.329 * k, 0.04, 0.32, 0.30])
        draw_hand(b, poses[i], hl, device(b, reach + VIEW_STEP[i], VIEW_STEP[i]))
        m = np.array(poses[i]["fingers"]["middle"])[:, 1:]
        b.plot(*m.T, "-o", color=BLUE, lw=2, ms=6, mec="white", mew=1.2, zorder=6)
        b.set_title(title, fontsize=12, color=INK, loc="left", pad=2)
        b.set_xlim(-74, 178); b.set_ylim(-4, 114); b.set_aspect("equal"); b.axis("off")
    fig.text(0.015, 0.016, "Calculated from published hand measurements and joint limits (cad/hand_fit.py). Not yet tried with real hands.", fontsize=10.5, color=INK2, va="center")
    fig.savefig(ROOT / "renders" / "v22_hand_fit.png")
    plt.close(fig)


# ---------------------------------------------------------------- 3D viewer
def viewer_payload(solved):
    def flat(p):
        v = [p["w"], *[q for f in p["fingers"].values() for q in f], *p["thumb"], p["wrist"], p["arm"]]
        return [round(float(c), 1) for q in v for c in q] + [round(float(c), 4) for q in (p["D"], p["E"], p["N"]) for c in q]
    mesh = palm_mesh()
    tri = mesh.triangles.reshape(-1, 3)
    nrm = mesh.vertex_normals[mesh.faces].reshape(-1, 3)
    outline = np.array(LineString(flat_hand(100.0)).simplify(0.15).coords)
    return dict(
        hand_length_mm=[int(h) for h in VIEW_HL], steps_mm=VIEW_STEP.tolist(),
        finger_radius=R_FINGER, thumb_radius=R_THUMB, arm_radius=(0.100, 0.115),
        palm=np.round(np.concatenate([tri, nrm], axis=1), 4).reshape(-1).tolist(),
        outline="M" + "L".join(f"{x:.1f} {-y:.1f}" for x, y in outline) + "Z",
        poses={f"{h}/{int(r)}": dict(ok=[int(k) for k in v["ok"]], p=[flat(q) for q in v["poses"]] if v["poses"] else None) for (h, r), v in solved.items()},
    )


def main():
    rows = json.loads((ROOT / "hand_fit.json").read_text())["hands"]
    jobs = [(int(h), float(r)) for h in VIEW_HL for r in P["reach_mm"]] + [(193, 95.0)]
    with ProcessPoolExecutor(4) as ex:
        solved = dict(zip(jobs, ex.map(smooth_poses, jobs, chunksize=4)))
    average = solved.pop((193, 95.0))
    fig_measure(average["poses"][3], 193, 95.0)
    fig_fit(rows, average["poses"], 193, 95.0)
    out = ROOT / "hand_poses.json"
    out.write_text(json.dumps(viewer_payload(solved), separators=(",", ":")), encoding="utf-8")
    print(f"Wrote renders/v22_measure_your_hand.png, renders/v22_hand_fit.png and {out.name} ({out.stat().st_size / 1000:.0f} kB)")
    for r in P["reach_mm"]:
        print(f"  reach {r:.0f}: hands that hold the whole stroke:", ", ".join(str(h) for h in VIEW_HL if all(solved[int(h), r]["ok"])))


if __name__ == "__main__":
    main()
