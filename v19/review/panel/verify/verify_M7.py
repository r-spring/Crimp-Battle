"""verify_M7.py: measure skeptic M7, clusters K-36, K-37, K-38 (Crimp Battle v18).

Run:   python verify_M7.py [v18 folder] [raw output json]
Reads  <v18>/assembly/*.stl only (read only).
Writes one JSON of raw numbers (default: ../work/verify_M7/verify_M7_raw.json beside this folder).
Then:  python verify_M7.py --summary [v18 folder] [raw output json]
       measures nothing; reads that JSON and prints the ranges, counts and comparisons quoted in verify_M7.md.

Part 1 measures the device on the exported meshes: thumb rests, palm profile at X = 0, grip, sled,
and the distances at the four reach settings. Plane positions are found on the mesh, not typed in.
Part 2 redoes the hand claims with a simple planar hand built from v04/research numbers.
No reviewer script or result file is read.

Axes: X across, Y along the pull (player B at +Y), Z up, mm. Everything is reported in the frame of
player B's right-hand wing ("canonical": x' = sx*X, y' = sy*Y), so the four thumb rests compare directly.

Hand geometry (all from v04/research, file and section given):
  claude/10 section 2.1-2.2 : middle finger MCP-PIP / PIP-DIP / DIP centre-tip 44/26/21, 48/28.5/23, 52/31/25
                              (5th/50th/95th male); MCP joint to wrist crease 87/95/104; knuckle centre
                              15/16.5/18 above the palm skin; bone axis 8/8.5/9 behind the pad skin;
                              5th female MCP to wrist crease 79, knuckle 14 above the skin; her finger
                              segments are the 50th male's scaled by 165/193 (my assumption).
  DESIGN_BRIEF B1           : alternative MCP to wrist crease "about 90 / 95 to 100 / about 110".
  claude/10 section 2.4     : planar thumb: CMC joint 19 distal of the wrist crease and 30 radial of the
                              middle-finger axis, ray CMC to tip 115 (50th male), scaled by hand length;
                              abduction measured from the hand axis. claude/14: pad centre 10 short of the tip.
  digest/anthropometrics    : thumb IP breadth 22/24/26 (female 5th 19); hand breadth 72/81/88/96;
                              thresholds thenar 100/505 kPa, palm 200/576 kPa; thumb push 110 N.
  My assumptions, stated    : palm skin from wrist crease to knuckle is a straight line; the distal phalanx
                              is vertical with its pad on the finger face and its tip on the grip deck
                              ("deck"), or tilted 45 degrees and wrapped on the top corner ("wrap45");
                              thumb pad radius 0.44 x IP breadth; the thumb lies in the palm plane.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import trimesh
from scipy.optimize import brentq
from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.ops import unary_union

HERE = Path(__file__).resolve()
SUMMARY = "--summary" in sys.argv[1:]
ARGS = [a for a in sys.argv[1:] if a != "--summary"]
V18 = Path(ARGS[0]) if len(ARGS) > 0 else Path(r"C:\Users\rober\Documents\3D Designs\Crimp Battle\v18")
OUT = Path(ARGS[1]) if len(ARGS) > 1 else HERE.parents[1] / "work" / "verify_M7" / "verify_M7_raw.json"
ASM = V18 / "assembly"

# Tolerances fixed before the run (what counts as "agrees").
TOL = dict(
    device_mm=0.05,          # CAD-exact meshes, float32 STL
    window_area_mm2=1.0,
    friction=0.02, force_N=3.0, pressure_kPa=5.0,   # redone arithmetic
    hand_angle_deg=10.0,     # a simple planar hand is no better than this
    hand_distance_mm=10.0,   # same; also the size of the distal-phalanx placement choice
    knuckle_height_mm=5.0,
    palm_gap_mm=5.0,         # soft tissue under the palm; gaps below this are not resolved by any rigid model
)

# build.py values typed here only to print beside the measured ones (v18/cad/build.py line in the key).
PARAM = {
    "palm_rear_y_mm (26)": 133.0, "palm_actual_max_z_mm (64)": 33.8, "palm_pitch_deg (27)": 45.0,
    "palm_inner_crest_radius_mm (27)": 2.0, "palm_wrist_edge_radius_mm (27)": 2.0,
    "palm_front_y_mm (68, derived)": 133.0 - 30.0 * math.cos(math.radians(45)),
    "palm_planar_tangent_length_mm (73, derived)": 30.0 - 2.0 * math.tan(math.radians(22.5)) - 2.0 / math.tan(math.radians(22.5)),
    "thumb wall rounded_block x0,x1,y0,y1,z0,z1,r (127)": [55, 117, 123, 133, 0, 14, 1.5],
    "brace clip box x1,y1 (130)": [117, 133],
    "crimp_top_z_mm (22)": 28.8, "hold_base_top_z_mm (20)": 18.8, "crimp_depth_mm (22)": 14.0,
    "hold_positions_mm (23)": [50, 55, 60, 65], "hold_defaults (23)": 55, "reach_mm (24)": [90.0, 85.0, 80.0, 75.0],
    "hold_tail_inner_y_mm (21)": -45.0, "sled centre bridge half length (178)": 4.0,
}


# ------------------------------------------------------------------ small helpers
def jd(o):
    if isinstance(o, dict):
        return {str(k): jd(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jd(v) for v in o]
    if isinstance(o, np.ndarray):
        return [jd(v) for v in o.tolist()]
    if isinstance(o, (np.floating, float)):
        return None if (isinstance(o, float) and math.isnan(o)) else round(float(o), 4)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return o


def tri_data(mesh):
    tri = np.asarray(mesh.triangles, dtype=float)
    cr = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(cr, axis=1)
    n = np.zeros_like(cr)
    ok = ln > 1e-12
    n[ok] = cr[ok] / ln[ok, None]
    return tri, n


def canon(tri, n, sx, sy):
    t = tri.copy(); t[:, :, 0] *= sx; t[:, :, 1] *= sy
    m = n.copy(); m[:, 0] *= sx; m[:, 1] *= sy
    return t, m


def planar(tri, n, axis, value, sgn, proj, extra=None, tol=5e-4):
    """Union of every triangle lying in the plane <axis> = value whose outward normal is sgn along that axis."""
    m = (np.abs(tri[:, :, axis] - value).max(axis=1) < tol) & (sgn * n[:, axis] > 0.999)
    if extra is not None:
        m &= extra
    polys = []
    for t in tri[m]:
        p = Polygon(t[:, proj])
        if p.area > 1e-10:
            polys.append(p)
    return unary_union(polys) if polys else None


def parts_of(g):
    if g is None or g.is_empty:
        return []
    return list(g.geoms) if hasattr(g, "geoms") else [g]


def describe(g):
    ps = [p for p in parts_of(g) if p.geom_type == "Polygon"]
    if not ps:
        return None
    return dict(n_parts=len(ps), bounds=[round(v, 4) for v in g.bounds], area=round(g.area, 3),
                parts=[dict(bounds=[round(v, 4) for v in p.bounds], area=round(p.area, 3)) for p in ps])


def intervals(g, value, horizontal=True):
    """Where a horizontal (or vertical) line at <value> lies inside region g: list of [from, to]."""
    if g is None:
        return []
    line = LineString([(-1000, value), (1000, value)]) if horizontal else LineString([(value, -1000), (value, 1000)])
    out = []
    for s in parts_of(g.intersection(line)):
        if s.geom_type != "LineString" or s.length < 1e-6:
            continue
        b = s.bounds
        out.append([b[0], b[2]] if horizontal else [b[1], b[3]])
    out.sort()
    merged = []
    for a, b in out:
        if merged and a - merged[-1][1] < 1e-4:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    return [[round(a, 4), round(b, 4)] for a, b in merged]


def section_loops(mesh, origin, normal):
    path = mesh.section(plane_origin=np.asarray(origin, float), plane_normal=np.asarray(normal, float))
    if path is None:
        return []
    keep = [i for i in range(3) if abs(normal[i]) < 0.5]
    return [np.asarray(d, float)[:, keep] for d in path.discrete]


def simplify(loop, dup=1e-6, sin_tol=1e-3):
    """Closed loop without repeated or collinear vertices (the fillet arcs turn at least 1.8 degrees a vertex)."""
    p = np.asarray(loop, float)
    q = [p[0]]
    for v in p[1:]:
        if np.linalg.norm(v - q[-1]) > dup:
            q.append(v)
    if len(q) > 1 and np.linalg.norm(q[0] - q[-1]) <= dup:
        q.pop()
    p = np.array(q); n = len(p); keep = []
    for i in range(n):
        u = p[i] - p[i - 1]; v = p[(i + 1) % n] - p[i]
        s = abs(u[0] * v[1] - u[1] * v[0]) / (np.linalg.norm(u) * np.linalg.norm(v))
        if s > sin_tol or float(u @ v) < 0:
            keep.append(p[i])
    return np.array(keep)


def fit_circle(p):
    p = np.asarray(p, float)
    if len(p) < 3:
        return None, 0.0, 0.0
    mu = p.mean(axis=0); q = p - mu
    A = np.column_stack([2 * q[:, 0], 2 * q[:, 1], np.ones(len(q))])
    sol = np.linalg.lstsq(A, (q ** 2).sum(axis=1), rcond=None)[0]
    c = sol[:2]; r = math.sqrt(sol[2] + c @ c)
    res = float(np.abs(np.linalg.norm(q - c, axis=1) - r).max())
    return c + mu, r, res


# ------------------------------------------------------------------ part 1: device
def palm_profile(loop):
    """Palm block profile from an X = 0 section given as (y', z) with the player at +y'."""
    p = simplify(loop); n = len(p)
    reg = p[(p[:, 0] > 105.0) & (p[:, 1] > 10.5)]
    y_wall = reg[reg[:, 1] > 20][:, 0].min()
    on_wall = p[(np.abs(p[:, 0] - y_wall) < 1e-3) & (p[:, 1] > 5.5)]
    wall_top = on_wall[:, 1].max(); wall_bot = on_wall[:, 1].min()
    y_rear = p[:, 0].max()
    on_rear = p[np.abs(p[:, 0] - y_rear) < 1e-3]
    rear_top = on_rear[:, 1].max(); rear_bot = on_rear[:, 1].min()
    top = reg[np.argmax(reg[:, 1])]
    pieces = []
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]
        d = b - a; L = np.linalg.norm(d)
        if min(a[0], b[0]) > 105 and min(a[1], b[1]) > 10.5 and L > 1.0 and abs(d[0]) > 1e-9:
            if abs(abs(d[1] / d[0]) - 1.0) < 0.01 and d[0] * d[1] < 0:
                pieces += [a, b]
    pieces = np.array(pieces)
    hi = pieces[np.argmax(pieces[:, 1])]; lo = pieces[np.argmin(pieces[:, 1])]
    crest = reg[(reg[:, 1] >= wall_top - 1e-3) & (reg[:, 0] <= hi[0] + 1e-3)]
    wrist = p[(p[:, 0] >= lo[0] - 1e-3) & (p[:, 1] <= lo[1] + 1e-3) & (p[:, 1] >= rear_top - 1e-3)]
    c1, r1, e1 = fit_circle(crest); c2, r2, e2 = fit_circle(wrist)
    a0 = math.atan2(wall_top - c1[1], y_wall - c1[0]); a1 = math.atan2(hi[1] - c1[1], hi[0] - c1[0])
    b0 = math.atan2(lo[1] - c2[1], lo[0] - c2[0]); b1 = math.atan2(rear_top - c2[1], y_rear - c2[0])
    return dict(
        inner_wall_y=y_wall, inner_wall_flat_z=[wall_bot, wall_top],
        crest_radius=r1, crest_centre=c1, crest_fit_resid=e1, crest_arc_vertices=len(crest),
        crest_sweep_deg=abs(math.degrees(a0 - a1)), crest_top_yz=top,
        slope_upper_yz=hi, slope_lower_yz=lo, slope_length=float(np.linalg.norm(hi - lo)),
        slope_angle_deg=math.degrees(math.atan2(hi[1] - lo[1], lo[0] - hi[0])),
        wrist_radius=r2, wrist_centre=c2, wrist_fit_resid=e2, wrist_arc_vertices=len(wrist),
        wrist_sweep_deg=abs(math.degrees(b0 - b1)),
        rear_face_y=y_rear, rear_face_flat_z=[rear_bot, rear_top], polygon=p)


def corner(p, y_edge, z_top, rear=True):
    """Radius of the top corner of a wall section p (y', z) at its rear (thumb) or front (catch) face."""
    on_face = p[np.abs(p[:, 0] - y_edge) < 1e-3]
    on_top = p[np.abs(p[:, 1] - z_top) < 1e-3]
    if len(on_face) == 0 or len(on_top) == 0:
        return None
    z_ft, z_fb = on_face[:, 1].max(), on_face[:, 1].min()
    y_te = on_top[:, 0].max() if rear else on_top[:, 0].min()
    arc = p[(p[:, 0] >= y_te - 1e-3) & (p[:, 1] >= z_ft - 1e-3)] if rear else p[(p[:, 0] <= y_te + 1e-3) & (p[:, 1] >= z_ft - 1e-3)]
    c, r, res = fit_circle(arc)
    return dict(radius=r, fit_resid=res, arc_vertices=len(arc), face_flat_z=[z_fb, z_ft], top_flat_ends_at_y=y_te,
                sharp=bool(len(arc) < 3))


def thumb_rest(mesh, sx, sy):
    tri, n = tri_data(mesh)
    t, m = canon(tri, n, sx, sy)
    cx = t[:, :, 0].mean(axis=1); cy = t[:, :, 1].mean(axis=1)
    wing = cx > 58.0
    y_face = float(t[wing][:, :, 1].max()); x_out = float(t[wing][:, :, 0].max())
    z_top = float(t[wing & (cy > 110)][:, :, 2].max())
    out = dict(contact_plane_y=y_face, outer_x=x_out, wall_top_z=z_top)
    # contact face: every coplanar player-facing triangle outboard of the palm block
    face = planar(t, m, 1, y_face, +1, [0, 2], extra=cx > 53.0)
    palm_rear = planar(t, m, 1, y_face, +1, [0, 2], extra=cx <= 53.0)
    out["contact_face"] = describe(face)
    out["contact_face_x_at_z"] = {z: intervals(face, z) for z in (0.75, 7.0, 13.25)}
    out["contact_face_z_at_x"] = {x: intervals(face, x, horizontal=False) for x in (60.0, 75.0, 100.0, 112.0, 116.5)}
    out["build_check_target_covered_mm2"] = round(face.intersection(sbox(58.0, 1.5, 115.5, 12.5)).area, 3)
    out["palm_rear_face_on_same_plane_x_max"] = None if palm_rear is None else round(palm_rear.bounds[2], 4)
    # front (catch) face: normal away from the player
    fm = (m[:, 1] < -0.999) & wing & (cy > 110) & (np.ptp(t[:, :, 1], axis=1) < 1e-3)
    ys = np.round(t[fm][:, :, 1].mean(axis=1), 3)
    vals, cnt = np.unique(ys, return_counts=True)
    y_front = float(vals[np.argmax(cnt)])
    front = planar(t, m, 1, y_front, -1, [0, 2], extra=cx > 53.0)
    out["front_face_plane_y"] = y_front; out["front_face_planes_found"] = vals.tolist()
    out["front_face"] = describe(front)
    out["front_face_x_at_z7"] = intervals(front, 7.0)
    out["front_face_z_at_x75"] = intervals(front, 75.0, horizontal=False)
    # outer end plane
    outer = planar(t, m, 0, x_out, +1, [1, 2])
    out["outer_end_face"] = describe(outer)
    out["outer_end_y_at_z"] = {z: intervals(outer, z) for z in (7.0, 13.25)}
    # top
    top = planar(t, m, 2, z_top, +1, [0, 1], extra=cx > 53.0)
    out["top_flat_y_at_x"] = {x: intervals(top, x, horizontal=False) for x in (75.0, 112.0)}
    # sections: X = 75 clear of the brace, X = 112 through the clipped brace
    for xs, key in ((75.0, "section_x75"), (112.0, "section_x112")):
        loops = section_loops(mesh, [sx * xs, 0, 0], [1, 0, 0])
        got = None
        for l in loops:
            l = np.column_stack((sy * l[:, 0], l[:, 1]))
            if l[:, 0].max() > y_face - 1e-3 and l[:, 1].max() > z_top - 1e-3:
                got = simplify(l)
        if got is None:
            out[key] = None; continue
        d = dict(y_range=[float(got[:, 0].min()), float(got[:, 0].max())], z_range=[float(got[:, 1].min()), float(got[:, 1].max())])
        d["thumb_face_top_corner"] = corner(got, y_face, z_top, rear=True)
        if xs == 75.0:
            d["catch_face_top_corner"] = corner(got, float(got[:, 0].min()), z_top, rear=False)
        out[key] = d
    # window in front of the wall: interior ring of a horizontal section
    for zc, key in ((7.0, "window_z7"), (0.4, "window_z0p4")):
        loops = [np.column_stack((sx * l[:, 0], sy * l[:, 1])) for l in section_loops(mesh, [0, 0, zc], [0, 0, 1])]
        win = [l for l in loops if l[:, 0].min() > 56.5 and l[:, 0].max() < 99.0 and l[:, 1].min() > 83.0 and l[:, 1].max() < 125.0]
        if len(win) == 1:
            w = Polygon(simplify(win[0]))
            out[key] = dict(area=round(w.area, 3), bounds=[round(v, 4) for v in w.bounds])
            if zc == 7.0:
                out["_window_poly"] = w
                mat = None
                for l in loops:
                    pl = Polygon(l)
                    mat = pl if mat is None else mat.symmetric_difference(pl)
                out["_material_z7"] = mat
        else:
            out[key] = dict(found=len(win), all_loop_bounds=[[round(float(v), 2) for v in (l[:, 0].min(), l[:, 1].min(), l[:, 0].max(), l[:, 1].max())] for l in loops])
    return out


def grip(mesh, sy):
    tri, n = tri_data(mesh)
    t, m = canon(tri, n, 1, sy)
    bar = t[t[:, :, 2].min(axis=1) > 18.9]
    y_far = float(bar[:, :, 1].min()); y_term = float(t[:, :, 1].max()); y_tail = float(t[:, :, 1].min()); z_top = float(t[:, :, 2].max())
    up = (m[:, 2] > 0.999) & (np.ptp(t[:, :, 2], axis=1) < 1e-3)
    zs = np.round(t[up][:, :, 2].mean(axis=1), 3)
    ar = 0.5 * np.linalg.norm(np.cross(t[up][:, 1] - t[up][:, 0], t[up][:, 2] - t[up][:, 0]), axis=1)
    levels = {float(z): float(ar[zs == z].sum()) for z in np.unique(zs)}
    deck_z = max((z for z in levels if z < z_top - 1.0), key=lambda z: levels[z])
    far = planar(t, m, 1, y_far, -1, [0, 2])
    term = planar(t, m, 1, y_term, +1, [0, 2])
    topf = planar(t, m, 2, z_top, +1, [0, 1])
    deck = planar(t, m, 2, deck_z, +1, [0, 1])
    out = dict(finger_face_y=y_far, terminal_face_y=y_term, tail_end_y=y_tail, top_z=z_top, deck_z=deck_z,
               hold_centre_y=(y_far + y_term) / 2, bar_depth=y_term - y_far, ledge_height=z_top - deck_z,
               finger_face_flat=describe(far), terminal_face=describe(term), top_flat=describe(topf), deck=describe(deck))
    loops = section_loops(mesh, [30.0, 0, 0], [1, 0, 0])
    for l in loops:
        l = np.column_stack((sy * l[:, 0], l[:, 1]))
        if l[:, 1].max() > z_top - 1e-3:
            p = simplify(l)
            on_face = p[np.abs(p[:, 0] - y_far) < 1e-3]; on_top = p[np.abs(p[:, 1] - z_top) < 1e-3]
            arc = p[(p[:, 0] <= on_top[:, 0].min() + 1e-3) & (p[:, 1] >= on_face[:, 1].max() - 1e-3)]
            c, r, res = fit_circle(arc)
            out["top_far_corner"] = dict(radius=r, centre=c, fit_resid=res, arc_vertices=len(arc),
                                         face_flat_z_at_x30=[float(on_face[:, 1].min()), float(on_face[:, 1].max())])
            arc2 = p[(p[:, 0] >= on_top[:, 0].max() - 1e-3) & (p[:, 1] >= p[np.abs(p[:, 0] - y_term) < 1e-3][:, 1].max() - 1e-3)]
            c, r, res = fit_circle(arc2)
            out["top_near_corner"] = dict(radius=r, fit_resid=res, arc_vertices=len(arc2))
    # teeth: downward faces hanging in the central channel
    dn = (m[:, 2] < -0.999) & (np.ptp(t[:, :, 2], axis=1) < 1e-3) & (np.abs(t[:, :, 0]).max(axis=1) < 15.01) \
         & (t[:, :, 2].mean(axis=1) > 12.5) & (t[:, :, 2].mean(axis=1) < 15.5)
    teeth = []
    for z in np.unique(np.round(t[dn][:, :, 2].mean(axis=1), 3)):
        sel = t[dn][np.round(t[dn][:, :, 2].mean(axis=1), 3) == z]
        teeth.append(dict(bottom_z=float(z), y=[float(sel[:, :, 1].min()), float(sel[:, :, 1].max())],
                          centre_y=float((sel[:, :, 1].min() + sel[:, :, 1].max()) / 2)))
    out["teeth"] = teeth
    return out


def sled(mesh):
    tri, n = tri_data(mesh)
    flat_y = np.ptp(tri[:, :, 1], axis=1) < 1e-3
    zmax = tri[:, :, 2].max(axis=1)
    br = flat_y & (np.abs(n[:, 1]) > 0.999) & (np.abs(zmax - 18.8) < 0.011)
    bridge_y = sorted(set(np.round(tri[br][:, :, 1].mean(axis=1), 3).tolist()))
    fl = (n[:, 2] > 0.999) & (np.ptp(tri[:, :, 2], axis=1) < 1e-3) & (np.abs(tri[:, :, 0]).max(axis=1) < 15.6) \
         & (tri[:, :, 2].mean(axis=1) > 12.5) & (tri[:, :, 2].mean(axis=1) < 14.5)
    notch = unary_union([Polygon(t[:, [0, 1]]) for t in tri[fl]]) if fl.any() else None
    centres = sorted(round((p.bounds[1] + p.bounds[3]) / 2, 3) for p in parts_of(notch))
    widths = sorted(set(round(p.bounds[3] - p.bounds[1], 3) for p in parts_of(notch)))
    return dict(bridge_face_y=bridge_y, top_z=float(tri[:, :, 2].max()),
                notch_floor_z=sorted(set(np.round(tri[fl][:, :, 2].mean(axis=1), 3).tolist())),
                notch_centres_y=centres, notch_widths=widths)


# ------------------------------------------------------------------ part 2: hands
HANDS = {
    "F5":  dict(HL=165.0, Lmw=79.0, tk=14.0, a=41.0, b=24.4, c=19.7, tf=7.3, hb=72.0, tip=19.0, wb=None, fh=None),
    "M5":  dict(HL=177.0, Lmw=87.0, tk=15.0, a=44.0, b=26.0, c=21.0, tf=8.0, hb=81.0, tip=22.0, wb=62.6, fh=444.0),
    "M50": dict(HL=193.0, Lmw=95.0, tk=16.5, a=48.0, b=28.5, c=23.0, tf=8.5, hb=88.0, tip=24.0, wb=67.8, fh=480.0),
    "M95": dict(HL=210.0, Lmw=104.0, tk=18.0, a=52.0, b=31.0, c=25.0, tf=9.0, hb=96.0, tip=26.0, wb=73.3, fh=520.0),
}
ALT_LMW = {"F5": 83.0, "M5": 90.0, "M50": 97.5, "M95": 110.0}   # DESIGN_BRIEF B1; female scaled from 97.5
ORDER = ["F5", "M5", "M50", "M95"]
for _k, _h in HANDS.items():
    _h["s"] = _h["HL"] / 193.0
    _h["rpad"] = 0.44 * _h["tip"]
    _h["ray"] = _h["s"] * 115.0 - 10.0      # thumb CMC to pad centre


def dirv(e):   # unit vector of a segment pointing distally (toward -Y) at elevation e (rad)
    return np.array([-math.cos(e), math.sin(e)])


def upv(e):    # its dorsal normal
    return np.array([math.sin(e), math.cos(e)])


def dip_point(h, yf, mode, G):
    """DIP joint centre and the elevation (deg) of the distal phalanx for a finger hooked on the finger face at Y = yf."""
    if mode == "deck":
        return np.array([yf - h["tf"], G["deck_z"] + h["c"]]), -90.0
    tau = math.radians(45.0); rt = G["crimp_r"]
    K = np.array([yf + rt, G["crimp_top"] - rt])
    F = K + (rt + h["tf"]) * np.array([-math.cos(tau), math.sin(tau)])
    return F + (13.0 * h["c"] / 23.0) * np.array([math.sin(tau), math.cos(tau)]), -45.0


def two_link(M, D, a, b):
    v = D - M; d = float(np.linalg.norm(v))
    if d > a + b or d < abs(a - b):
        return dict(ok=False, d=d, short_by=d - (a + b))
    e_md = math.atan2(v[1], -v[0])
    e1 = e_md + math.acos((a * a + d * d - b * b) / (2 * a * d))      # PIP on the dorsal side
    P = M + a * dirv(e1)
    w = D - P; e2 = math.atan2(w[1], -w[0])
    return dict(ok=True, d=d, e1=math.degrees(e1), e2=math.degrees(e2), pip=math.degrees(e1 - e2))


def heel_posture(h, yf, s_w, mode, G):
    """Palm skin collinear with the 45 degree slope; wrist crease s_w up the slope line from the table."""
    e = math.radians(45.0)
    W = G["TAB"] + s_w * dirv(e)
    Sm = W + h["Lmw"] * dirv(e); M = Sm + h["tk"] * upv(e)
    D, e3 = dip_point(h, yf, mode, G)
    r = two_link(M, D, h["a"], h["b"])
    r.update(knuckle_skin_above_crimp_top=float(Sm[1] - G["crimp_top"]), knuckle_behind_finger_face=float(Sm[0] - yf), W=W)
    if r["ok"]:
        r.update(mcp=45.0 - r["e1"], dip=r["e2"] - e3)
    return r


def flat_chain(h, yf, mcp, pip, zw, mode, G):
    """Rigid chain wrist crease - knuckle - PIP - DIP with given MCP and PIP flexion, wrist crease skin at height zw,
    DIP at the grip. Solves the palm pitch and the wrist position; returns the palm-to-crest gap (negative = the
    palm would be inside the crest, so in reality it rests on the crest and the wrist lifts)."""
    D, e3 = dip_point(h, yf, mode, G)
    t1 = math.radians(mcp); t2 = math.radians(pip)
    L, tk, a, b = h["Lmw"], h["tk"], h["a"], h["b"]
    fz = lambda p: zw + L * math.sin(p) + tk * math.cos(p) + a * math.sin(p - t1) + b * math.sin(p - t1 - t2) - D[1]
    lo, hi = math.radians(-15.0), math.radians(75.0)
    if fz(lo) * fz(hi) > 0:
        return None
    phi = brentq(fz, lo, hi)
    Wy = D[0] + L * math.cos(phi) - tk * math.sin(phi) + a * math.cos(phi - t1) + b * math.cos(phi - t1 - t2)
    W = np.array([Wy, zw]); Sm = W + L * dirv(phi); n = upv(phi)
    q = float((G["C1"] - Sm) @ (-dirv(phi)))
    line_gap = float((Sm - G["C1"]) @ n) - G["r1"]
    return dict(phi=math.degrees(phi), W=W, wrist_behind_frame_end=Wy - G["y_rear"], line_gap=line_gap,
                gap=line_gap if q >= 0 else float(np.linalg.norm(Sm - G["C1"])) - G["r1"],
                crest_under="palm" if q >= 0 else "finger", q_behind_knuckle=q,
                wrist_edge_clearance=float((Sm - G["C2"]) @ n) - G["r2"],
                dip=math.degrees(phi - t1 - t2) - e3, knuckle_skin_above_crimp_top=float(Sm[1] - G["crimp_top"]))


def mcp_touch(h, yf, pip, zw, mode, G):
    """MCP flexion at which the palm just touches the crest with the wrist crease at zw. Less flexion than this:
    the palm rests on the crest and the wrist lifts. More: the palm floats above the crest."""
    prev = None
    for m in np.arange(-45.0, 91.0, 1.0):
        r = flat_chain(h, yf, m, pip, zw, mode, G)
        g = None if r is None else r["line_gap"]
        if prev is not None and g is not None and prev[1] is not None and prev[1] < 0 <= g:
            return brentq(lambda x: flat_chain(h, yf, x, pip, zw, mode, G)["line_gap"], prev[0], m)
        prev = (m, g)
    return None


def wrist_height_touch(h, yf, mcp, pip, mode, G):
    f = lambda z: flat_chain(h, yf, mcp, pip, z, mode, G)["line_gap"]
    try:
        if f(0.0) >= 0:
            return 0.0
        return brentq(f, 0.0, 60.0)
    except Exception:
        return None


def thumb_pad(h, W, phi_deg, theta_deg):
    """Thumb pad centre (|X|, Y, Z in the palm plane) for abduction theta from the hand axis."""
    p = math.radians(phi_deg); t = math.radians(theta_deg)
    dist = h["s"] * 19.0 + h["ray"] * math.cos(t); lat = h["s"] * 30.0 + h["ray"] * math.sin(t)
    return lat, W[0] - dist * math.cos(p), W[1] + dist * math.sin(p)


def abduction_to_touch(h, W, phi_deg, face_y):
    need = (W[0] - (face_y + h["rpad"])) / math.cos(math.radians(phi_deg))
    c = (need - h["s"] * 19.0) / h["ray"]
    if c >= 1.0:
        return 0.0
    if c <= -1.0:
        return None
    return math.degrees(math.acos(c))


def thumb_case(h, W, phi_deg, face_y, face_x_out, classify):
    out = {}
    for th in (30.0, 45.0, 48.0, 60.0):
        x, y, z = thumb_pad(h, W, phi_deg, th)
        out[f"abd{int(th)}"] = dict(x=x, y=y, z_palm_plane=z, centre_in_front_of_face=face_y - y,
                                    skin_in_front_of_face=face_y + h["rpad"] - y, over=classify(x, y))
    need = abduction_to_touch(h, W, phi_deg, face_y)
    out["abduction_to_touch_deg"] = need
    if need is not None:
        x, _, z = thumb_pad(h, W, phi_deg, need)
        out["x_at_touch"] = x; out["z_palm_plane_at_touch"] = z; out["x_past_outer_flat_end"] = x - face_x_out
    return out


def mu_needed(H, V, th_deg):
    """Palm pushes the block with H toward the opponent and V down, on a surface whose tangent is inclined th
    (descending toward the player). Normal N = H sin th + V cos th, tangential T = H cos th - V sin th; no slip
    needs mu >= T / N."""
    t = math.radians(th_deg)
    return (H * math.cos(t) - V * math.sin(t)) / (H * math.sin(t) + V * math.cos(t))


def v_needed(H, mu, th_deg):
    t = math.radians(th_deg)
    return H * (math.cos(t) - mu * math.sin(t)) / (math.sin(t) + mu * math.cos(t))


CLAIM_GAP = {   # K-38 claimed palm-to-block gaps (mm) at PIP 45 / 60 / 75
    "F5":  {90: (0.1, -0.1, 0.0), 85: (0.0, -0.1, -0.1), 80: (-0.1, 0.1, 0.0), 75: (2.1, 0.3, 0.0)},
    "M5":  {90: (0.0, 0.1, 0.1), 85: (0.0, 0.0, 0.1), 80: (2.3, 0.9, 0.1), 75: (5.8, 2.9, 2.3)},
    "M50": {90: (0.4, 0.9, 0.3), 85: (3.8, 2.9, 2.5), 80: (7.3, 4.8, 4.7), 75: (10.8, 7.8, 6.8)},
    "M95": {90: (5.9, 5.2, 5.1), 85: (9.4, 7.2, 7.2), 80: (13.0, 9.8, 9.4), 75: (16.5, 13.3, 11.5)},
}
CLAIM_HEEL_PIP = {"F5": (40.5, 53, 62.5, 71), "M5": (52.5, 62, 69, 76), "M50": (64, 71, 76, 81), "M95": (72, 77, 81.5, 85.5)}
CLAIM_KNUCKLE = {"F5": 29.8, "M5": 34.1, "M50": 39.8, "M95": 45.8}
PIPS = (45.0, 60.0, 75.0)


def main():
    R = dict(tolerances=TOL, build_py_parameters=PARAM, v18_folder=str(V18))
    fa = trimesh.load_mesh(ASM / "compact_frame_a.stl"); fb = trimesh.load_mesh(ASM / "compact_frame_b.stl")
    ca = trimesh.load_mesh(ASM / "adjustable_crimp_a.stl"); cb = trimesh.load_mesh(ASM / "adjustable_crimp_b.stl")
    sl = trimesh.load_mesh(ASM / "low_captured_sled.stl")

    # ---------------- palm profile at X = 0
    palm = {}
    for letter, mesh, sy in (("b", fb, 1), ("a", fa, -1)):
        loops = section_loops(mesh, [0.0, 0, 0], [1, 0, 0])
        loops = [np.column_stack((sy * l[:, 0], l[:, 1])) for l in loops]
        cand = [l for l in loops if l[:, 1].max() > 30 and l[:, 0].max() > 100]
        palm[letter] = palm_profile(cand[0])
    pb = palm["b"]
    tri_b, n_b = tri_data(fb)
    crest_x = tri_b[tri_b[:, :, 2].max(axis=1) > pb["crest_top_yz"][1] - 1e-3][:, :, 0]
    pb["crest_x_range"] = [float(crest_x.min()), float(crest_x.max())]
    block_poly = Polygon(pb.pop("polygon")); palm["a"].pop("polygon")
    R["palm_profile_x0"] = palm
    print("=== PALM PROFILE at X = 0 (frame B; frame A mirrored gives the same unless shown) ===")
    for k in ("inner_wall_y", "inner_wall_flat_z", "crest_radius", "crest_centre", "crest_sweep_deg", "crest_top_yz",
              "slope_upper_yz", "slope_lower_yz", "slope_length", "slope_angle_deg", "wrist_radius", "wrist_centre",
              "wrist_sweep_deg", "rear_face_y", "rear_face_flat_z", "crest_x_range", "crest_fit_resid", "wrist_fit_resid"):
        print(f"  {k:22s} B {np.round(np.asarray(pb[k], float), 4).tolist()}   A {np.round(np.asarray(palm['a'].get(k, np.nan), float), 4).tolist()}")
    print("  build.py: front y", round(PARAM["palm_front_y_mm (68, derived)"], 4), " planar length",
          round(PARAM["palm_planar_tangent_length_mm (73, derived)"], 4), " crest top 33.8, radii 2.0 / 2.0, rear 133")

    # ---------------- thumb rests (all four)
    thumbs = {}
    for letter, mesh, sy in (("a", fa, -1), ("b", fb, 1)):
        for sx in (1, -1):
            thumbs[f"{letter}{'+' if sx > 0 else '-'}x"] = thumb_rest(mesh, sx, sy)
    ref = thumbs["b+x"]
    window_poly = ref.get("_window_poly"); material = ref.get("_material_z7")
    for v in thumbs.values():
        v.pop("_window_poly", None); v.pop("_material_z7", None)
    R["thumb_rests"] = thumbs
    print("\n=== THUMB RESTS (canonical frame; four rests) ===")
    for k, v in thumbs.items():
        print(f"  [{k}] contact plane y'={v['contact_plane_y']:.4f}  outer x'={v['outer_x']:.4f}  top z={v['wall_top_z']:.4f}")
        print(f"       contact face (all coplanar player-facing triangles outboard of the palm): {v['contact_face']}")
        print(f"       x-extent at z=0.75/7/13.25: {v['contact_face_x_at_z']}")
        print(f"       z-extent at x'=60/75/100/112/116.5: {v['contact_face_z_at_x']}")
        print(f"       build.py check target 58..115.5 x 1.5..12.5 covered: {v['build_check_target_covered_mm2']} mm2 of 632.5; palm rear face ends x'={v['palm_rear_face_on_same_plane_x_max']}")
        print(f"       front face planes found {v['front_face_planes_found']}; front face {v['front_face']}; x at z=7 {v['front_face_x_at_z7']}; z at x'=75 {v['front_face_z_at_x75']}")
        print(f"       outer end face {v['outer_end_face']}; y at z=7/13.25 {v['outer_end_y_at_z']}")
        print(f"       top flat y at x'=75/112 {v['top_flat_y_at_x']}")
        print(f"       section x'=75  {jd(v['section_x75'])}")
        print(f"       section x'=112 {jd(v['section_x112'])}")
        print(f"       window z=7 {v['window_z7']}  window z=0.4 {v['window_z0p4']}")

    # ---------------- grips and sled
    gb = grip(cb, 1); ga = grip(ca, -1); sd = sled(sl)
    R["grip_b"] = gb; R["grip_a"] = ga; R["sled"] = sd
    print("\n=== GRIP B at the exported position (grip A mirrored in brackets) ===")
    for k in ("finger_face_y", "terminal_face_y", "tail_end_y", "top_z", "deck_z", "hold_centre_y", "bar_depth", "ledge_height"):
        print(f"  {k:18s} {gb[k]:.4f}   [{ga[k]:.4f}]")
    for k in ("finger_face_flat", "top_flat", "deck", "top_far_corner", "top_near_corner", "teeth"):
        print(f"  {k:18s} {jd(gb.get(k))}")
    print("=== SLED ===", jd(sd))

    y_rear = pb["rear_face_y"]; y_wall = pb["inner_wall_y"]; crest_y = float(pb["crest_top_yz"][0]); crest_z = float(pb["crest_top_yz"][1])
    y_thumb = ref["contact_plane_y"]; bridge = max(sd["bridge_face_y"])
    settings = []
    for hp in (50, 55, 60, 65):
        sh = hp - gb["hold_centre_y"]
        yf = gb["finger_face_y"] + sh; yt = gb["terminal_face_y"] + sh
        teeth = [round(tt["centre_y"] + sh, 3) for tt in gb["teeth"]]
        settings.append(dict(hold_centre=hp, finger_face_y=yf, terminal_face_y=yt,
                             reach_finger_face_to_wrist_edge=y_rear - yf, finger_face_to_crest_top=crest_y - yf,
                             finger_face_to_inner_wall=y_wall - yf, terminal_face_to_inner_wall=y_wall - yt,
                             thumb_face_behind_finger_face=y_thumb - yf, thumb_face_behind_terminal_face=y_thumb - yt,
                             tail_gap_to_centre_bridge=gb["tail_end_y"] + sh - bridge,
                             teeth_centres_y=teeth, teeth_sit_in_notches=all(any(abs(c - nn) < 1e-3 for nn in sd["notch_centres_y"]) for c in teeth)))
    R["settings"] = settings
    R["crimp_top_below_crest"] = crest_z - gb["top_z"]
    print("\n=== FOUR SETTINGS (grip mesh shifted by hold centre - exported centre) ===")
    for s in settings:
        print("  ", jd(s))
    print(f"  crimp top {gb['top_z']:.4f}, palm crest {crest_z:.4f}: difference {crest_z - gb['top_z']:.4f}")

    # geometry handed to the hand model (all measured above)
    G = dict(C1=np.asarray(pb["crest_centre"]), r1=pb["crest_radius"], C2=np.asarray(pb["wrist_centre"]), r2=pb["wrist_radius"],
             y_rear=y_rear, crimp_top=gb["top_z"], deck_z=gb["deck_z"], crimp_r=gb["top_far_corner"]["radius"])
    lo = np.asarray(pb["slope_lower_yz"]); hi = np.asarray(pb["slope_upper_yz"])
    G["TAB"] = np.array([lo[0] + lo[1], 0.0])     # where the 45 degree slope line meets the table
    Lt = pb["slope_length"]
    YF = {int(round(s["reach_finger_face_to_wrist_edge"])): s["finger_face_y"] for s in settings}
    REACH = (90, 85, 80, 75)

    def classify(x, y):
        pt = Point(x, y)
        if material is not None and material.contains(pt):
            if x <= 57.0:
                return "frame body"
            return "wall" if y >= ref["front_face_plane_y"] else "brace or root"
        if window_poly is not None and window_poly.contains(pt):
            return "open window"
        return "clear of the part"

    # ---------------- K-37 statics
    K37 = {}
    K37["mu_slope_45"] = {V: mu_needed(400, V, 45.0) for V in (100, 190)}
    th_from_clear = {c: 45.0 - math.degrees(math.asin(c / Lt)) for c in (7.8, 11.6)}
    K37["crest_pitch_from_claimed_wrist_edge_clearance_deg"] = th_from_clear
    K37["clearance_formula"] = "clearance = planar slope length x sin(45 - pitch)"
    inv = {}
    for V, mus in ((100, (1.17, 1.66)), (190, (0.78, 1.09))):
        for mu in mus:
            inv[f"V{V}_mu{mu}"] = brentq(lambda t: mu_needed(400, V, t) - mu, 1.0, 44.0)
    K37["crest_pitch_from_claimed_friction_deg"] = inv
    K37["mu_at_clearance_pitches"] = {round(t, 2): {V: mu_needed(400, V, t) for V in (100, 190)} for t in th_from_clear.values()}
    K37["down_force_N_for_400_push"] = {round(t, 2): {mu: v_needed(400, mu, t) for mu in (0.3, 0.5, 0.8)} for t in list(th_from_clear.values()) + [26.5]}
    K37["crest_pressure_claim_check_kPa"] = {f"{F}N_band{w}": 1000.0 * F / (88.0 * w) for F in (200, 400) for w in (4, 8)}
    band = {}
    for t in th_from_clear.values():
        n = upv(math.radians(t)); u = -dirv(math.radians(t))
        for dlt in (0.5, 1.0, 2.0, 3.0):
            P0 = G["C1"] + (G["r1"] - dlt) * n
            chord = block_poly.intersection(LineString([tuple(P0 - 60 * u), tuple(P0 + 60 * u)]))
            near = min(parts_of(chord), key=lambda s: s.distance(Point(*P0)))
            band[f"pitch{t:.1f}_indent{dlt}"] = near.length
    K37["crest_band_width_mm_vs_indentation"] = band
    K37["heel_wrist_edge_from_table_along_slope"] = lo[1] * math.sqrt(2.0)
    K37["heel_crest_tangent_from_table_along_slope"] = hi[1] * math.sqrt(2.0)
    K37["heel_pressure_kPa"] = {f"V{V}_{nm}": 1000.0 * math.sqrt(0.5) * (400 + V) / (bw * Lt)
                                for V in (100, 190) for nm, bw in (("wrist_breadth_67.8", 67.8), ("hand_breadth_88", 88.0))}
    K37["implied_Lmw_from_claimed_knuckle_heights"] = {k: (v + gb["top_z"]) * math.sqrt(2.0) for k, v in CLAIM_KNUCKLE.items()}
    K37["knuckle_skin_above_crimp_top_wrist_on_table"] = {k: dict(Lmw=HANDS[k]["Lmw"], mine=HANDS[k]["Lmw"] * math.sqrt(0.5) - gb["top_z"],
                                                                  mine_brief_Lmw=ALT_LMW[k] * math.sqrt(0.5) - gb["top_z"], claimed=CLAIM_KNUCKLE[k]) for k in ORDER}
    K37["forearm_rise_deg_for_wrist_17_and_30"] = {17: 45.0 - 17.0, 30: 45.0 - 30.0}
    K37["wrist_above_elbow_mm_for_17_and_30"] = {k: {a: (HANDS[k]["fh"] - HANDS[k]["HL"]) * math.sin(math.radians(45.0 - a)) for a in (17, 30)}
                                                 for k in ORDER if HANDS[k]["fh"]}
    K37["flattest_touching_pitch_deg_wrist_on_table"] = {
        k: math.degrees(brentq(lambda p: HANDS[k]["Lmw"] * math.sin(p) - (G["C1"][1] + G["r1"] * math.cos(p)), 0.01, 1.2)) for k in ORDER}
    heel = {}
    for mode in ("deck", "wrap45"):
        for k in ORDER:
            row = {}
            for rch in REACH:
                r = heel_posture(HANDS[k], YF[rch], 0.0, mode, G)
                row[rch] = {kk: vv for kk, vv in r.items() if kk != "W"}
            heel[f"{mode}_{k}"] = row
    K37["heel_posture_two_link"] = heel
    # heel literally on the slope: heel pad (10 mm distal of the crease) at mid slope
    s_mid = (K37["heel_wrist_edge_from_table_along_slope"] + K37["heel_crest_tangent_from_table_along_slope"]) / 2 - 10.0
    K37["heel_pad_mid_slope_variant"] = {k: {rch: {kk: vv for kk, vv in heel_posture(HANDS[k], YF[rch], s_mid, "deck", G).items() if kk != "W"}
                                             for rch in REACH} for k in ORDER}
    K37["heel_pad_mid_slope_crease_height"] = s_mid * math.sqrt(0.5)
    R["K37"] = K37
    print("\n=== K-37 statics and heel posture ===")
    for k in ("mu_slope_45", "crest_pitch_from_claimed_wrist_edge_clearance_deg", "crest_pitch_from_claimed_friction_deg",
              "mu_at_clearance_pitches", "down_force_N_for_400_push", "crest_pressure_claim_check_kPa",
              "crest_band_width_mm_vs_indentation", "heel_wrist_edge_from_table_along_slope", "heel_crest_tangent_from_table_along_slope",
              "heel_pressure_kPa", "implied_Lmw_from_claimed_knuckle_heights", "knuckle_skin_above_crimp_top_wrist_on_table",
              "forearm_rise_deg_for_wrist_17_and_30", "wrist_above_elbow_mm_for_17_and_30", "flattest_touching_pitch_deg_wrist_on_table",
              "heel_pad_mid_slope_crease_height"):
        print(f"  {k}: {jd(K37[k])}")
    print("  heel posture, wrist crease on the table, palm on the slope line: PIP / MCP / DIP flexion by reach 90,85,80,75")
    for key, row in heel.items():
        cells = []
        for rch in REACH:
            r = row[rch]
            cells.append(f"{r['pip']:.1f}/{r['mcp']:.1f}/{r['dip']:.1f}" if r["ok"] else f"short {r['short_by']:.1f}")
        print(f"    {key:12s} " + "  ".join(cells) + f"   claimed PIP {CLAIM_HEEL_PIP[key.split('_')[1]]}")
    print("  variant: heel pad at mid slope (crease %.1f above the table): knuckle skin above crimp top, PIP" % K37["heel_pad_mid_slope_crease_height"])
    for k in ORDER:
        row = K37["heel_pad_mid_slope_variant"][k]
        print(f"    {k:4s} knuckle +{row[90]['knuckle_skin_above_crimp_top']:.1f}  " +
              "  ".join((f"{row[r]['pip']:.1f}" if row[r]["ok"] else f"short {row[r]['short_by']:.1f}") for r in REACH))

    # ---------------- K-38 flat posture
    K38 = {}
    cells = sum(1 for k in ORDER for r in REACH for g in CLAIM_GAP[k][r] if g <= 1.0)
    K38["claimed_cells_within_1mm"] = cells
    ext = {}
    for k in ("M50", "M95"):
        for i, pip in enumerate(PIPS):
            g90, g85 = CLAIM_GAP[k][90][i], CLAIM_GAP[k][85][i]
            ext[f"{k}_pip{int(pip)}"] = 90.0 + g90 / ((g85 - g90) / 5.0)
    K38["extrapolated_reach_from_claimed_table"] = ext
    K38["claimed_gap_per_5mm_reach_M50"] = {int(p): [round(CLAIM_GAP["M50"][b][i] - CLAIM_GAP["M50"][a][i], 2) for a, b in ((90, 85), (85, 80), (80, 75))] for i, p in enumerate(PIPS)}
    K38["claimed_gap_M95_minus_M50_at_90"] = {int(p): round(CLAIM_GAP["M95"][90][i] - CLAIM_GAP["M50"][90][i], 2) for i, p in enumerate(PIPS)}
    touch = {}; gaps = {}
    for mode in ("deck", "wrap45"):
        for k in ORDER:
            for rch in REACH:
                for pip in PIPS:
                    mt = mcp_touch(HANDS[k], YF[rch], pip, 0.0, mode, G)
                    d = dict(mcp_touch=mt)
                    if mt is not None:
                        r = flat_chain(HANDS[k], YF[rch], mt, pip, 0.0, mode, G)
                        d.update(phi=r["phi"], q=r["q_behind_knuckle"], wrist_behind_frame_end=r["wrist_behind_frame_end"],
                                 dip=r["dip"], wrist_edge_clearance=r["wrist_edge_clearance"],
                                 knuckle_skin_above_crimp_top=r["knuckle_skin_above_crimp_top"], Wy=float(r["W"][0]))
                    touch[f"{mode}_{k}_{rch}_{int(pip)}"] = d
                    for mcp in (4.0, 14.0, 24.0):
                        r = flat_chain(HANDS[k], YF[rch], mcp, pip, 0.0, mode, G)
                        if r is None:
                            gaps[f"{mode}_{k}_{rch}_{int(pip)}_mcp{int(mcp)}"] = None; continue
                        gaps[f"{mode}_{k}_{rch}_{int(pip)}_mcp{int(mcp)}"] = dict(
                            gap=r["line_gap"], crest_under=r["crest_under"], phi=r["phi"], q=r["q_behind_knuckle"],
                            wrist_lift_when_resting=wrist_height_touch(HANDS[k], YF[rch], mcp, pip, mode, G) if r["line_gap"] < 0 else 0.0)
    K38["mcp_at_which_palm_just_touches"] = touch; K38["gap_at_fixed_mcp"] = gaps
    # one-point comparison: same joint angles for every hand, set so the 50th male just touches at reach 90
    onept = {}
    for mode in ("deck", "wrap45"):
        for i, pip in enumerate(PIPS):
            m0 = touch[f"{mode}_M50_90_{int(pip)}"]["mcp_touch"]
            if m0 is None:
                continue
            tab = {}
            for k in ORDER:
                tab[k] = {}
                for rch in REACH:
                    r = flat_chain(HANDS[k], YF[rch], m0, pip, 0.0, mode, G)
                    tab[k][rch] = None if r is None else dict(mine=max(0.0, r["line_gap"]), claimed=max(0.0, CLAIM_GAP[k][rch][i]), raw=r["line_gap"], crest_under=r["crest_under"])
            onept[f"{mode}_pip{int(pip)}_mcp{m0:.1f}"] = tab
    K38["same_angles_for_all_hands_M50_touching_at_90"] = onept
    # sensitivities about the 50th male, reach 90, PIP 60, deck
    m0 = touch["deck_M50_90_60"]["mcp_touch"]; base = flat_chain(HANDS["M50"], YF[90], m0, 60.0, 0.0, "deck", G)["line_gap"]
    sens = dict(base_mcp=m0)
    sens["per_deg_mcp"] = (flat_chain(HANDS["M50"], YF[90], m0 + 5, 60.0, 0.0, "deck", G)["line_gap"] - flat_chain(HANDS["M50"], YF[90], m0 - 5, 60.0, 0.0, "deck", G)["line_gap"]) / 10.0
    sens["per_deg_pip"] = (flat_chain(HANDS["M50"], YF[90], m0, 65.0, 0.0, "deck", G)["line_gap"] - flat_chain(HANDS["M50"], YF[90], m0, 55.0, 0.0, "deck", G)["line_gap"]) / 10.0
    sens["per_mm_less_reach"] = (flat_chain(HANDS["M50"], YF[85], m0, 60.0, 0.0, "deck", G)["line_gap"] - base) / 5.0
    sens["per_mm_wrist_height"] = (flat_chain(HANDS["M50"], YF[90], m0, 60.0, 10.0, "deck", G)["line_gap"] - base) / 10.0
    sens["wrap45_instead_of_deck"] = flat_chain(HANDS["M50"], YF[90], m0, 60.0, 0.0, "wrap45", G)["line_gap"] - base
    alt = dict(HANDS["M50"]); alt["Lmw"] = ALT_LMW["M50"]
    sens["brief_Lmw_97.5_instead_of_95"] = flat_chain(alt, YF[90], m0, 60.0, 0.0, "deck", G)["line_gap"] - base
    sens["M95_minus_M50_same_angles"] = flat_chain(HANDS["M95"], YF[90], m0, 60.0, 0.0, "deck", G)["line_gap"] - base
    sens["per_mm_hand_length_M50_to_M95"] = sens["M95_minus_M50_same_angles"] / (210.0 - 193.0)
    K38["sensitivity_about_M50_reach90_pip60"] = sens
    R["K38"] = K38
    print("\n=== K-38 flat posture (wrist crease on the table, palm straight, DIP at the grip) ===")
    print(f"  claimed cells within 1 mm: {cells} (K-36 says 22 touching postures)")
    print(f"  extrapolated reach from the claimed table: {jd(ext)}")
    print(f"  claimed gap per 5 mm less reach (50th male): {K38['claimed_gap_per_5mm_reach_M50']}; claimed 95th minus 50th at 90: {K38['claimed_gap_M95_minus_M50_at_90']}")
    for mode in ("deck", "wrap45"):
        print(f"  [{mode}] MCP flexion at which the palm just touches / palm pitch / crest behind knuckle line / wrist crease behind frame end; PIP 45, 60, 75")
        for k in ORDER:
            for rch in REACH:
                cs = []
                for pip in PIPS:
                    d = touch[f"{mode}_{k}_{rch}_{int(pip)}"]
                    cs.append("none" if d["mcp_touch"] is None else f"{d['mcp_touch']:.1f}/{d['phi']:.1f}/{d['q']:.1f}/{d['wrist_behind_frame_end']:.1f}")
                print(f"    {k:4s} reach {rch}: " + "   ".join(cs))
        print(f"  [{mode}] gap (mm, negative = rests on the crest, wrist lifts) at MCP 4 / 14 / 24; PIP 45, 60, 75")
        for k in ORDER:
            for rch in REACH:
                cs = []
                for pip in PIPS:
                    vals = []
                    for mcp in (4, 14, 24):
                        g = gaps[f"{mode}_{k}_{rch}_{int(pip)}_mcp{mcp}"]
                        vals.append("na" if g is None else f"{g['gap']:.1f}")
                    cs.append("/".join(vals))
                print(f"    {k:4s} reach {rch}: " + "   ".join(cs))
    print("  same joint angles for all hands, set so the 50th male just touches at reach 90: mine | claimed")
    for key, tab in onept.items():
        print(f"    {key}")
        for k in ORDER:
            print(f"      {k:4s} " + "  ".join(("na" if tab[k][r] is None else f"{tab[k][r]['mine']:.1f}|{tab[k][r]['claimed']:.1f}") for r in REACH))
    print(f"  sensitivities: {jd(sens)}")

    # ---------------- K-36 thumb
    K36 = {}
    face_x_out = ref["contact_face_x_at_z"][7.0][-1][1] if ref["contact_face_x_at_z"][7.0] else None
    flat_x_end = 115.5
    K36["patch_cm2_and_kPa_at_110N"] = {k: dict(ip_breadth=HANDS[k]["tip"], patch_cm2=HANDS[k]["tip"] * 11.0 / 100.0,
                                                kPa=110.0 / (HANDS[k]["tip"] * 11.0) * 1000.0,
                                                patch_cm2_14mm=HANDS[k]["tip"] * 14.0 / 100.0) for k in ORDER}
    K36["flat_height_needed_for_5cm2_mm"] = {k: 500.0 / HANDS[k]["tip"] for k in ORDER}
    # (i) my own flat postures: palm just touching, wrist on the table
    mine = {}
    for mode in ("deck", "wrap45"):
        for k in ORDER:
            rows = []
            for rch in REACH:
                for pip in PIPS:
                    d = touch[f"{mode}_{k}_{rch}_{int(pip)}"]
                    if d["mcp_touch"] is None:
                        continue
                    tc = thumb_case(HANDS[k], np.array([d["Wy"], 0.0]), d["phi"], y_thumb, flat_x_end, classify)
                    tc.update(reach=rch, pip=pip, wrist_behind_frame_end=d["wrist_behind_frame_end"], phi=d["phi"])
                    rows.append(tc)
            mine[f"{mode}_{k}"] = rows
    K36["flat_my_postures"] = mine
    # (ii) the cluster's own wrist-crease range, palm tangent to the crest
    theirs = {}
    for behind in (32.7, 72.5):
        for zw in (0.0, 14.0):
            Wp = np.array([y_rear + behind, zw]); v = G["C1"] - Wp
            phi = math.degrees(math.atan2(v[1], -v[0]) + math.asin(G["r1"] / np.linalg.norm(v)))
            for k in ORDER:
                tc = thumb_case(HANDS[k], Wp, phi, y_thumb, flat_x_end, classify); tc.update(phi=phi)
                theirs[f"behind{behind}_zw{zw}_{k}"] = tc
    K36["flat_cluster_wrist_range"] = theirs
    # (iii) heel posture: crease on the table on the slope line
    K36["heel_posture"] = {k: thumb_case(HANDS[k], G["TAB"], 45.0, y_thumb, flat_x_end, classify) for k in ORDER}
    R["K36"] = K36
    print("\n=== K-36 thumb (planar thumb of v04 report 10 section 2.4) ===")
    print(f"  patch on the 11.0 mm flat and pressure at 110 N: {jd(K36['patch_cm2_and_kPa_at_110N'])}")
    print(f"  flat height needed for 5 cm2: {jd(K36['flat_height_needed_for_5cm2_mm'])}")

    def rng(rows, f):
        vals = [f(r) for r in rows if f(r) is not None]
        return "none" if not vals else f"{min(vals):.1f} to {max(vals):.1f}"
    for key, rows in mine.items():
        if not rows:
            print(f"  my flat postures {key}: no touching posture"); continue
        nreach = sum(1 for r in rows if r["abduction_to_touch_deg"] is not None)
        print(f"  my flat postures {key} ({len(rows)}): wrist behind end {rng(rows, lambda r: r['wrist_behind_frame_end'])}; pad centre Y at 48 deg {rng(rows, lambda r: r['abd48']['y'])}, |X| {rows[0]['abd48']['x']:.1f}; "
              f"skin in front of the face at 30/45/48/60 deg: {rng(rows, lambda r: r['abd30']['skin_in_front_of_face'])} / {rng(rows, lambda r: r['abd45']['skin_in_front_of_face'])} / "
              f"{rng(rows, lambda r: r['abd48']['skin_in_front_of_face'])} / {rng(rows, lambda r: r['abd60']['skin_in_front_of_face'])}; abduction to touch {rng(rows, lambda r: r['abduction_to_touch_deg'])} ({nreach} of {len(rows)} reachable under 90); "
              f"|X| at touch {rng(rows, lambda r: r.get('x_at_touch'))}; Z in palm plane at 48 deg {rng(rows, lambda r: r['abd48']['z_palm_plane'])}; over at 48 deg: {sorted(set(r['abd48']['over'] for r in rows))}")
    for key, tc in theirs.items():
        print(f"  cluster wrist range {key}: pitch {tc['phi']:.1f}; pad Y at 48 deg {tc['abd48']['y']:.1f} (|X| {tc['abd48']['x']:.1f}, Z {tc['abd48']['z_palm_plane']:.1f}); skin in front {tc['abd48']['skin_in_front_of_face']:.1f}; "
              f"at 60 deg {tc['abd60']['skin_in_front_of_face']:.1f}; abduction to touch {tc['abduction_to_touch_deg']}; |X| at touch {tc.get('x_at_touch')}")
    for k, tc in K36["heel_posture"].items():
        print(f"  heel posture {k}: pad at 48 deg Y {tc['abd48']['y']:.1f} |X| {tc['abd48']['x']:.1f} Z(palm plane) {tc['abd48']['z_palm_plane']:.1f}; skin in front {tc['abd48']['skin_in_front_of_face']:.1f}; "
              f"abduction to touch {tc['abduction_to_touch_deg']}; over: {tc['abd48']['over']}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(jd(R), indent=1), encoding="utf-8")
    print("\nraw numbers written to", OUT)


def summary():
    """Second pass, no measurement: reads the raw numbers main() wrote and prints the ranges, counts and
    comparisons quoted in verify_M7.md."""
    R = json.loads(OUT.read_text(encoding="utf-8"))
    reach = (90, 85, 80, 75); pips = (45, 60, 75)
    T = R["K38"]["mcp_at_which_palm_just_touches"]; GF = R["K38"]["gap_at_fixed_mcp"]
    groups = [(k, [k]) for k in ORDER] + [("F5..M50", ORDER[:3]), ("all", ORDER)]

    def rg(v, nd=1):
        v = [x for x in v if x is not None]
        return "none" if not v else f"{min(v):.{nd}f} to {max(v):.{nd}f}"

    print("=== flat touching postures: straight palm line just touching the crest, wrist crease on the table ===")
    print("  'palm' = the crest lies behind the knuckle line (q >= 0); only these are used below. 'finger' = the crest lies in")
    print("  front of the knuckle line, under the proximal phalanx. 'none' = no MCP angle between -45 and 90 at which the line")
    print("  goes from inside the crest to clear of it (for the small hands it stays inside: the palm rests on the crest, wrist lifted).")
    palm = {}
    for mode in ("deck", "wrap45"):
        for grp, hands in groups:
            cells = [T[f"{mode}_{k}_{r}_{p}"] for k in hands for r in reach for p in pips]
            found = [x for x in cells if x["mcp_touch"] is not None]
            rows = [x for x in found if x["q"] >= 0.0]
            palm[(mode, grp)] = rows
            print(f"  {mode:6s} {grp:8s} palm {len(rows):2d} finger {len(found) - len(rows):2d} none {len(cells) - len(found):2d} | MCP {rg([x['mcp_touch'] for x in rows])} | "
                  f"pitch {rg([x['phi'] for x in rows])} | crest behind knuckle line {rg([x['q'] for x in rows])} | wrist crease behind frame end {rg([x['wrist_behind_frame_end'] for x in rows])} | "
                  f"wrist-edge clearance {rg([x['wrist_edge_clearance'] for x in rows])} | DIP {rg([x['dip'] for x in rows])} | knuckle skin above crimp top {rg([x['knuckle_skin_above_crimp_top'] for x in rows])}")

    print("\n=== crest statics for a 400 N push H with down-force V on a palm pitched th ===")
    print("    N = H sin th + V cos th, T = H cos th - V sin th, friction needed = T / N;")
    print("    with friction mu given: V = H (cos th - mu sin th) / (sin th + mu cos th), N = H / (sin th + mu cos th)")
    cl = R["K37"]["crest_pitch_from_claimed_wrist_edge_clearance_deg"]
    cases = [(f"cluster, from its {k} mm wrist-edge clearance", float(v)) for k, v in cl.items()]
    for mode in ("deck", "wrap45"):
        ph = [x["phi"] for x in palm[(mode, "all")]]
        cases += [(f"my steepest touching posture ({mode})", max(ph)), (f"my flattest touching posture ({mode})", min(ph))]
    stat = []
    for nm, th in cases:
        t = math.radians(th)
        A = {V: (mu_needed(400.0, V, th), 400.0 * math.sin(t) + V * math.cos(t)) for V in (100.0, 190.0)}
        B = {mu: (v_needed(400.0, mu, th), 400.0 / (math.sin(t) + mu * math.cos(t))) for mu in (0.3, 0.5, 0.8)}
        stat.append((A, B))
        print(f"  {nm:46s} pitch {th:5.2f}: friction needed {A[100.0][0]:.2f} / {A[190.0][0]:.2f} with 100 / 190 N down (normal load {A[100.0][1]:.0f} / {A[190.0][1]:.0f} N); "
              f"down-force at friction 0.3 / 0.5 / 0.8: {B[0.3][0]:.0f} / {B[0.5][0]:.0f} / {B[0.8][0]:.0f} N (normal load {B[0.3][1]:.0f} / {B[0.5][1]:.0f} / {B[0.8][1]:.0f} N)")
    nA = [a[V][1] for a, _ in stat[:2] for V in (100.0, 190.0)]; nB = [b[mu][1] for _, b in stat[:2] for mu in (0.3, 0.5, 0.8)]
    for lab, nn in (("down-force 100 to 190 N, friction as needed", nA), ("friction 0.3 to 0.8, down-force as needed", nB)):
        print(f"  crest normal pressure over the cluster's two pitches, 400 N push, {lab}: normal load {min(nn):.0f} to {max(nn):.0f} N; "
              f"on 88 x 8 mm {1000 * min(nn) / 704:.0f} to {1000 * max(nn) / 704:.0f} kPa; on 88 x 4 mm {1000 * min(nn) / 352:.0f} to {1000 * max(nn) / 352:.0f} kPa")

    print("\n=== K-38: my gap with one MCP angle for every hand against the claimed table (a negative gap counts as 0 = touching) ===")
    print("  claimed: folds (of 3) within 1 mm at reach 90/85/80/75:",
          {k: "/".join(str(sum(1 for g in CLAIM_GAP[k][r] if g <= 1.0)) for r in reach) for k in ORDER})
    for mode in ("deck", "wrap45"):
        for mcp in (4, 14, 24):
            d = []; fing = 0; same = 0; mine_touch = {}
            for k in ORDER:
                per = []
                for r in reach:
                    n1 = 0
                    for i, p in enumerate(pips):
                        g = GF[f"{mode}_{k}_{r}_{p}_mcp{mcp}"]
                        if g is None:
                            continue
                        m = max(0.0, g["gap"]); c = max(0.0, CLAIM_GAP[k][r][i])
                        d.append(m - c); fing += g["crest_under"] == "finger"; same += (m <= 1.0) == (c <= 1.0); n1 += m <= 1.0
                    per.append(str(n1))
                mine_touch[k] = "/".join(per)
            ad = [abs(x) for x in d]
            print(f"  {mode:6s} MCP {mcp:2d}: {len(d)} cells; largest difference {max(ad):.1f} mm, mean absolute {sum(ad) / len(ad):.1f}, mean signed {sum(d) / len(d):+.1f}; "
                  f"same side of 1 mm in {same}; crest under the finger in {fing}; folds within 1 mm at reach 90/85/80/75: {mine_touch}")
    print("  reach at which my gap is zero (straight-line fit over the four settings) at PIP 45 / 60 / 75, and the gap change per mm of reach:")
    for mode in ("deck", "wrap45"):
        for mcp in (4, 14, 24):
            cs = []
            for k in ORDER:
                vals = []; sl = []
                for p in pips:
                    gs = [GF[f"{mode}_{k}_{r}_{p}_mcp{mcp}"] for r in reach]
                    if any(g is None for g in gs):
                        vals.append("na"); continue
                    a1, a0 = np.polyfit(reach, [g["gap"] for g in gs], 1)
                    vals.append(f"{-a0 / a1:.1f}"); sl.append(-a1)
                cs.append(f"{k} {' / '.join(vals)} ({rg(sl, 2)} mm per mm)")
            print(f"    {mode:6s} MCP {mcp:2d}: " + "; ".join(cs))
    per_deg = []; dw = []
    for k in ORDER:
        for r in reach:
            for p in pips:
                for mode in ("deck", "wrap45"):
                    g = [GF[f"{mode}_{k}_{r}_{p}_mcp{m}"] for m in (4, 14, 24)]
                    if all(x is not None for x in g):
                        per_deg += [(g[1]["gap"] - g[0]["gap"]) / 10.0, (g[2]["gap"] - g[1]["gap"]) / 10.0]
                for m in (4, 14, 24):
                    gw, gd = GF[f"wrap45_{k}_{r}_{p}_mcp{m}"], GF[f"deck_{k}_{r}_{p}_mcp{m}"]
                    if gw is not None and gd is not None:
                        dw.append(gw["gap"] - gd["gap"])
    print(f"  gap change per degree of MCP flexion between 4 and 24 degrees, all cells: {rg(per_deg, 2)} mm")
    print(f"  gap with the fingertip wrapped 45 degrees minus gap with it on the deck, same angles, all cells: {rg(dw)} mm")

    print("\n=== K-36: thumb in my flat touching postures ('palm' postures only) ===")
    M = R["K36"]["flat_my_postures"]; pool = {k: [] for k in ORDER}

    def where(rows, a):
        ys = [r[a]["y"] for r in rows]
        return (f"{sum(1 for y in ys if y < 123.0)} in front of the catch plane, {sum(1 for y in ys if 123.0 <= y <= 133.0)} over the wall, "
                f"{sum(1 for y in ys if y > 133.0)} behind the face")

    def line(name, rows):
        if not rows:
            print(f"  {name:14s} no posture"); return
        ab = [r["abduction_to_touch_deg"] for r in rows]; xt = [r.get("x_at_touch") for r in rows]
        over = {}
        for r in rows:
            over[r["abd48"]["over"]] = over.get(r["abd48"]["over"], 0) + 1
        print(f"  {name:14s} n {len(rows):2d} | pad centre at 48 deg: |X| {rg([r['abd48']['x'] for r in rows])}, Y {rg([r['abd48']['y'] for r in rows])}, Z in the palm plane {rg([r['abd48']['z_palm_plane'] for r in rows])} | "
              f"pad skin in front of the face at 30 / 48 / 60 deg: {rg([r['abd30']['skin_in_front_of_face'] for r in rows])} / {rg([r['abd48']['skin_in_front_of_face'] for r in rows])} / {rg([r['abd60']['skin_in_front_of_face'] for r in rows])} | "
              f"abduction to touch {rg(ab)}, over 60 in {sum(1 for x in ab if x is not None and x > 60.0)} | |X| there {rg(xt)}, past 115.5 in {sum(1 for x in xt if x is not None and x > 115.5)}, past 117.0 in {sum(1 for x in xt if x is not None and x > 117.0)} | "
              f"at 30 deg: {where(rows, 'abd30')} | at 48 deg: {where(rows, 'abd48')}; in plan {over}")

    for key, rows in M.items():
        mode, k = key.split("_")
        rows = [r for r in rows if T[f"{mode}_{k}_{r['reach']}_{int(r['pip'])}"]["q"] >= 0.0]
        pool[k] += rows
        line(key, rows)
    for k in ORDER:
        line("both " + k, pool[k])
    line("both F5..M50", pool["F5"] + pool["M5"] + pool["M50"])
    line("both all", [r for k in ORDER for r in pool[k]])
    tr = R["thumb_rests"]["b+x"]
    print(f"\n  thumb face: coplanar area {tr['contact_face']['area']:.3f} mm2 = wall flat 59.0 x 11.0 ({59.0 * 11.0:.1f}) + {tr['contact_face']['area'] - 649.0:.3f} from the clipped brace")


if __name__ == "__main__":
    summary() if SUMMARY else main()
