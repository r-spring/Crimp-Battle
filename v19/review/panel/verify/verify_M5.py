#!/usr/bin/env python
"""verify_M5.py - measure skeptic M5, Crimp Battle v19 panel. Clusters K-22, K-24, K-25.

Written from scratch. Reads v18's exported meshes, v18/checks.json and the installed Bambu Studio
profiles (all read only). Writes only results_<section>.json into ../work/verify_M5/ (scratch).

    python verify_M5.py [--v18 <path to v18>] [cad] [tilt] [printed] [bed] [bambu]      (default: all five)

Conventions
  X across, Y along the pull (grip B at +Y), Z up, millimetres, assembly coordinates.
  "measured"   = read off a mesh by this script (caliper on a section, translate or tilt until contact).
  "calculated" = closed-form arithmetic on measured inputs; the formula is in the code beside it.
  One overlap threshold, EPS_V = 0.001 mm3, decides every volume-based "free / not free".
  Contact in CAD is also located with Manifold.min_gap (gap > 1e-6 mm = free), which has no threshold lag.

Sections
  cad      K-24 and K-22 starting numbers: groove walls to rail heads, channel walls to rib, roofs, sideways
           travel, hook free lift, flank geometry.
  tilt     K-22 in CAD: tilt about v18's pivot (build.py:400-407), free window, tooth-to-rib distances, lift used.
  printed  K-22 / K-24 with the reviewer's stated deviations: closed forms first, then my own layered model
           (0.2 mm layers cut at mid-height, XY growth per face, foot on the bed layers, sag slab under flat
           downward faces above the bed) as the cross-check.
  bed      K-25: every edge of every part's bed face, classed by the face that adjoins it; seam butt gap and
           sled flange gap in CAD.
  bambu    K-25: elefant_foot_compensation for the 0.20 mm Standard process on the A1 and the X1C / P1S.
"""
import json
import math
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, FillRule, JoinType, Manifold, Mesh, OpType

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'work' / 'verify_M5'
BAMBU = Path(r'C:\Program Files\Bambu Studio\resources\profiles\BBL')

EPS_V = 1e-3            # mm3: the one overlap threshold
GAP_TOL = 1e-6          # mm: min_gap above this = not touching
H = 0.2                 # mm layer height (Bambu 0.20 mm Standard; first layer also 0.2, see section bambu)
HP_EXPORT = 55.0        # hold position of the exported grips, build.py:23 hold_defaults
PIVOT_LOCAL_Y = -40.0   # build.py:400 (hook_local_y0 + hook_local_y1) / 2, parameters at build.py:43
PIVOT_Z = 15.5          # build.py:406 dovetail_top_z_mm (build.py:40)
RELEASE_DEG = 6.711     # build.py:401-402; also read back from v18/checks.json in section tilt
RAIL_X = 29.0           # build.py:39 dovetail_centres_x_mm

# The reviewer's stated deviations (cluster K-22, "To re-measure").
DEV = {
    'sliced':          dict(xy=0.00, foot=0.00, foot_layers=0, sag=0.00),
    'nominal':         dict(xy=0.10, foot=0.20, foot_layers=1, sag=0.20),
    'nominal_no_feet': dict(xy=0.10, foot=0.00, foot_layers=0, sag=0.20),
    'worst':           dict(xy=0.15, foot=0.30, foot_layers=2, sag=0.40),
    'worst_no_feet':   dict(xy=0.15, foot=0.00, foot_layers=0, sag=0.40),
}


# ----------------------------------------------------------------------------------------- helpers
def find_v18():
    if '--v18' in sys.argv:
        return Path(sys.argv[sys.argv.index('--v18') + 1])
    for p in HERE.parents:
        if (p / 'v18' / 'assembly' / 'low_captured_sled.stl').exists():
            return p / 'v18'
    raise SystemExit('v18 folder not found; pass --v18 <path>')


def load(path):
    """STL -> (trimesh with merged vertices, Manifold)."""
    t = trimesh.load_mesh(str(path), process=True)
    m = Manifold(Mesh(np.ascontiguousarray(t.vertices, dtype=np.float32),
                      np.ascontiguousarray(t.faces, dtype=np.uint32)))
    assert str(m.status()) == 'Error.NoError' and not m.is_empty(), (str(path), str(m.status()))
    return t, m


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def vol(a, b):
    return max(0.0, float((a ^ b).volume()))


def tilt(m, hp, deg):
    """Grip B (already at hold hp) tilted front-up about v18's release pivot, as build.py:405-407."""
    pv = [0.0, hp + PIVOT_LOCAL_Y, PIVOT_Z]
    return m.translate([-pv[0], -pv[1], -pv[2]]).rotate([deg, 0, 0]).translate(pv)


def transition(pred, a, b, tol):
    """pred(a) != pred(b); bisect to the value where pred changes."""
    pa, pb = pred(a), pred(b)
    assert pa != pb, ('no transition in bracket', a, b, pa, pb)
    while abs(b - a) > tol:
        mid = 0.5 * (a + b)
        if pred(mid) == pa:
            a = mid
        else:
            b = mid
    return 0.5 * (a + b)


def cs_and(a, b):
    return CrossSection.batch_boolean([a, b], OpType.Intersect)


def xz_section(m, y):
    """Section of m in the plane Y = y. rotate([90,0,0]) maps (x, y, z) -> (x, -z, y); coordinates are (x, -z)."""
    return m.rotate([90, 0, 0]).slice(y)


def section_pts(cs):
    polys = cs.to_polygons()
    if not polys:
        return np.zeros((0, 2))
    p = np.vstack([np.asarray(q, dtype=float) for q in polys])
    return np.column_stack([p[:, 0], -p[:, 1]])          # (x, z)


def _extent(piece):
    p = np.vstack([np.asarray(q, dtype=float) for q in piece.to_polygons()])
    return float(p[:, 0].min()), float(p[:, 0].max()), float(p[:, 1].min()), float(p[:, 1].max())


def x_intervals(cs, z, e=0.005):
    """Caliper along X at height z: the material intervals of a section."""
    strip = CrossSection.square([400.0, 2 * e]).translate([-200.0, -z - e])
    return sorted((x0, x1) for x0, x1, _, _ in (_extent(p) for p in cs_and(cs, strip).decompose()))


def z_intervals(cs, x, e=0.005):
    """Caliper along Z at position x."""
    strip = CrossSection.square([2 * e, 400.0]).translate([x - e, -200.0])
    return sorted((-y1, -y0) for _, _, y0, y1 in (_extent(p) for p in cs_and(cs, strip).decompose()))


def side_gaps(part_iv, mate_iv, centre):
    """Clearance on each side of the mate interval that contains `centre`.
    Returns (gap on the -X side, gap on the +X side, mate interval, (part edge on -X side, on +X side)).
    A negative gap is an interference."""
    a, b = next((lo, hi) for lo, hi in mate_iv if lo < centre < hi)
    left = max(hi for lo, hi in part_iv if 0.5 * (lo + hi) < centre)
    right = min(lo for lo, hi in part_iv if 0.5 * (lo + hi) > centre)
    return a - left, right - b, (a, b), (left, right)


def pieces(ov, cap=12):
    if ov.is_empty():
        return [], 0
    out = []
    for p in ov.decompose():
        b = np.asarray(p.bounding_box(), dtype=float).reshape(2, 3)
        out.append(dict(volume_mm3=round(float(p.volume()), 5),
                        x=[round(float(b[0, 0]), 3), round(float(b[1, 0]), 3)],
                        y=[round(float(b[0, 1]), 3), round(float(b[1, 1]), 3)],
                        z=[round(float(b[0, 2]), 3), round(float(b[1, 2]), 3)]))
    out.sort(key=lambda r: -r['volume_mm3'])
    return out[:cap], len(out)


def release_angle(d, drop, c):
    """calculated: tilt (deg) at which a corner at (d ahead of, drop below) the pivot reaches height c above the
    pivot.  d sin t - drop cos t = c  ->  t = atan2(drop, d) + asin(c / hypot(d, drop))."""
    return math.degrees(math.atan2(drop, d) + math.asin(c / math.hypot(d, drop)))


def corner_height(d, drop, deg):
    """calculated: height above the pivot of that corner after a tilt of deg."""
    t = math.radians(deg)
    return d * math.sin(t) - drop * math.cos(t)


def solve(f, lo, hi, tol=1e-7):
    """Root of a function that changes sign once on [lo, hi]."""
    flo = f(lo)
    assert (flo < 0) != (f(hi) < 0), 'no sign change'
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        if (f(mid) < 0) == (flo < 0):
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _selfcheck():
    """Orientation of the section helper on a known block: X 0..2, Y 0..3, Z 4..9."""
    b = box(0, 2, 0, 3, 4, 9)
    p = section_pts(xz_section(b, 1.0))
    assert abs(p[:, 0].min()) < 1e-9 and abs(p[:, 0].max() - 2) < 1e-9, p
    assert abs(p[:, 1].min() - 4) < 1e-9 and abs(p[:, 1].max() - 9) < 1e-9, p
    xi = x_intervals(xz_section(b, 1.0), 5.0)
    assert len(xi) == 1 and abs(xi[0][0]) < 1e-9 and abs(xi[0][1] - 2) < 1e-9, xi
    zi = z_intervals(xz_section(b, 1.0), 1.0)
    assert len(zi) == 1 and abs(zi[0][0] - 4) < 1e-9 and abs(zi[0][1] - 9) < 1e-9, zi


SIDE = box(18, 200, -500, 500, -50, 200) + box(-200, -18, -500, 500, -50, 200)      # |X| > 18: rails, grooves, hook
R_MID = box(-18, 18, -500, 500, -50, 200)                                           # rib, teeth, channel
R_HEAD = box(18, 200, -500, 500, 13.0, 200) + box(-200, -18, -500, 500, 13.0, 200)  # rail heads (Z >= 13.0)
R_LOW = box(18, 200, -500, 500, -50, 13.0) + box(-200, -18, -500, 500, -50, 13.0)   # rail flanks, deck, recess


def side_vol(g, s):
    return max(0.0, float(((g ^ s) ^ SIDE).volume()))


def cad_gaps(g, sl, sgn):
    """Calipers on the CAD sections of one grip (sgn +1 = B, -1 = A) and the sled."""
    rows = []
    for zone, y in (('hook zone', 15.0), ('plain slot', 40.0)):
        cg, cs = xz_section(g, sgn * y), xz_section(sl, sgn * y)
        for z in (13.1, 14.1, 15.3):                      # three heights on the rail head (Z 13.0 to 15.5)
            gi, si = x_intervals(cg, z), x_intervals(cs, z)
            for c in (-RAIL_X, RAIL_X):
                lft, rgt, rail, walls = side_gaps(gi, si, c)
                inner, outer = (lft, rgt) if c > 0 else (rgt, lft)
                rows.append(dict(kind='groove wall to rail head side', zone=zone, Y=sgn * y, Z=z, rail_centre_X=c,
                                 rail_X=rail, wall_X=walls, gap_inner=inner, gap_outer=outer))
        gi, si = x_intervals(cg, 12.1), x_intervals(cs, 12.1)     # rib is full width here even at a notch
        lft, rgt, rib, walls = side_gaps(gi, si, 0.0)
        rows.append(dict(kind='channel wall to rib side', zone=zone, Y=sgn * y, Z=12.1, rib_X=rib, wall_X=walls,
                         gap_minus_x=lft, gap_plus_x=rgt))
    for zone, y in (('hook zone', 15.0), ('plain slot, on a land', 42.5)):
        cg, cs = xz_section(g, sgn * y), xz_section(sl, sgn * y)
        for c in (-RAIL_X, RAIL_X):
            top = z_intervals(cs, c)[-1][1]
            roof = min(lo for lo, hi in z_intervals(cg, c) if lo > top - 1e-6)
            rows.append(dict(kind='groove roof to rail top', zone=zone, Y=sgn * y, X=c, rail_top_Z=top, roof_Z=roof,
                             gap=roof - top))
        top = z_intervals(cs, 0.0)[-1][1]
        roof = min(lo for lo, hi in z_intervals(cg, 0.0) if lo > top - 1e-6)
        rows.append(dict(kind='channel roof to rib top', zone=zone, Y=sgn * y, X=0.0, rib_top_Z=top, roof_Z=roof,
                         gap=roof - top))
    return rows


def flank_geometry(tb, gb, ts, sl):
    """Hook lip and rail flank read off the CAD sections at Y = 15 (grip B at hold 55), u = |X - 29|."""
    pg, ps = section_pts(xz_section(gb, 15.0)), section_pts(xz_section(sl, 15.0))
    ug, us = np.abs(pg[:, 0] - RAIL_X), np.abs(ps[:, 0] - RAIL_X)

    # Corner points are taken as extremes, so extra collinear section points along a straight side do no harm.
    zg, zs = pg[:, 1], ps[:, 1]
    win = (ug > 5.5) & (ug < 7.35) & (zg < 17.5)                 # the groove outline of the grip
    gu, gz = ug[win], zg[win]
    z_t = float(gz.min())                                        # lip tip: lowest point of the groove outline
    u_t = float(gu[np.abs(gz - z_t) < 1e-4].min())
    u_w = float(gu[gz > z_t + 0.01].max())                       # groove wall
    z_lt = float(gz[np.abs(gu - u_w) < 1e-4].min())              # where the lip flank meets the wall
    z_roof = float(gz.max())
    rwin = (us > 3.9) & (us < 7.05) & (zs > 10.5)                # the rail outline of the sled
    ru, rz = us[rwin], zs[rwin]
    u_h = float(ru.max())                                        # rail head side
    z_h = float(rz[np.abs(ru - u_h) < 1e-4].min())               # lower corner of the rail head
    z_rt = float(rz[np.abs(ru - u_h) < 1e-4].max())              # rail top
    fwin = (ru > 4.0) & (ru < 4.45)
    z_f = float(rz[fwin].min())                                  # deck top where the flank lands
    u_f = float(ru[fwin & (np.abs(rz - z_f) < 1e-4)].min())
    s_l = (z_lt - z_t) / (u_w - u_t)
    s_r = (z_h - z_f) / (u_h - u_f)
    # calculated: vertical distance between the two flank lines over the width they share (u_t .. u_h)
    lift = min((z_h - s_r * (u_h - u)) - (z_t + s_l * (u - u_t)) for u in (u_t, u_h))
    fn, tri = tb.face_normals, tb.triangles
    lipf = (fn[:, 2] > 0.5) & (fn[:, 2] < 0.95) & (tri[:, :, 2].max(axis=1) < z_lt + 0.01)
    lv = tri[lipf].reshape(-1, 3)
    Vs = np.asarray(ts.vertices)
    head = Vs[(np.abs(Vs[:, 2] - z_rt) < 1e-4) & (np.abs(np.abs(Vs[:, 0]) - RAIL_X) < u_h + 0.01) & (Vs[:, 1] > 0)]
    return dict(lip_tip_u=u_t, lip_tip_z=z_t, lip_top_u=u_w, lip_top_z=z_lt, groove_roof_z=z_roof,
                rail_head_half_width=u_h, rail_head_lower_corner_z=z_h, rail_top_z=z_rt,
                rail_flank_at_deck_u=u_f, deck_top_z=z_f,
                lip_flank_slope=s_l, rail_flank_slope=s_r,
                lip_flank_deg_from_horizontal=math.degrees(math.atan(s_l)),
                rail_flank_deg_from_horizontal=math.degrees(math.atan(s_r)),
                lip_under_rail_head=u_h - u_t,
                calc_hook_lift_between_flank_lines=lift,
                hook_y_range=[float(lv[:, 1].min()), float(lv[:, 1].max())],
                lip_flank_faces=int(lipf.sum()),
                grip_bed_z=float(tb.bounds[0][2]), sled_bed_z=float(ts.bounds[0][2]),
                grip_tail_y=float(tb.bounds[0][1]), grip_front_y=float(tb.bounds[1][1]),
                rail_y_range=[float(head[:, 1].min()), float(head[:, 1].max())])


# ----------------------------------------------------------------------------------------- section: cad
def sec_cad(v18):
    tb, gb = load(v18 / 'assembly' / 'adjustable_crimp_b.stl')
    ta, ga = load(v18 / 'assembly' / 'adjustable_crimp_a.stl')
    ts, sl = load(v18 / 'assembly' / 'low_captured_sled.stl')
    res = dict(calipers={'b': cad_gaps(gb, sl, 1.0), 'a': cad_gaps(ga, sl, -1.0)})
    allrows = res['calipers']['b'] + res['calipers']['a']
    rail = [r for r in allrows if r['kind'] == 'groove wall to rail head side']
    g = [r['gap_inner'] for r in rail] + [r['gap_outer'] for r in rail]
    rib = [r for r in allrows if r['kind'] == 'channel wall to rib side']
    gr = [r['gap_minus_x'] for r in rib] + [r['gap_plus_x'] for r in rib]
    roofs = [r['gap'] for r in allrows if r['kind'] == 'groove roof to rail top']
    croof = [r['gap'] for r in allrows if r['kind'] == 'channel roof to rib top']
    res['summary'] = dict(
        groove_wall_to_rail_side=dict(n=len(g), min=min(g), max=max(g)),
        rail_head_abs_x=sorted({round(abs(v), 4) for r in rail for v in r['rail_X']}),
        groove_wall_abs_x=sorted({round(abs(v), 4) for r in rail for v in r['wall_X']}),
        channel_wall_to_rib_side=dict(n=len(gr), min=min(gr), max=max(gr)),
        rib_abs_x=sorted({round(abs(v), 4) for r in rib for v in r['rib_X']}),
        channel_wall_abs_x=sorted({round(abs(v), 4) for r in rib for v in r['wall_X']}),
        groove_roof_to_rail_top=dict(n=len(roofs), min=min(roofs), max=max(roofs)),
        channel_roof_to_rib_top=dict(n=len(croof), min=min(croof), max=max(croof)))
    res['seated_overlap_mm3'] = {'b': vol(gb, sl), 'a': vol(ga, sl)}
    res['sideways_travel'] = {
        name: transition(lambda s, d=d, gg=gg: vol(gg.translate([d * s, 0, 0]), sl) < EPS_V, 0.0, 1.0, 1e-5)
        for name, d, gg in (('grip b +X', 1.0, gb), ('grip b -X', -1.0, gb), ('grip a +X', 1.0, ga), ('grip a -X', -1.0, ga))}
    res['hook_free_lift'] = {
        name: transition(lambda d, gg=gg: side_vol(gg.translate([0, 0, d]), sl) < EPS_V, 0.0, 3.0, 1e-5)
        for name, gg in (('grip b', gb), ('grip a', ga))}
    res['flank_geometry_grip_b'] = flank_geometry(tb, gb, ts, sl)
    s = res['summary']
    print('[cad] groove wall to rail head side: min %.4f max %.4f over %d calipers; rail |X| %s, walls |X| %s' % (
        s['groove_wall_to_rail_side']['min'], s['groove_wall_to_rail_side']['max'], s['groove_wall_to_rail_side']['n'],
        s['rail_head_abs_x'], s['groove_wall_abs_x']))
    print('[cad] channel wall to rib side: min %.4f max %.4f over %d; rib |X| %s, walls |X| %s' % (
        s['channel_wall_to_rib_side']['min'], s['channel_wall_to_rib_side']['max'], s['channel_wall_to_rib_side']['n'],
        s['rib_abs_x'], s['channel_wall_abs_x']))
    print('[cad] groove roof to rail top: %s ; channel roof to rib top: %s' % (
        s['groove_roof_to_rail_top'], s['channel_roof_to_rib_top']))
    print('[cad] seated overlap mm3:', res['seated_overlap_mm3'])
    print('[cad] sideways travel:', {k: round(v, 4) for k, v in res['sideways_travel'].items()})
    print('[cad] hook free lift:', {k: round(v, 4) for k, v in res['hook_free_lift'].items()})
    print('[cad] flank geometry:', json.dumps({k: (round(v, 4) if isinstance(v, float) else v)
                                                for k, v in res['flank_geometry_grip_b'].items()}))
    return res


# ----------------------------------------------------------------------------------------- section: tilt
def sec_tilt(v18):
    tb, gb = load(v18 / 'assembly' / 'adjustable_crimp_b.stl')
    ts, sl = load(v18 / 'assembly' / 'low_captured_sled.stl')
    rg = json.loads((v18 / 'checks.json').read_text(encoding='utf-8'))['release_geometry']
    res = dict(v18_checks_release_geometry=rg)
    print('[tilt] v18 checks.json release_geometry:', json.dumps(rg))
    fg = flank_geometry(tb, gb, ts, sl)
    piv_y = HP_EXPORT + PIVOT_LOCAL_Y
    rib_top = z_intervals(xz_section(sl, 15.0), 0.0)[-1][1]
    c = rib_top - PIVOT_Z
    res['rib_top_z'] = rib_top
    V = np.asarray(tb.vertices)
    teeth = {}
    for name, zb in (('tooth 2 (short, local Y -30)', 14.0), ('tooth 1 (tall, local Y -20)', 13.0)):
        s = V[(np.abs(V[:, 2] - zb) < 1e-4) & (np.abs(V[:, 0]) < 15.01)]
        rear, front = float(s[:, 1].min()), float(s[:, 1].max())
        d, drop = rear - piv_y, PIVOT_Z - zb
        teeth[name] = dict(underside_z=zb, rear_edge_y=rear, front_edge_y=front, half_x=float(np.abs(s[:, 0]).max()),
                           rear_edge_from_pivot=d, underside_below_pivot=drop,
                           calc_release_deg_exact=release_angle(d, drop, c),
                           calc_release_deg_atan_h_over_d=math.degrees(math.atan2(rib_top - zb, d)),
                           calc_rear_edge_above_rib_at_release_deg=corner_height(d, drop, RELEASE_DEG) - c,
                           calc_deg_per_0p1_sag=release_angle(d, drop + 0.1, c) - release_angle(d, drop, c))
        print('[tilt]', name, json.dumps({k: round(v, 4) for k, v in teeth[name].items()}))
    res['teeth'] = teeth

    # scan in 0.05 degree steps at the three half-way holds
    angles = [round(3.0 + 0.05 * i, 2) for i in range(201)]
    scans = {}
    for hp in (52.5, 57.5, 62.5):
        g = gb.translate([0, hp - HP_EXPORT, 0])
        rows = []
        for a in angles:
            t = tilt(g, hp, a)
            rows.append([a, round(vol(t, sl), 6), round(float(t.min_gap(sl, 5.0)), 6)])
        out = dict(rows=rows)
        for crit, isfree in (('min_gap', lambda r: r[2] > GAP_TOL), ('volume', lambda r: r[1] < EPS_V)):
            free = [r[0] for r in rows if isfree(r)]
            lo, hi = free[0], free[-1]
            contiguous = all(isfree(r) for r in rows if lo <= r[0] <= hi)
            grid = [a for a in free if abs(a * 4 - round(a * 4)) < 1e-9]
            out[crit] = dict(first_free=lo, last_free=hi, single_interval=contiguous,
                             grid_0p25_first=grid[0], grid_0p25_last=grid[-1])
        lo, hi = out['min_gap']['first_free'], out['min_gap']['last_free']

        def free_gap(a, g=g, hp=hp):
            return tilt(g, hp, a).min_gap(sl, 5.0) > GAP_TOL

        def free_vol(a, thr, g=g, hp=hp):
            return vol(tilt(g, hp, a), sl) < thr
        out['exact'] = dict(
            lower_min_gap=transition(free_gap, lo - 0.05, lo, 1e-4),
            upper_min_gap=transition(free_gap, hi, hi + 0.05, 1e-4),
            upper_volume_0p001=transition(lambda a: free_vol(a, 1e-3), hi, 12.5, 1e-4),
            upper_volume_0p01=transition(lambda a: free_vol(a, 1e-2), hi, 12.5, 1e-4),
            lower_volume_0p001=transition(lambda a: free_vol(a, 1e-3), 4.0, lo + 0.05, 1e-4),
            lower_volume_0p01=transition(lambda a: free_vol(a, 1e-2), 4.0, lo + 0.05, 1e-4))
        up, low = out['exact']['upper_min_gap'], out['exact']['lower_min_gap']
        out['contact_just_past_upper'] = pieces(tilt(g, hp, up + 0.1) ^ sl)
        out['contact_just_below_lower'] = pieces(tilt(g, hp, low - 0.1) ^ sl)
        out['largest_min_gap_in_window'] = max(rows, key=lambda r: r[2])
        scans[str(hp)] = out
        print('[tilt] hold %.1f  free by min_gap %.2f..%.2f (single interval %s), 0.25 grid %.2f..%.2f ; by volume<0.001 %.2f..%.2f, grid %.2f..%.2f' % (
            hp, lo, hi, out['min_gap']['single_interval'], out['min_gap']['grid_0p25_first'], out['min_gap']['grid_0p25_last'],
            out['volume']['first_free'], out['volume']['last_free'], out['volume']['grid_0p25_first'], out['volume']['grid_0p25_last']))
        print('[tilt]   exact:', json.dumps({k: round(v, 3) for k, v in out['exact'].items()}))
        print('[tilt]   widest gap in the window (angle, vol, gap):', out['largest_min_gap_in_window'])
        print('[tilt]   contact just past upper (+0.1 deg):', json.dumps(out['contact_just_past_upper']))
        print('[tilt]   contact just below lower (-0.1 deg):', json.dumps(out['contact_just_below_lower']))
    res['scans'] = scans

    # smallest tooth-to-sled distance at v18's release angle
    tooth_box = box(-15.3, 15.3, -500, 500, 12.5, 15.999)
    tg = {}
    for label, holds in (('between notches', (52.5, 57.5, 62.5)), ('at a notch', (50.0, 55.0, 60.0, 65.0))):
        for hp in holds:
            g = gb.translate([0, hp - HP_EXPORT, 0])
            both = g ^ tooth_box
            parts = sorted(both.decompose(), key=lambda p: p.bounding_box()[1])
            assert len(parts) == 2, len(parts)
            tg['%s, hold %.1f' % (label, hp)] = dict(
                tooth2=float(tilt(parts[0], hp, RELEASE_DEG).min_gap(sl, 5.0)),
                tooth1=float(tilt(parts[1], hp, RELEASE_DEG).min_gap(sl, 5.0)),
                whole_grip=float(tilt(g, hp, RELEASE_DEG).min_gap(sl, 5.0)),
                whole_grip_overlap_mm3=vol(tilt(g, hp, RELEASE_DEG), sl))
    res['gap_at_release_deg'] = tg
    for k, v in tg.items():
        print('[tilt] gap at %.3f deg, %s: %s' % (RELEASE_DEG, k, json.dumps({a: round(b, 4) for a, b in v.items()})))

    # hook lift used at the release angle
    hp = 57.5
    g = gb.translate([0, hp - HP_EXPORT, 0])
    gt = tilt(g, hp, RELEASE_DEG)
    remaining = transition(lambda d: gt.translate([0, 0, d]).min_gap(sl, 5.0) > GAP_TOL, 0.0, 2.0, 1e-5)
    hook_cad = transition(lambda d: side_vol(gb.translate([0, 0, d]), sl) < EPS_V, 0.0, 3.0, 1e-5)
    t = math.radians(RELEASE_DEG)
    dy = fg['hook_y_range'][1] - piv_y                       # front end of the hook lips ahead of the pivot
    rise_tip = dy * math.sin(t) + (PIVOT_Z - fg['lip_tip_z']) * (1 - math.cos(t))
    rise_top = dy * math.sin(t) + (PIVOT_Z - fg['lip_top_z']) * (1 - math.cos(t))
    catch = solve(lambda a: dy * math.sin(math.radians(a)) + (PIVOT_Z - fg['lip_tip_z']) * (1 - math.cos(math.radians(a)))
                  - hook_cad, 5.0, 20.0)
    res['hook'] = dict(hook_free_lift_cad=hook_cad, hook_front_end_ahead_of_pivot=dy,
                       hook_rear_end_behind_pivot=piv_y - fg['hook_y_range'][0],
                       v18_formula_lift_needed=dy * math.tan(t),
                       calc_rise_of_lip_tip_at_release_deg=rise_tip, calc_rise_of_lip_flank_top_at_release_deg=rise_top,
                       measured_remaining_vertical_lift_at_release_deg=remaining,
                       measured_lift_used_at_release_deg=hook_cad - remaining,
                       calc_angle_at_which_lip_tip_rise_equals_hook_lift=catch)
    print('[tilt] hook:', json.dumps({k: round(v, 4) for k, v in res['hook'].items()}))
    return res


# ----------------------------------------------------------------------------------------- section: printed
def flat_undersides(t, z0):
    """Flat downward faces above the bed: {z: CrossSection of their footprint}."""
    fn, tri = t.face_normals, t.triangles
    sel = (fn[:, 2] < -0.999) & (tri[:, :, 2].min(axis=1) > z0 + 0.01)
    groups = {}
    for T in tri[sel]:
        groups.setdefault(round(float(T[0, 2]), 3), []).append(np.asarray(T[::-1, :2], dtype=float))
    return {z: CrossSection(polys, FillRule.Positive) for z, polys in groups.items()}


def as_printed(t, m, xy, foot, foot_layers, sag):
    """My layered stand-in for a print. Layers are anchored at the part's own bed (its lowest Z).
    Each 0.2 mm layer takes the CAD outline at its mid-height (1e-4 below it, so a face lying exactly on a
    mid-height counts as inside), grown by xy on every wall, plus foot on the first foot_layers layers.
    Each flat downward face above the bed gets a slab of thickness sag hung under it (footprint grown by xy)."""
    z0, z1 = float(t.bounds[0][2]), float(t.bounds[1][2])
    n = int(math.ceil((z1 - z0) / H - 1e-6))
    parts = []
    for k in range(1, n + 1):
        cs = m.slice(z0 + (k - 0.5) * H - 1e-4)
        if cs.is_empty():
            continue
        d = xy + (foot if k <= foot_layers else 0.0)
        if d > 0:
            cs = cs.offset(d, JoinType.Miter, 2.0)
        parts.append(cs.extrude(H).translate([0, 0, z0 + (k - 1) * H]))
    if sag > 0:
        for zf, region in flat_undersides(t, z0).items():
            r = region.offset(xy, JoinType.Miter, 2.0) if xy > 0 else region
            parts.append(r.extrude(sag + 0.02).translate([0, 0, zf - sag]))
    return Manifold.batch_boolean(parts, OpType.Add)


def hook_lift_layered(fg, xy, foot, foot_layers):
    """calculated: free lift of the stair-stepped lip under the stair-stepped rail flank.
    Lip layer k: Z z_bed+(k-1)H .. z_bed+kH, inner edge a_k = lip outline at mid-height - xy - foot(k).
    Rail layer j (on the sled's own 0.2 grid): outer edge b_j = rail outline at mid-height + xy.
    Layer k is caught by the lowest rail layer above it with b_j > a_k; lift = bottom_j - top_k."""
    zg, zs = fg['grip_bed_z'], fg['sled_bed_z']

    def u_lip(z):
        return fg['lip_tip_u'] + (z - fg['lip_tip_z']) / fg['lip_flank_slope'] if z < fg['lip_top_z'] else fg['lip_top_u']

    def u_rail(z):
        return (fg['rail_head_half_width'] - (fg['rail_head_lower_corner_z'] - z) / fg['rail_flank_slope']
                if z < fg['rail_head_lower_corner_z'] else fg['rail_head_half_width'])
    rail = []
    j = 1
    while zs + (j - 0.5) * H - 1e-4 < fg['rail_top_z']:
        zb = zs + (j - 1) * H
        if zb + H / 2 > fg['deck_top_z']:
            rail.append((j, zb, u_rail(zb + H / 2) + xy))
        j += 1
    per_layer = []
    for k in range(1, 12):
        zb = zg + (k - 1) * H
        zt = zb + H
        if zb + H / 2 >= fg['lip_top_z']:
            break                      # above the lip the groove has its plain wall: that is the side gap, not the hook
        a = u_lip(zb + H / 2) - xy - (foot if k <= foot_layers else 0.0)
        above = [(jj, b_z, b) for jj, b_z, b in rail if b_z >= zt - 1e-6]
        # caught = a real sideways overlap; 1e-4 keeps float32 line-to-line faces from counting
        hit = next(((jj, b_z, b) for jj, b_z, b in above if b > a + 1e-4), None)
        if hit is None:
            continue
        prev = [(jj, b_z, b) for jj, b_z, b in above if b_z < hit[1] - 1e-6]
        per_layer.append(dict(lip_layer=k, rail_layer=hit[0], lift=hit[1] - zt, lip_edge_u=a, rail_edge_u=hit[2],
                              overlap_width=hit[2] - a,
                              # combined sideways growth still needed before the rail layer below catches instead
                              growth_left_before_step_down=(a - prev[-1][2]) if prev else None))
    best = dict(min(per_layer, key=lambda r: r['lift']))
    # a lip layer stepping down one rail layer lowers the result only if its new lift is below the present minimum
    lowering = [r['growth_left_before_step_down'] for r in per_layer
                if r['growth_left_before_step_down'] is not None and r['lift'] - H < best['lift'] - 1e-9]
    best['growth_left_before_result_drops_by_one_layer'] = min(lowering) if lowering else None
    best['layer_phase_grip_bed_minus_sled_bed_over_H'] = (zg - zs) / H
    return best


def hook_lift_continuous(fg, xy, foot, foot_layers):
    """calculated, no stair-steps on the flanks: both flanks move sideways by xy; a footed layer is a 0.2 mm
    step whose top inner corner sits at (mid-height outline - xy - foot, top of the layer)."""
    lift = fg['calc_hook_lift_between_flank_lines'] - xy * (fg['lip_flank_slope'] + fg['rail_flank_slope'])
    for k in range(1, foot_layers + 1):
        zt = fg['grip_bed_z'] + k * H
        a = fg['lip_tip_u'] + ((k - 0.5) * H) / fg['lip_flank_slope'] - xy - foot
        z_rail = fg['rail_head_lower_corner_z'] - (fg['rail_head_half_width'] + xy - a) * fg['rail_flank_slope']
        lift = min(lift, z_rail - zt)
    return lift


def sec_printed(v18):
    tb, gb = load(v18 / 'assembly' / 'adjustable_crimp_b.stl')
    ts, sl = load(v18 / 'assembly' / 'low_captured_sled.stl')
    fg = flank_geometry(tb, gb, ts, sl)
    res = dict(flank_geometry=fg, deviations=DEV)
    rows = cad_gaps(gb, sl, 1.0)
    g_rail = min(min(r['gap_inner'], r['gap_outer']) for r in rows if r['kind'] == 'groove wall to rail head side')
    g_rib = min(min(r['gap_minus_x'], r['gap_plus_x']) for r in rows if r['kind'] == 'channel wall to rib side')
    rib_top = next(r['rib_top_Z'] for r in rows if r['kind'] == 'channel roof to rib top')
    ch_roof = next(r['roof_Z'] for r in rows if r['kind'] == 'channel roof to rib top')
    piv_y = HP_EXPORT + PIVOT_LOCAL_Y
    c = rib_top - PIVOT_Z
    V = np.asarray(tb.vertices)
    tooth = {}
    for name, zb in (('tooth2', 14.0), ('tooth1', 13.0)):
        s = V[(np.abs(V[:, 2] - zb) < 1e-4) & (np.abs(V[:, 0]) < 15.01)]
        tooth[name] = (float(s[:, 1].min()) - piv_y, PIVOT_Z - zb)
    hp = 57.5
    dy_hook = fg['hook_y_range'][1] - piv_y
    dy_tail = fg['grip_tail_y'] - piv_y                      # negative
    dy_rail_end = fg['rail_y_range'][1] - (hp + PIVOT_LOCAL_Y)
    fu = {name: {str(z): round(float(cs.area()), 3) for z, cs in flat_undersides(t, float(t.bounds[0][2])).items()}
          for name, t in (('grip_b', tb), ('sled', ts))}
    res['flat_downward_faces_above_bed_area_by_z'] = fu
    print('[printed] CAD inputs: groove-rail %.4f, channel-rib %.4f, rib top %.3f, channel roof %.3f, teeth (d, drop) %s' % (
        g_rail, g_rib, rib_top, ch_roof, tooth))
    print('[printed] flat downward faces above the bed, area by Z:', json.dumps(fu))

    # ---- closed forms (calculated)
    calc = {}
    for name, d in DEV.items():
        xy, foot, nl, sag = d['xy'], d['foot'], d['foot_layers'], d['sag']
        lay = hook_lift_layered(fg, xy, foot, nl)
        z_catch = fg['grip_bed_z'] + lay['lip_layer'] * H             # top of the lip layer that catches
        rel2 = release_angle(tooth['tooth2'][0] - xy, tooth['tooth2'][1] + sag, c)
        rel1 = release_angle(tooth['tooth1'][0] - xy, tooth['tooth1'][1] + sag, c)
        rel = max(rel1, rel2)

        def lip_rise(a, z=z_catch, xy=xy):
            t = math.radians(a)
            return (dy_hook + xy) * math.sin(t) + (PIVOT_Z - z) * (1 - math.cos(t))
        # top of the rail in the layered model: the last layer whose mid-height (less 1e-4) is still inside the rail
        rail_top_model = fg['sled_bed_z'] + H * len([1 for j in range(1, 200)
                                                    if fg['sled_bed_z'] + (j - 0.5) * H - 1e-4 < fg['rail_top_z']])
        row = dict(
            groove_wall_to_rail_side_seated=g_rail - 2 * xy,
            channel_wall_to_rib_above_foot=g_rib - 2 * xy,
            channel_wall_to_rib_on_foot_layers=g_rib - 2 * xy - foot,
            groove_foot_layers_to_rail_head_when_raised=g_rail - 2 * xy - foot,
            hook_lift_layered=lay, hook_lift_continuous=hook_lift_continuous(fg, xy, foot, nl),
            tooth2_rear_edge_above_rib_at_release_deg=corner_height(tooth['tooth2'][0] - xy, tooth['tooth2'][1] + sag, RELEASE_DEG) - c,
            tooth1_rear_edge_above_rib_at_release_deg=corner_height(tooth['tooth1'][0] - xy, tooth['tooth1'][1] + sag, RELEASE_DEG) - c,
            release_deg_tooth2=rel2, release_deg_tooth1=rel1, release_deg=rel,
            lip_rise_at_v18_release_deg=lip_rise(RELEASE_DEG), lip_rise_at_as_printed_release_deg=lip_rise(rel),
            hook_catch_deg=solve(lambda a: lip_rise(a) - lay['lift'], 1.0, 25.0),
            rail_top_in_layered_model=rail_top_model,
            # tail of the groove roof (sagged) coming down on the rail top; tail of the channel roof on the rib top
            groove_roof_tail_on_rail_top_deg=solve(
                lambda a: (dy_tail - xy) * math.sin(math.radians(a)) + (fg['groove_roof_z'] - sag - PIVOT_Z) * math.cos(math.radians(a))
                - (rail_top_model - PIVOT_Z), 0.0, 40.0),
            channel_roof_tail_on_rib_top_deg=solve(
                lambda a: (dy_tail - xy) * math.sin(math.radians(a)) + (ch_roof - sag - PIVOT_Z) * math.cos(math.radians(a))
                - (rib_top - PIVOT_Z), 0.0, 40.0))
        if nl:
            # tilt at which the top of the footed layers, at the far end of the rail, reaches the rail head underside
            row['foot_reaches_rail_head_deg_hold_57p5'] = release_angle(
                dy_rail_end, PIVOT_Z - (fg['grip_bed_z'] + nl * H), fg['rail_head_lower_corner_z'] - PIVOT_Z)
        calc[name] = row
        print('[printed][calc] %s: %s' % (name, json.dumps(
            {k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items() if k != 'hook_lift_layered'})))
        print('[printed][calc] %s hook lift layered: %s' % (name, json.dumps(
            {k: (round(v, 4) if isinstance(v, float) else v) for k, v in lay.items()})))
    res['calculated'] = calc

    # ---- layered model (cross-check), grip B and sled
    model = {}
    angles = [round(0.25 * i, 2) for i in range(53)]          # 0 .. 13 degrees
    for name, d in DEV.items():
        t0 = time.time()
        gp55 = as_printed(tb, gb, **d)
        sp = as_printed(ts, sl, **d)
        assert str(gp55.status()) == 'Error.NoError' and str(sp.status()) == 'Error.NoError'
        out = dict(grip_volume=float(gp55.volume()), sled_volume=float(sp.volume()),
                   grip_z=[float(gp55.bounding_box()[2]), float(gp55.bounding_box()[5])],
                   sled_z=[float(sp.bounding_box()[2]), float(sp.bounding_box()[5])])
        # calipers on the layered model, grip seated at hold 55, section at Y = 40 (plain slot)
        cg, cs = xz_section(gp55, 40.0), xz_section(sp, 40.0)
        cal = {}
        gi, si = x_intervals(cg, 14.1), x_intervals(cs, 14.1)
        vals = []
        for cx in (-RAIL_X, RAIL_X):
            lft, rgt, _, _ = side_gaps(gi, si, cx)
            vals += [lft, rgt]
        cal['groove wall to rail head side, Z 14.1'] = [min(vals), max(vals)]
        for z in (11.3, 11.5, 12.5):
            lft, rgt, _, _ = side_gaps(x_intervals(cg, z), x_intervals(cs, z), 0.0)
            cal['channel wall to rib side, Z %.1f' % z] = [min(lft, rgt), max(lft, rgt)]
        for z in (11.3, 11.5):                                # footed grip layers against the rail head band
            gi2 = x_intervals(cg, z)
            vals = []
            for cx in (-RAIL_X, RAIL_X):
                lft, rgt, _, _ = side_gaps(gi2, si, cx)
                vals += [lft, rgt]
            cal['groove wall at Z %.1f against rail head at Z 14.1' % z] = [min(vals), max(vals)]
        rt = z_intervals(cs, RAIL_X)[-1][1]
        cal['rail top Z / groove roof Z at X 29'] = [rt, min(lo for lo, hi in z_intervals(cg, RAIL_X) if lo > rt - 1.0)]
        cs_land, cg_land = xz_section(sp, 42.5), xz_section(gp55, 42.5)
        rbt = z_intervals(cs_land, 0.0)[-1][1]
        cal['rib top Z / channel roof Z at X 0, Y 42.5'] = [rbt, min(lo for lo, hi in z_intervals(cg_land, 0.0) if lo > rbt - 1.0)]
        cg_t = xz_section(gp55, 35.0)                          # through tooth 1 (Y 34..36)
        cal['tooth 1 underside Z at X 0, Y 35'] = z_intervals(cg_t, 0.0)[0][0]
        cg_t2 = xz_section(gp55, 25.0)                         # through tooth 2 (Y 24..26)
        cal['tooth 2 underside Z at X 0, Y 25'] = z_intervals(cg_t2, 0.0)[0][0]
        out['calipers'] = cal
        out['hook_free_lift'] = transition(lambda dz: side_vol(gp55.translate([0, 0, dz]), sp) < EPS_V, 0.0, 3.0, 1e-5)
        # tilt scan half-way between settings (hold 57.5), 0.25 degree grid
        gp = gp55.translate([0, 57.5 - HP_EXPORT, 0])
        rows_ = []
        for a in angles:
            ov = tilt(gp, 57.5, a) ^ sp
            v = max(0.0, float(ov.volume()))
            if v >= EPS_V:
                rows_.append([a, round(v, 4), round(float((ov ^ R_MID).volume()), 4),
                              round(float((ov ^ R_HEAD).volume()), 4), round(float((ov ^ R_LOW).volume()), 4)])
            else:
                rows_.append([a, round(v, 6), 0.0, 0.0, 0.0])
        out['scan_hold_57p5'] = rows_
        out['free_angles'] = [r[0] for r in rows_ if r[1] < EPS_V]
        out['teeth_clear_of_rib_from'] = next((r[0] for r in rows_ if r[2] < EPS_V and r[0] >= 3.0), None)
        ov = tilt(gp, 57.5, RELEASE_DEG) ^ sp
        out['overlap_at_release_deg_between_settings'] = dict(volume_mm3=max(0.0, float(ov.volume())), pieces=pieces(ov))
        gs = gp55                                              # at a setting (hold 55)
        ov2 = tilt(gs, 55.0, RELEASE_DEG) ^ sp
        out['overlap_at_release_deg_at_a_setting'] = dict(volume_mm3=max(0.0, float(ov2.volume())), pieces=pieces(ov2))
        out['seconds'] = round(time.time() - t0, 1)
        model[name] = out
        print('[printed][model] %s  (%.1f s)  grip Z %s sled Z %s' % (name, out['seconds'], out['grip_z'], out['sled_z']))
        print('[printed][model]   calipers:', json.dumps({k: ([round(x, 4) for x in v] if isinstance(v, list) else round(v, 4))
                                                         for k, v in cal.items()}))
        print('[printed][model]   hook free lift %.4f' % out['hook_free_lift'])
        print('[printed][model]   free angles (0.25 grid, hold 57.5):', out['free_angles'])
        print('[printed][model]   scan [deg, total, rib/teeth, rail heads, rail flanks/deck] where not free:')
        for r in rows_:
            if r[1] >= EPS_V and r[0] >= 2.0:
                print('[printed][model]     ', r)
        print('[printed][model]   at %.3f deg between settings: %.3f mm3, pieces %s' % (
            RELEASE_DEG, out['overlap_at_release_deg_between_settings']['volume_mm3'],
            json.dumps(out['overlap_at_release_deg_between_settings']['pieces'])))
        print('[printed][model]   at %.3f deg at a setting: %.3f mm3, pieces %s' % (
            RELEASE_DEG, out['overlap_at_release_deg_at_a_setting']['volume_mm3'],
            json.dumps(out['overlap_at_release_deg_at_a_setting']['pieces'])))
    res['layered_model'] = model
    return res


# ----------------------------------------------------------------------------------------- section: bed
def feature(name, p1, p2):
    """Which mating feature a bed-boundary edge belongs to, by its assembly coordinates."""
    if name.startswith('compact_frame'):
        if abs(p1[1]) < 1e-3 and abs(p2[1]) < 1e-3:
            return 'seam face (Y = 0)'

        def inb(p):
            return 49.0 <= abs(p[0]) <= 67.0 and -1e-3 <= p[1] <= 6.5
        if inb(p1) and inb(p2):
            return 'seam tooth outline' if name.endswith('_a') else 'seam socket outline'
        return 'other: outer perimeter, thumb walls, braces (not mating)'
    if name == 'low_captured_sled':
        if min(abs(p1[0]), abs(p2[0])) > 45.86:
            return 'flange side (|X| = 45.869)'
        if min(abs(p1[1]), abs(p2[1])) > 54.99:
            return 'sled end (|Y| = 55)'
        return 'corner radius (3 mm, in plan)'
    s = 1.0 if name.endswith('_b') else -1.0
    x1, y1 = s * p1[0], s * p1[1] - HP_EXPORT
    x2, y2 = s * p2[0], s * p2[1] - HP_EXPORT
    u1, u2 = abs(abs(x1) - RAIL_X), abs(abs(x2) - RAIL_X)
    if abs(y1 - 7) < 1e-3 and abs(y2 - 7) < 1e-3:
        return 'stop face, front (local Y = +7)'
    if abs(y1 + 45) < 1e-3 and abs(y2 + 45) < 1e-3:
        return 'tail face (local Y = -45)'
    if min(abs(x1), abs(x2)) > 37.9:
        return 'outer side and corner radius (|X| = 40)'
    if abs(abs(x1) - 15.5) < 1e-3 and abs(abs(x2) - 15.5) < 1e-3:
        return 'channel mouth (|X| = 15.5)'
    if max(y1, y2) <= -34 + 1e-3 and 6.0 < u1 < 7.31 and 6.0 < u2 < 7.31:
        return 'hook lip edge (local Y -45 to -34)'
    if abs(u1 - 7.3) < 1e-3 and abs(u2 - 7.3) < 1e-3:
        return 'groove mouth, plain slot (rail centre +/-7.3)'
    return 'unclassified'


def sec_bed(v18):
    res = {}
    for name in ('compact_frame_a', 'compact_frame_b', 'low_captured_sled', 'adjustable_crimp_a', 'adjustable_crimp_b'):
        tp = trimesh.load_mesh(str(v18 / 'print' / (name + '.stl')), process=True)
        ta = trimesh.load_mesh(str(v18 / 'assembly' / (name + '.stl')), process=True)
        assert np.allclose(tp.extents, ta.extents, atol=1e-3), name
        off = ta.bounds[0] - tp.bounds[0]
        fn, tri = tp.face_normals, tp.triangles
        bed = (tri[:, :, 2].max(axis=1) < 1e-4) & (fn[:, 2] < -0.999)
        feats = {}
        for (f1, f2), (v1, v2) in zip(tp.face_adjacency, tp.face_adjacency_edges):
            if bed[f1] == bed[f2]:
                continue
            n = fn[f2] if bed[f1] else fn[f1]
            p1, p2 = tp.vertices[v1] + off, tp.vertices[v2] + off
            length = float(np.linalg.norm(p1 - p2))
            kind = 'square' if abs(n[2]) <= 1e-3 else ('relieved' if n[2] < 0 else 'acute')
            # angle of the material at the bed edge: 90 = square wall, > 90 = chamfer or radius, < 90 = knife edge
            ang = 180.0 - math.degrees(math.acos(max(-1.0, min(1.0, -float(n[2])))))
            f = feats.setdefault(feature(name, p1, p2), dict(edges=0, length=0.0, square=0.0, relieved=0.0, acute=0.0,
                                                             min_material_angle=999.0, max_material_angle=0.0))
            f['edges'] += 1
            f['length'] += length
            f[kind] += length
            f['min_material_angle'] = min(f['min_material_angle'], ang)
            f['max_material_angle'] = max(f['max_material_angle'], ang)
        res[name] = dict(print_min_z=float(tp.bounds[0][2]), assembly_min_z=float(ta.bounds[0][2]),
                         bed_face_area=float(tp.area_faces[bed].sum()), bed_faces=int(bed.sum()), features=feats)
        print('[bed] %s  bed at assembly Z %.3f, bed face area %.1f mm2' % (name, ta.bounds[0][2], res[name]['bed_face_area']))
        for lab, f in sorted(feats.items()):
            print('[bed]    %-60s edges %4d  length %8.3f  square %8.3f  relieved %8.3f  acute %8.3f  angle %.2f..%.2f' % (
                lab, f['edges'], f['length'], f['square'], f['relieved'], f['acute'], f['min_material_angle'], f['max_material_angle']))
    # CAD gaps the first-layer arithmetic starts from
    _, fa = load(v18 / 'assembly' / 'compact_frame_a.stl')
    _, fb = load(v18 / 'assembly' / 'compact_frame_b.stl')
    _, sl = load(v18 / 'assembly' / 'low_captured_sled.stl')
    res['seam_butt'] = dict(overlap_as_exported_mm3=vol(fa, fb),
                            gap=transition(lambda d: vol(fa.translate([0, d, 0]), fb) < EPS_V, 0.0, 0.5, 1e-6))
    fl = []
    for Y in (40.0, 10.0):
        cf, cs = xz_section(fb, Y), xz_section(sl, Y)
        for z in (5.5, 7.5, 9.3):
            lft, rgt, sled_x, wall_x = side_gaps(x_intervals(cf, z), x_intervals(cs, z), 0.0)
            fl.append(dict(Y=Y, Z=z, sled_X=sled_x, wall_X=wall_x, gap_minus_x=lft, gap_plus_x=rgt))
    res['sled_flange_to_channel_wall'] = fl
    print('[bed] seam butt:', json.dumps(res['seam_butt']))
    for r in fl:
        print('[bed] flange: Y %5.1f Z %.1f sled X %s wall X %s gaps %.4f %.4f' % (
            r['Y'], r['Z'], [round(v, 4) for v in r['sled_X']], [round(v, 4) for v in r['wall_X']], r['gap_minus_x'], r['gap_plus_x']))
    calc = {}
    g_seam = 0.0 if res['seam_butt']['gap'] < 1e-4 else res['seam_butt']['gap']
    g_fl = min(min(r['gap_minus_x'], r['gap_plus_x']) for r in fl if r['Y'] == 40.0)
    for name in ('nominal', 'worst'):
        xy, foot = DEV[name]['xy'], DEV[name]['foot']
        calc[name] = dict(
            # both halves start on the bed at Z 0, so both seam faces carry a foot on the same layers
            seam_butt_above_foot=g_seam - 2 * xy, seam_butt_on_foot_layers=g_seam - 2 * xy - 2 * foot,
            feet_alone_hold_halves_apart=2 * foot,
            # the sled's foot (Z 5.4 up) faces the channel wall (Z 5.0 to 9.9); the frame's own foot is at Z 0, below it
            flange_above_foot=g_fl - 2 * xy, flange_on_foot_layers=g_fl - 2 * xy - foot)
    res['calculated_first_layer'] = calc
    print('[bed][calc]', json.dumps({k: {a: round(b, 4) for a, b in v.items()} for k, v in calc.items()}))
    return res


# ----------------------------------------------------------------------------------------- section: bambu
def sec_bambu(v18=None):
    proc = BAMBU / 'process'

    def prof(name):
        return json.loads((proc / (name + '.json')).read_text(encoding='utf-8'))

    def resolve(name, key):
        chain = []
        while name:
            p = prof(name)
            chain.append(name)
            if key in p:
                return p[key], name, chain
            name = p.get('inherits')
        return None, None, chain
    res = dict(vendor_file_version=json.loads((BAMBU.parent / 'BBL.json').read_text(encoding='utf-8')).get('version'))
    for name in ('0.20mm Standard @BBL A1', '0.20mm Standard @BBL X1C', '0.20mm Standard @BBL P1P'):
        rec = dict(compatible_printers=prof(name).get('compatible_printers'))
        for key in ('elefant_foot_compensation', 'layer_height', 'initial_layer_print_height'):
            val, where, chain = resolve(name, key)
            rec[key] = dict(value=val, set_in=where, chain=chain)
        res[name] = rec
        print('[bambu] %s: efc %s (set in %s); layer %s; first layer %s; printers %s' % (
            name, rec['elefant_foot_compensation']['value'], rec['elefant_foot_compensation']['set_in'],
            rec['layer_height']['value'], rec['initial_layer_print_height']['value'], rec['compatible_printers']))
    fil = BAMBU / 'filament'
    hits = [f.name for f in fil.glob('*.json') if 'elefant_foot' in f.read_text(encoding='utf-8', errors='ignore')]
    petg = sorted(f.name for f in fil.glob('Generic PETG @*.json'))
    res['filament_profiles_that_set_elefant_foot'] = hits
    res['generic_petg_filament_profiles'] = petg
    print('[bambu] vendor profile version %s; filament profiles that set elefant_foot: %d; Generic PETG profiles: %s' % (
        res['vendor_file_version'], len(hits), petg))
    return res


# ----------------------------------------------------------------------------------------- main
def _js(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, Path):
        return str(o)
    raise TypeError(type(o))


SECTIONS = dict(cad=sec_cad, tilt=sec_tilt, printed=sec_printed, bed=sec_bed, bambu=sec_bambu)


def main():
    v18 = find_v18()
    want = [a for a in sys.argv[1:] if a in SECTIONS] or list(SECTIONS)
    OUT.mkdir(parents=True, exist_ok=True)
    _selfcheck()
    print('v18 =', v18, '| sections =', want, flush=True)
    failed = []
    for name in want:
        t0 = time.time()
        try:
            res = SECTIONS[name](v18)
            (OUT / ('results_%s.json' % name)).write_text(json.dumps(res, indent=1, default=_js), encoding='utf-8')
            print('[%s] done in %.1f s -> %s' % (name, time.time() - t0, OUT / ('results_%s.json' % name)), flush=True)
        except Exception:
            failed.append(name)
            print('[%s] FAILED\n%s' % (name, traceback.format_exc()), flush=True)
    if failed:
        raise SystemExit('failed sections: %s' % failed)


if __name__ == '__main__':
    main()
