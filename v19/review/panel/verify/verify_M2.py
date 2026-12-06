"""verify_M2.py: measure skeptic for clusters K-14, K-54, K-17 and K-19 of Crimp Battle v18.

Written from scratch. Reads v18's exported STLs and checks.json in place (read only) and writes one
result file into the scratch folder v19/review/panel/work/verify_M2/. No reviewer script was read.

Run:  python verify_M2.py            (optional argument: the main Crimp Battle folder)

Frames of reference
  world : the assembly STLs. X across, Y along the pull (B at +Y), Z up, millimetres.
  local : the grip's own frame in build.py. For grip B, local Y = world Y - setting (55 as exported).
  print : the print STL. For grip B, print Z = world Z - 11.2.

Names taken from build.py only to know where to look: dovetail_centres_x_mm (29), hold_defaults (55),
hold_positions_mm (50, 55, 60, 65), the release pose of lines 400 to 407. Every dimension reported
below is measured on the meshes, by rays, sections or boolean overlaps written here.
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold, Mesh

HERE = Path(__file__).resolve()
WT = HERE.parents[4]
MAIN = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"C:\Users\rober\Documents\3D Designs\Crimp Battle")
V18 = MAIN / "v18"
OUT = WT / "v19" / "review" / "panel" / "work" / "verify_M2"

SET0 = 55.0                      # setting at which the grips are exported
XC = 29.0                        # rail centre
SETTINGS = (50.0, 55.0, 60.0, 65.0)
F = 1000.0                       # service pull, N
RES = {}


# ------------------------------------------------------------------ helpers
def load(folder, name):
    return trimesh.load_mesh(str(V18 / folder / f"{name}.stl"), process=True)


def solid(t):
    m = Manifold(Mesh(np.asarray(t.vertices, dtype=np.float32), np.asarray(t.faces, dtype=np.uint32)))
    assert str(m.status()) == "Error.NoError" and m.volume() > 0, m.status()
    return m


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def overlap(a, b):
    return max(0.0, float((a ^ b).volume()))


def bbox(m):
    return [round(float(v), 4) for v in m.bounding_box()]


def ray_ts(tris, o, d):
    """Distances along the ray o + t d at which it crosses the triangles (Moller-Trumbore, brute force)."""
    o = np.asarray(o, float)
    d = np.asarray(d, float)
    v0 = tris[:, 0]
    e1 = tris[:, 1] - v0
    e2 = tris[:, 2] - v0
    p = np.cross(np.broadcast_to(d, e2.shape), e2)
    det = np.einsum("ij,ij->i", e1, p)
    ok = np.abs(det) > 1e-12
    inv = np.zeros_like(det)
    inv[ok] = 1.0 / det[ok]
    s = o - v0
    u = np.einsum("ij,ij->i", s, p) * inv
    q = np.cross(s, e1)
    v = (q @ d) * inv
    t = np.einsum("ij,ij->i", q, e2) * inv
    hit = ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 0)
    out = []
    for x in np.sort(t[hit]):
        if not out or x - out[-1] > 1e-6:
            out.append(float(x))
    return out


def spans(mesh, axis, a, b):
    """Material intervals along one axis through the point given by the other two coordinates."""
    o = {"x": (-500.0, a, b), "y": (a, -500.0, b), "z": (a, b, -500.0)}[axis]
    d = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
    ts = ray_ts(mesh.triangles, o, d)
    if len(ts) % 2:
        raise RuntimeError(f"odd number of crossings along {axis} at {a},{b}: {ts}")
    return [(round(ts[i] - 500.0, 5), round(ts[i + 1] - 500.0, 5)) for i in range(0, len(ts), 2)]


def span_with(sp, x):
    for a, b in sp:
        if a - 1e-9 <= x <= b + 1e-9:
            return (a, b)
    return None


def gap_with(sp, x):
    for (a0, a1), (b0, b1) in zip(sp, sp[1:]):
        if a1 <= x <= b0:
            return (a1, b0)
    return None


def section_y(man, y0):
    """Contours (x, z) of the cut of a solid by the plane Y = y0."""
    cs = man.rotate([90.0, 0.0, 0.0]).slice(y0)          # (x, y, z) -> (x, -z, y)
    return [np.column_stack((p[:, 0], -p[:, 1])) for p in cs.to_polygons()]


def area_props(contours):
    """Area, centroid and second moments of a polygon set (shoelace; holes carry the opposite sign)."""
    A = Sx = Sz = Jz = 0.0
    for c in contours:
        x, z = c[:, 0], c[:, 1]
        x1, z1 = np.roll(x, -1), np.roll(z, -1)
        cr = x * z1 - x1 * z
        A += cr.sum() / 2
        Sx += ((x + x1) * cr).sum() / 6
        Sz += ((z + z1) * cr).sum() / 6
        Jz += ((z * z + z * z1 + z1 * z1) * cr).sum() / 12
    if A < 0:
        A, Sx, Sz, Jz = -A, -Sx, -Sz, -Jz
    cz = Sz / A
    pts = np.vstack(contours)
    return dict(area=A, cx=Sx / A, cz=cz, I=Jz - A * cz * cz,
                x=[float(pts[:, 0].min()), float(pts[:, 0].max())],
                z=[float(pts[:, 1].min()), float(pts[:, 1].max())])


def lines(mesh, axis, sel, min_deg=0.5):
    """Straight concave creases parallel to an axis: grouped by position, with the air angle between faces."""
    E = mesh.face_adjacency_edges
    ang = np.degrees(mesh.face_adjacency_angles)
    V = np.asarray(mesh.vertices)
    p0, p1 = V[E[:, 0]], V[E[:, 1]]
    k = "xyz".index(axis)
    other = [i for i in range(3) if i != k]
    par = np.all(np.abs(p0[:, other] - p1[:, other]) < 1e-5, axis=1)
    m = (~mesh.face_adjacency_convex) & (ang > min_deg) & par & sel(p0) & sel(p1)
    groups = {}
    for a, b, g in zip(p0[m], p1[m], ang[m]):
        key = tuple(round(float(a[i]), 3) for i in other)
        r = groups.setdefault(key, dict(length=0.0, lo=1e9, hi=-1e9, air=[]))
        r["length"] += abs(float(b[k] - a[k]))
        r["lo"] = min(r["lo"], float(a[k]), float(b[k]))
        r["hi"] = max(r["hi"], float(a[k]), float(b[k]))
        r["air"].append(180.0 - float(g))
    out = []
    for key in sorted(groups):
        r = groups[key]
        out.append({"at_" + "xyz"[other[0]]: key[0], "at_" + "xyz"[other[1]]: key[1],
                    "length": round(r["length"], 3), "from": round(r["lo"], 3), "to": round(r["hi"], 3),
                    "air_angle_deg": [round(min(r["air"]), 2), round(max(r["air"]), 2)]})
    return out


def fillet_poly(C, d1, d2, r, n=24):
    """Polygon filling a concave corner at C between faces running along d1 and d2 with radius r."""
    C = np.asarray(C, float)
    d1 = np.asarray(d1, float) / np.linalg.norm(d1)
    d2 = np.asarray(d2, float) / np.linalg.norm(d2)
    half = 0.5 * math.acos(float(np.clip(d1 @ d2, -1, 1)))
    t = r / math.tan(half)
    T1, T2 = C + t * d1, C + t * d2
    O = C + (r / math.sin(half)) * (d1 + d2) / np.linalg.norm(d1 + d2)
    a1 = math.atan2(T1[1] - O[1], T1[0] - O[0])
    a2 = math.atan2(T2[1] - O[1], T2[0] - O[0])
    da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    arc = [O + r * np.array([math.cos(a1 + da * i / n), math.sin(a1 + da * i / n)]) for i in range(n + 1)]
    return np.array([C] + arc), t


def prism_y(poly_xz, y0, y1):
    p = np.asarray(poly_xz, float)
    if 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) < 0:
        p = p[::-1]
    return CrossSection([p]).extrude(y1 - y0).rotate([90.0, 0.0, 0.0]).translate([0.0, y1, 0.0])


def bisect(pred, lo, hi, n=40):
    """pred(lo) is False, pred(hi) is True; returns the boundary."""
    for _ in range(n):
        mid = (lo + hi) / 2
        if pred(mid):
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def rnd(v, n=4):
    if isinstance(v, (list, tuple)):
        return [rnd(x, n) for x in v]
    if isinstance(v, dict):
        return {k: rnd(x, n) for k, x in v.items()}
    if isinstance(v, (float, np.floating)):
        return round(float(v), n)
    return v


# ------------------------------------------------------------------ load
t0 = time.time()
gb = load("assembly", "adjustable_crimp_b")
gp = load("print", "adjustable_crimp_b")
sl = load("assembly", "low_captured_sled")
fa = load("assembly", "compact_frame_a")
fb = load("assembly", "compact_frame_b")
G, S = solid(gb), solid(sl)
checks = json.loads((V18 / "checks.json").read_text(encoding="utf-8"))

# ================================================================== K-54 and K-14: the tail hook
k = {}
k["grip_bounds_world"] = rnd(gb.bounds.tolist())
tail_y = float(gb.bounds[0, 1])
k["body_tail_end_world_y"] = tail_y
k["body_tail_end_local_y"] = tail_y - SET0
bed_z = float(gb.bounds[0, 2])
k["grip_bed_face_z"] = bed_z

# groove above the lip (hook zone) and forward of the hook, by rays along X
ymid = tail_y + 5.513                                        # inside the hook zone
g_hook = gap_with(spans(gb, "x", ymid, 14.037), XC)
g_plain = gap_with(spans(gb, "x", tail_y + 30.013, 14.037), XC)
wall = (g_hook[1] - g_hook[0]) / 2
k["groove_half_width_above_lip"] = wall
k["groove_half_width_forward_of_hook"] = (g_plain[1] - g_plain[0]) / 2
leg_o = span_with(spans(gb, "x", ymid, 14.037), 38.0)
leg_i = span_with(spans(gb, "x", ymid, 14.037), 18.0)
k["outer_leg_x_hook_zone"] = leg_o
k["outer_leg_thickness"] = leg_o[1] - leg_o[0]
k["inner_leg_x_hook_zone"] = leg_i
k["inner_leg_thickness"] = leg_i[1] - leg_i[0]
k["outer_leg_with_lip_at_bed_plus_0.02"] = span_with(spans(gb, "x", ymid, bed_z + 0.02), 38.0)
col = span_with(spans(gb, "z", 38.137, ymid), 14.0)
roof = span_with(spans(gb, "z", XC + 0.137, ymid), 17.5)
k["outer_leg_and_roof_column_z"] = col
k["roof_over_groove_z"] = roof
k["roof_over_groove_thickness"] = roof[1] - roof[0]
k["outer_leg_hangs_below_roof"] = roof[0] - col[0]

# the four lips: inclined faces, and the solid each one is
n, tri = gb.face_normals, gb.triangles
cen = tri.mean(axis=1)
lipmask = (np.abs(n[:, 1]) < 1e-6) & (n[:, 2] > 0.3) & (np.abs(n[:, 0]) > 0.3) & (cen[:, 2] < bed_z + 1.0)
lips = []
LIPS, REST = None, G                 # the four lips as one solid, and the grip without them
for sx in (-1, 1):
    for side in (-1, 1):
        xc = sx * XC
        m = lipmask & (np.sign(cen[:, 0]) == sx) & (np.sign(cen[:, 0] - xc) == side)
        pts = tri[m].reshape(-1, 3)
        off = np.abs(pts[:, 0] - xc)
        nn = n[m][0]
        x0, x1 = (xc + 5.5, xc + wall - 1e-6) if side > 0 else (xc - wall + 1e-6, xc - 5.5)
        cutter = box(x0, x1, -500, 500, bed_z - 0.2, bed_z + 1.8)
        body = G ^ cutter
        LIPS = body if LIPS is None else LIPS + body
        REST = REST - cutter
        w, h = float(off.max() - off.min()), float(pts[:, 2].max() - pts[:, 2].min())
        lips.append(dict(rail_x=xc, side=side, y=[float(pts[:, 1].min()), float(pts[:, 1].max())],
                         length_from_faces=float(pts[:, 1].max() - pts[:, 1].min()),
                         tip_from_rail_centre=float(off.min()), root_from_rail_centre=float(off.max()),
                         width=w, z=[float(pts[:, 2].min()), float(pts[:, 2].max())], height=h,
                         face_angle_above_horizontal_deg=math.degrees(math.atan2(abs(nn[0]), nn[2])),
                         solid_bbox=bbox(body), solid_volume=float(body.volume()),
                         length_from_volume=float(body.volume()) / (0.5 * w * h)))
k["lips"] = rnd(lips)
lip_len = float(np.mean([l["length_from_faces"] for l in lips]))
lip_tip = float(np.mean([l["tip_from_rail_centre"] for l in lips]))
lip_w = float(np.mean([l["width"] for l in lips]))
lip_h = float(np.mean([l["height"] for l in lips]))
theta = math.radians(float(np.mean([l["face_angle_above_horizontal_deg"] for l in lips])))
k["lip_length"] = lip_len
k["lip_local_y"] = [lips[0]["y"][0] - SET0, lips[0]["y"][1] - SET0]

# the same faces on the print STL
pn, ptri = gp.face_normals, gp.triangles
pm = (np.abs(pn[:, 1]) < 1e-6) & (pn[:, 2] > 0.3) & (np.abs(pn[:, 0]) > 0.3) & (ptri.mean(axis=1)[:, 2] < 1.0)
pp = ptri[pm].reshape(-1, 3)
k["print_stl_lip_faces"] = dict(count=int(pm.sum()), y=[float(pp[:, 1].min()), float(pp[:, 1].max())],
                                length=float(pp[:, 1].max() - pp[:, 1].min()),
                                z=[float(pp[:, 2].min()), float(pp[:, 2].max())])
shift = [-(gb.bounds[0, 0] + gb.bounds[1, 0]) / 2, -(gb.bounds[0, 1] + gb.bounds[1, 1]) / 2, -gb.bounds[0, 2]]
k["print_stl_is_assembly_shifted_by"] = rnd([float(v) for v in shift])
k["print_stl_bounds"] = rnd(gp.bounds.tolist())

# lip width per 0.2 mm layer, at mid-layer heights on the print STL
py = ymid + shift[1]
ref = gap_with(spans(gp, "x", py, 2.013), XC)
layers = []
for z in (0.1, 0.3, 0.5, 0.7, 0.9):
    g = gap_with(spans(gp, "x", py, z), XC)
    layers.append(dict(print_z=z, inner_side=g[0] - ref[0], outer_side=ref[1] - g[1]))
k["lip_width_per_layer"] = rnd(layers)

# the sled rail
rail = span_with(spans(sl, "x", ymid, 14.037), XC)
foot = span_with(spans(sl, "x", ymid, 11.0005), XC)
deck_under_foot = spans(sl, "x", ymid, 10.9)
rail_half = (rail[1] - rail[0]) / 2
k["rail_head_x"] = rail
k["rail_half_width"] = rail_half
k["rail_foot_x_just_above_deck"] = foot
k["rail_foot_half_width"] = (foot[1] - foot[0]) / 2
k["sled_material_x_at_z10.9_under_hook"] = deck_under_foot
sn, stri = sl.face_normals, sl.triangles
fm = (np.abs(sn[:, 1]) < 1e-6) & (sn[:, 2] < -0.3) & (np.abs(sn[:, 0]) > 0.3)
fp = stri[fm].reshape(-1, 3)
k["rail_flank_angle_above_horizontal_deg"] = float(np.degrees(np.arctan2(np.abs(sn[fm][:, 0]), -sn[fm][:, 2])).mean())
k["rail_flank_z"] = [float(fp[:, 2].min()), float(fp[:, 2].max())]
k["rail_top_z"] = span_with(spans(sl, "z", XC + 0.137, ymid), 14.0)[1]
k["lip_face_angle_above_horizontal_deg"] = math.degrees(theta)
k["overlap_lip_under_rail_head"] = rail_half - lip_tip
k["sideways_float_each_side"] = wall - rail_half
k["overlap_with_grip_fully_to_one_side"] = rail_half - lip_tip - (wall - rail_half)

# lift at which the lips catch, by bisection on the boolean overlap
catch = bisect(lambda d: overlap(G.translate([0, 0, d]), S) > 1e-6, 0.5, 2.0)
k["catch_lift"] = catch
k["seated_overlap_mm3"] = overlap(G, S)
eps = 0.01
pieces = (G.translate([0, 0, catch + eps]) ^ S).decompose()
k["contact_after_catch_plus_0.01"] = [dict(bbox=bbox(p), volume=round(float(p.volume()), 6)) for p in pieces]
vol = sum(float(p.volume()) for p in pieces)
strip_z = [catch + bed_z, k["rail_flank_z"][1]]
strip = (strip_z[1] - strip_z[0]) / math.sin(theta)
k["contact_strip_rail_z"] = strip_z
k["contact_strip_print_z"] = [0.0, strip_z[1] - strip_z[0]]
k["contact_strip_along_flank"] = strip
k["plan_catch_area_from_overlap_volume"] = vol / eps
k["plan_catch_area_4_x_overlap_x_length"] = 4 * (rail_half - lip_tip) * lip_len
k["flank_contact_area_4_x_strip_x_length"] = 4 * strip * lip_len
k["flank_contact_area_if_12_long"] = 4 * strip * 12.0

# what v18's own build records
eng = [r["engagement_mm"] for r in checks["dovetail_engagement_checks"]]
lifts = [r["measured_catch_lift_mm"] for r in checks["nominal_retention_checks"]
         if r["kind"] == "tail_hook_catches_cartridge_uplift"]
k["build_records"] = dict(engagement_mm=eng, engagement_pass=[r["pass_check"] for r in checks["dovetail_engagement_checks"]],
                          measured_catch_lift_mm=lifts,
                          cartridge_uplift_upper_bound=checks["clearances_mm"]["cartridge_uplift_upper_bound"],
                          minimum_dovetail_engagement=checks["clearances_mm"]["minimum_dovetail_engagement"],
                          release_geometry={kk: checks["release_geometry"][kk] for kk in
                                            ("pivot_local_y_mm", "release_tilt_deg", "hook_lift_needed_mm")})
release_deg = checks["release_geometry"]["release_tilt_deg"]
pivot_local = checks["release_geometry"]["pivot_local_y_mm"]
k["lip_front_end_ahead_of_build_pivot"] = k["lip_local_y"][1] - pivot_local
k["lip_tail_end_behind_build_pivot"] = pivot_local - k["lip_local_y"][0]
k["lip_centre_local_y"] = sum(k["lip_local_y"]) / 2

# ---- sled and grip features the loaded pose depends on
sled_end = float(sl.bounds[1, 1])
deck_end_top = span_with(spans(sl, "z", 18.613, sled_end - 4.987), 10.5)[1]
deck_recess_top = span_with(spans(sl, "z", 18.613, sled_end - 15.013), 9.5)[1]
deck_strip = span_with(spans(sl, "y", 18.613, 10.9), sled_end - 1.0)
rib_top = span_with(spans(sl, "z", 0.317, 32.513), 12.0)[1]
notch_floor = span_with(spans(sl, "z", 0.317, 35.013), 12.0)[1]
teeth = spans(gb, "y", 0.317, 15.5)
tooth1 = span_with(teeth, 35.0)
tooth2 = span_with(teeth, 25.0)
t1z = span_with(spans(gb, "z", 0.317, 35.013), 17.0)[0]
t2z = span_with(spans(gb, "z", 0.317, 25.013), 17.0)[0]
k["sled_end_y"] = sled_end
k["deck_top_z_end_strip"] = deck_end_top
k["deck_top_z_in_tail_recess"] = deck_recess_top
k["unrecessed_deck_strip_under_inner_leg_y"] = deck_strip
k["gap_grip_underside_to_deck_end"] = bed_z - deck_end_top
k["rib_top_z"] = rib_top
k["notch_floor_z"] = notch_floor
k["tooth1_world_y_at_55"] = tooth1
k["tooth2_world_y_at_55"] = tooth2
k["tooth1_bottom_z"] = t1z
k["tooth2_bottom_z"] = t2z
k["tooth1_seated_gap_to_notch_floor"] = t1z - notch_floor


# ---- the loaded pose: the pull's couple presses the front of the grip down and lifts its tail.
# For a front-down tilt phi the grip (without its lips) is lowered until it rests on the sled; the
# loaded pose is the largest phi at which the lips, carried along, still clear the rail flanks.
# (Searching the whole grip for "no overlap" is not enough: past about 4 degrees the lips have passed
# clean through the rail head and the overlap is zero again.)
def pose(m, hp, phi, dz):
    g = m.translate([0, hp - SET0, 0])
    if phi:
        g = g.translate([0, -sled_end, -deck_end_top]).rotate([-phi, 0, 0]).translate([0, sled_end, deck_end_top])
    return g.translate([0, 0, dz])


def pose_pt(y_local, z, hp, phi, dz):
    a = math.radians(-phi)
    y, zz = y_local + hp - sled_end, z - deck_end_top
    return (sled_end + y * math.cos(a) - zz * math.sin(a), deck_end_top + y * math.sin(a) + zz * math.cos(a) + dz)


TOL = 1e-6


def rest_dz(hp, phi):
    return bisect(lambda d: overlap(pose(REST, hp, phi, d), S) < TOL, -1.0, 2.0, n=34)


def lips_hit(hp, phi):
    return overlap(pose(LIPS, hp, phi, rest_dz(hp, phi)), S) > TOL


t1f, t1r = tooth1[1] - SET0, tooth1[0] - SET0            # local Y of tooth 1's front and rear faces
t2f, t2r = tooth2[1] - SET0, tooth2[0] - SET0
lip_tail_l, lip_front_l = k["lip_local_y"]
k["rest_dz_untilted"] = rest_dz(SET0, 0.0)
poses = []
for hp in SETTINGS:
    assert not lips_hit(hp, 0.0) and lips_hit(hp, 3.0)
    phi = bisect(lambda p: lips_hit(hp, p), 0.0, 3.0, n=18)
    dz = rest_dz(hp, phi)
    below =[dict(bbox=bbox(p), volume=round(float(p.volume()), 6))
             for p in (pose(REST, hp, phi, dz - 0.02) ^ S).decompose()]
    above = [dict(bbox=bbox(p), volume=round(float(p.volume()), 6))
             for p in (pose(LIPS, hp, phi, dz + 0.02) ^ S).decompose()]
    y_front = max(b["bbox"][4] for b in below)
    y_hook0 = min(b["bbox"][1] for b in above)
    y_hook1 = max(b["bbox"][4] for b in above)
    zc = bed_z + (strip_z[1] - strip_z[0]) / 2          # mid-height of the contact strip on the lip, grip frame
    lift_tail = pose_pt(lip_tail_l, zc, hp, phi, dz)[1] - zc
    lift_front = pose_pt(lip_front_l, zc, hp, phi, dz)[1] - zc
    t1 = pose_pt(t1f, t1z, hp, phi, dz)[1]
    t1b = pose_pt(t1r, t1z, hp, phi, dz)[1]
    t2 = pose_pt(t2f, t2z, hp, phi, dz)[1]
    poses.append(dict(setting=hp, tilt_deg=phi, dz=dz,
                      whole_grip_overlap_in_this_pose_mm3=overlap(pose(G, hp, phi, dz), S),
                      contacts_when_pushed_down_20um=below, contacts_when_pushed_up_20um=above,
                      front_contact_world_y=y_front, front_contact_local_y=y_front - hp,
                      front_contact_z=[min(b["bbox"][2] for b in below), max(b["bbox"][5] for b in below)],
                      hook_contact_world_y=[y_hook0, y_hook1],
                      hook_contact_local_y=[y_hook0 - hp, y_hook1 - hp],
                      lip_lift_at_tail_end=lift_tail, lip_lift_at_front_end=lift_front,
                      gap_lip_to_flank_at_lip_front_end=catch - lift_front,
                      tooth1_front_edge_above_notch_floor=t1 - notch_floor,
                      tooth1_rear_edge_above_notch_floor=t1b - notch_floor,
                      tooth1_engaged_depth_at_front_face=rib_top - t1,
                      tooth2_engaged_depth_at_front_face=rib_top - t2,
                      arm_front_to_lip_tail_end=y_front - (hp + lip_tail_l),
                      arm_front_to_lip_centre=y_front - (hp + (lip_tail_l + lip_front_l) / 2),
                      arm_tooth1_front_edge_to_lip_tail_end=t1f - lip_tail_l,
                      arm_tooth1_centre_to_lip_centre=(t1f + t1r) / 2 - (lip_tail_l + lip_front_l) / 2,
                      # pivoting on tooth 1's front bottom edge instead: the gap under the grip at the deck
                      # end that would let the hook catch first (calculated from the measured distances)
                      deck_gap_needed_for_tooth1_case=(y_front - hp - t1f) * catch / (t1f - lip_tail_l)))
k["loaded_pose"] = rnd(poses)

# ---- loads and stresses at 1000 N, recalculated (formulas in verify_M2.md)
z_tooth = (notch_floor + rib_top) / 2
zf_lo, zf_hi = 23.8, 28.8                                   # S-03's range of finger heights
Ap = 4 * (rail_half - lip_tip) * lip_len                    # plan (projected) catch area
t_leg = k["outer_leg_thickness"]
t_roof = k["roof_over_groove_thickness"]
x_c = (lip_tip + rail_half) / 2                             # contact centre, from the rail centre
z_c = bed_z + (strip_z[1] - strip_z[0]) / 2                 # contact centre, grip frame
e_leg = (wall + t_leg / 2) - x_c
h_leg = roof[0] - z_c
e_roof = wall - x_c
h_roof = (roof[0] + roof[1]) / 2 - z_c
tan_t = math.tan(theta)


def hook_stress(R, b):
    V = R / 4
    leg = V / (b * t_leg) + 6 * V * (e_leg + h_leg * tan_t) / (b * t_leg ** 2)
    leg_wedge_only = 6 * V * tan_t * h_leg / (b * t_leg ** 2)
    rf = V * tan_t / (b * t_roof) + 6 * V * (e_roof + h_roof * tan_t) / (b * t_roof ** 2)
    rf_wedge_only = leg_wedge_only * (t_leg / t_roof) ** 2
    # peel, second formula: linear stress on the layer plane at print Z 0.6 under the eccentric lip load
    kf = 0.6 / (strip_z[1] - strip_z[0])
    wl = lip_w - 0.6 / tan_t
    w = wl + t_leg
    xr = lip_tip + (rail_half - lip_tip) * kf / 2
    ecc = (wall - wl + wall + t_leg) / 2 - xr
    peel2 = kf * V * (1 / (w * lip_len) + 6 * (ecc + tan_t * 0.3) / (lip_len * w * w))
    return dict(R=R, b=b, bearing_or_peel_R_over_plan_area=R / Ap, peel_linear_on_layer_plane=peel2,
                wedge_per_lip=V * tan_t, normal_per_lip=V / math.cos(theta),
                leg_root=leg, leg_root_wedge_moment_only=leg_wedge_only,
                roof=rf, roof_wedge_moment_only=rf_wedge_only)


k["stress_inputs"] = rnd(dict(tooth_reaction_z=z_tooth, plan_catch_area=Ap, leg_thickness=t_leg, roof_thickness=t_roof,
                              contact_centre_from_rail_centre=x_c, contact_centre_z_grip_frame=z_c,
                              leg_eccentricity=e_leg, leg_root_height_above_contact=h_leg,
                              roof_eccentricity=e_roof, roof_centre_height_above_contact=h_roof, tan_flank=tan_t,
                              couple_Nm=[F * (zf_lo - z_tooth) / 1000, F * (zf_hi - z_tooth) / 1000]))
k["claimed_R_cases_with_11mm_lip"] = rnd([hook_stress(R, b) for R in (300.0, 615.0, 740.0) for b in (lip_len, lip_len + 10)])
uplift = []
for p in poses:
    Rmin = F * (zf_lo - z_tooth) / p["arm_front_to_lip_tail_end"]
    Rmax = F * (zf_hi - z_tooth) / p["arm_front_to_lip_centre"]
    Rup = [F * (zf_lo - z_tooth) / p["arm_tooth1_front_edge_to_lip_tail_end"],
           F * (zf_hi - z_tooth) / p["arm_tooth1_centre_to_lip_centre"]]
    uplift.append(dict(setting=p["setting"], R_deck_case=[Rmin, Rmax], R_if_tooth1_case=Rup,
                       at_Rmin_spread=hook_stress(Rmin, lip_len + 10), at_Rmin_no_spread=hook_stress(Rmin, lip_len),
                       at_Rmax_spread=hook_stress(Rmax, lip_len + 10), at_Rmax_no_spread=hook_stress(Rmax, lip_len),
                       rail_neck_tension=[Rmin / (2 * (foot[1] - foot[0]) * lip_len), Rmax / (2 * (foot[1] - foot[0]) * lip_len)]))
k["uplift_by_setting"] = rnd(uplift)
k["R_at_which_peel_is_9MPa"] = 9.0 * Ap
RES["K-14_K-54"] = rnd(k)

# ================================================================== K-17: the grip body section
q = {}
secs = {}
for yl in (-12.0, -25.0):
    c = section_y(G, SET0 + yl)
    pr = area_props(c)
    pr["contours"] = len(c)
    secs[str(yl)] = pr
q["sections_local_y"] = secs
A, zc17, I17 = secs["-12.0"]["area"], secs["-12.0"]["cz"], secs["-12.0"]["I"]
ztop, zbot = secs["-12.0"]["z"][1], secs["-12.0"]["z"][0]
ysec = SET0 - 12.013
q["material_x_at_z14"] = spans(gb, "x", ysec, 14.037)
q["leg_thicknesses"] = [round(b - a, 4) for a, b in q["material_x_at_z14"]]
q["roof_over_channel_z"] = span_with(spans(gb, "z", 0.317, ysec), 17.5)
q["roof_over_groove_z"] = span_with(spans(gb, "z", XC + 0.137, ysec), 17.5)


def bend(M):                                                 # M in N.mm, hogging positive
    return dict(M_Nm=M / 1000, top=F / A + M * (ztop - zc17) / I17, bottom=F / A - M * (zc17 - zbot) / I17)


q["claimed_moments"] = [bend(10000.0), bend(12500.0)]
q["axial_F_over_A"] = F / A
q["full_moment_by_finger_height"] = [dict(z_f=z, **bend(F * (z - zc17))) for z in (23.8, 26.3, 28.8)]
cf = spans(gb, "y", 0.317, 24.013)                           # through the crimp bar
q["crimp_bar_world_y_at_55"] = cf[-1]
q["crimp_bar_local_y"] = [cf[-1][0] - SET0, cf[-1][1] - SET0]
q["crimp_top_z"] = float(gb.bounds[1, 2])
by_set = []
for p in poses:
    hp = p["setting"]
    yv = p["front_contact_local_y"]
    row = dict(setting=hp, crimp_world_y=[hp + q["crimp_bar_local_y"][0], hp + q["crimp_bar_local_y"][1]],
               crimp_beyond_sled_end=hp + q["crimp_bar_local_y"][1] - sled_end,
               finger_face_beyond_sled_end=hp + q["crimp_bar_local_y"][0] - sled_end,
               front_reaction_local_y=yv, cases=[])
    for zf in (26.3, 28.8):
        for arm in (p["arm_front_to_lip_tail_end"], p["arm_front_to_lip_centre"]):
            V = F * (zf - z_tooth) / arm
            for s in (q["crimp_bar_local_y"][0], -12.0):
                M = F * (zf - zc17) - V * max(0.0, yv - s)
                row["cases"].append(dict(z_f=zf, arm=arm, section_local_y=s, V=V,
                                         share_of_full_moment=M / (F * (zf - zc17)), **bend(M)))
    by_set.append(row)
q["by_setting"] = by_set
width = secs["-12.0"]["x"][1] - secs["-12.0"]["x"][0]
A2 = A + width * 2.0
c2 = (A * zc17 + width * 2.0 * (ztop + 1.0)) / A2
I2 = I17 + A * (zc17 - c2) ** 2 + width * 8.0 / 12 + width * 2.0 * (ztop + 1.0 - c2) ** 2
M2 = F * (q["crimp_top_z"] + 2.0 - c2)
q["top_2mm_thicker"] = dict(area=A2, cz=c2, I=I2, M_Nm=M2 / 1000, top=F / A2 + M2 * (ztop + 2.0 - c2) / I2,
                            bottom=F / A2 - M2 * (c2 - zbot) / I2)
G50 = load("assembly", "adjustable_crimp_b")
G50.apply_translation([0, 50.0 - SET0, 0])
q["setting_50_grip_underside_z_at_y50"] = span_with(spans(G50, "z", 18.613, 50.013), 14.0)[0]
q["setting_50_deck_top_z_at_y50"] = span_with(spans(sl, "z", 18.613, 50.013), 10.5)[1]
RES["K-17"] = rnd(q)

# ================================================================== K-19: sharp internal corners
c19 = {}
T = 2e-4
near = lambda v, a: np.abs(v - a) < T
c19["1_grip_tooth_roots_z16"] = lines(gb, "x", lambda P: near(P[:, 2], 16.0) & (np.abs(P[:, 0]) < 15.01))
c19["1b_grip_tooth_end_roots_z16"] = lines(gb, "y", lambda P: near(P[:, 2], 16.0) & (np.abs(P[:, 0]) < 15.01))
c19["2_sled_notch_floor_corners_z13"] = lines(sl, "x", lambda P: near(P[:, 2], 13.0) & (P[:, 1] > 0))
c19["3_grip_groove_roof_to_leg_z16.6"] = lines(gb, "y", lambda P: near(P[:, 2], 16.6))
c19["4_grip_channel_roof_corners_z16"] = lines(gb, "y", lambda P: near(P[:, 2], 16.0) & (np.abs(P[:, 0]) > 15.2))
c19["5_grip_crimp_root_z18.8"] = lines(gb, "x", lambda P: near(P[:, 2], 18.8))
c19["5b_crimp_end_faces_to_base_top_z18.8"] = lines(gb, "y", lambda P: near(P[:, 2], 18.8))
c19["6_sled_rail_foot_z11"] = lines(sl, "y", lambda P: near(P[:, 2], 11.0) & (P[:, 1] > 0) & (np.abs(np.abs(P[:, 0]) - XC) < 6))
c19["7_frame_b_socket_corners"] = lines(fb, "z", lambda P: (P[:, 1] < 7.0) & (np.abs(P[:, 0]) > 46) & (np.abs(P[:, 0]) < 70))
c19["8_frame_a_tooth_root_corners"] = lines(fa, "z", lambda P: (P[:, 1] > -1.0) & (np.abs(P[:, 0]) > 46) & (np.abs(P[:, 0]) < 70))
c19["9_frame_b_lip_underside_to_wall_z9.9"] = lines(fb, "y", lambda P: near(P[:, 2], 9.9))
c19["9b_frame_b_floor_to_wall_z5"] = lines(fb, "y", lambda P: near(P[:, 2], 5.0) & (np.abs(P[:, 0]) < 47))
c19["10_frame_b_thumb_wing_vertical_creases"] = lines(fb, "z", lambda P: (P[:, 0] > 56.9) & (P[:, 1] > 60))
# anything that looks like a fillet: concave creases under 60 degrees between normals, anywhere on the parts
for name, mesh in (("grip", gb), ("sled", sl), ("frame_a", fa), ("frame_b", fb)):
    ang = np.degrees(mesh.face_adjacency_angles)
    m = (~mesh.face_adjacency_convex) & (ang > 0.5)
    c19["concave_creases_" + name] = dict(total=int(m.sum()), under_60_deg_between_normals=int((m & (ang < 60)).sum()),
                                           smallest_angle_between_normals=round(float(ang[m].min()), 2))

# room for the proposed radii
room = {}
# (a) 0.8 mm in the groove roof corners against the rail's top corner
ya, yb = tail_y, float(gb.bounds[1, 1])
fo, _ = fillet_poly((XC + wall, roof[0]), (0, -1), (-1, 0), 0.8)
fi, _ = fillet_poly((XC - wall, roof[0]), (0, -1), (1, 0), 0.8)
fil = prism_y(fo, ya, yb) + prism_y(fi, ya, yb)
pv = [0.0, SET0 + pivot_local, k["rail_top_z"]]
tilt = lambda m: m.translate([-pv[0], -pv[1], -pv[2]]).rotate([release_deg, 0, 0]).translate(pv)
room["a_groove_roof_radius_0.8"] = dict(
    corner_to_rail_top_corner_now=[wall - rail_half, roof[0] - k["rail_top_z"]],
    seated_gap_fillet_to_sled=float(fil.min_gap(S, 3.0)),
    release_tilt_deg=release_deg, release_pivot=pv,
    release_tilt_gap_fillet_to_sled=float(tilt(fil).min_gap(S, 3.0)),
    release_tilt_overlap_grip_vs_sled_no_fillet=overlap(tilt(G), S),
    release_tilt_gap_if_grip_200um_to_one_side=float(tilt(fil).translate([-0.2, 0, 0]).min_gap(S, 3.0)),
    release_tilt_overlap_if_grip_fully_to_one_side=overlap(tilt(fil).translate([-(wall - rail_half), 0, 0]), S))
# (b) 0.5 mm at the rail foot against the seated lip
fx = foot[1]
fr, tlen = fillet_poly((fx, deck_end_top), (1, 0), (math.cos(theta), math.sin(theta)), 0.5)
rf = prism_y(fr, 4.0, 54.0)
ledge = span_with(deck_under_foot, XC)                      # deck left standing between the two tail recesses
room["b_rail_foot_radius_0.5"] = dict(
    rail_foot_x=fx, lip_tip_x=XC + lip_tip, gap_foot_corner_to_lip_tip=[XC + lip_tip - fx, bed_z - deck_end_top],
    air_angle_deg=math.degrees(theta), tangent_length_of_half_mm_radius=tlen,
    deck_under_the_hook_x=ledge, ledge_beside_rail_foot=ledge[1] - fx,
    gap_fillet_to_seated_grip_if_built_on_a_full_deck=float(rf.min_gap(G, 3.0)),
    gap_fillet_to_seated_grip_if_cut_at_the_recess_edge=float((rf ^ box(-500, ledge[1], -500, 500, -500, 500)).min_gap(G, 3.0)))
# (c) 0.8 mm under the frame's guide lip against the sled flange's top corner
wall_x = span_with(spans(fb, "x", 60.013, 7.513), 50.0)[0]
lip_z = span_with(spans(fb, "z", wall_x - 2.013, 60.013), 12.0)[0]
floor_z = span_with(spans(fb, "z", wall_x - 2.013, 60.013), 2.0)[1]
flange = span_with(spans(sl, "x", 30.013, 8.013), 0.0)
flange_z = span_with(spans(sl, "z", flange[1] - 1.013, 30.013), 7.0)
ff, _ = fillet_poly((wall_x, lip_z), (0, -1), (-1, 0), 0.8)
fp8 = prism_y(ff, 1.0, 120.0)
room["c_lip_underside_radius_0.8"] = dict(
    frame_corner=[wall_x, lip_z], frame_floor_top_z=floor_z, sled_flange_top_corner=[flange[1], flange_z[1]],
    sled_bottom_z=flange_z[0], side_clearance=wall_x - flange[1], clearance_under_lip=lip_z - flange_z[1],
    sled_above_floor_in_cad=flange_z[0] - floor_z,
    gap_fillet_to_sled_cad_position=float(fp8.min_gap(S, 3.0)),
    gap_fillet_to_sled_resting_on_floor=float(fp8.min_gap(S.translate([0, 0, floor_z - flange_z[0]]), 3.0)),
    lift_from_cad_position_at_which_flange_corner_meets_fillet=bisect(lambda d: overlap(fp8, S.translate([0, 0, d])) > 1e-6, 0.0, 0.6),
    side_shift_at_which_flange_corner_meets_fillet=bisect(lambda d: overlap(fp8, S.translate([d, 0, 0])) > 1e-6, 0.0, 0.6))
c19["room_for_radii"] = room
c19["rail_neck_tension_formula"] = "R / (2 rails x foot width x lip length)"
c19["rail_neck_tension_at_R_300_740"] = [300.0 / (2 * (foot[1] - foot[0]) * lip_len), 740.0 / (2 * (foot[1] - foot[0]) * lip_len)]
RES["K-19"] = rnd(c19)

RES["seconds"] = round(time.time() - t0, 1)
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "verify_M2_results.json").write_text(json.dumps(RES, indent=1), encoding="utf-8")
print(json.dumps(RES, indent=1))
