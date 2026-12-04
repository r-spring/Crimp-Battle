"""verify_M4.py - measure skeptic M4, Crimp Battle v19 panel.

Clusters
  K-07 / K-46  does the seam carry the pull in tension, or is it in compression in table play; does
               it open by its slack as the pull changes sides
  K-21         a pull angled above level lifts the front of the grip out of its notches

Written from scratch. Reads v18's exported assembly STLs in place (read only) and a few parameter
values as typed in v18/cad/build.py. Writes only v19/review/panel/work/verify_M4/measurements.json.

Run once:  python v19/review/panel/verify/verify_M4.py

Axes: X across, Y along the pull (A at -Y, B at +Y), Z up, millimetres. "local" means the grip
coordinates of build.py's cartridge(): crimp bar centred on local y = 0, finger face at -7,
terminal face at +7, tail at -45. Player B's grip is used throughout (front of the grip = +Y).
"""
from pathlib import Path
import json
import math
import time

import numpy as np
import trimesh
from manifold3d import Manifold, Mesh
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

WT = Path(__file__).resolve().parents[4]
V18 = Path(r'C:\Users\rober\Documents\3D Designs\Crimp Battle\v18')
OUT = WT / 'v19' / 'review' / 'panel' / 'work' / 'verify_M4'
OUT.mkdir(parents=True, exist_ok=True)

R = {}            # every measured number, dumped at the end
TOL = 1e-4        # mm3: two solids whose intersection is smaller than this do not overlap
T0 = time.time()
NBOOL = [0]


def say(*a):
    print(*a, flush=True)


def f4(v):
    return [round(float(x), 4) for x in v] if isinstance(v, (list, tuple, np.ndarray)) else round(float(v), 4)


# ---------------------------------------------------------------- loading and small helpers
def load(name):
    tm = trimesh.load_mesh(V18 / 'assembly' / (name + '.stl'), process=True)
    m = Manifold(Mesh(np.asarray(tm.vertices, dtype=np.float32), np.asarray(tm.faces, dtype=np.uint32)))
    assert str(m.status()) == 'Error.NoError' and m.volume() > 0, (name, str(m.status()))
    assert abs(m.volume() - tm.volume) < 1.0, (name, m.volume(), tm.volume)
    return tm, m


def mbox(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def to_tm(m):
    mg = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mg.vert_properties, dtype=float)[:, :3],
                           faces=np.asarray(mg.tri_verts, dtype=np.int64), process=True)


def ov(a, b):
    NBOOL[0] += 1
    return float((a ^ b).volume())


def free(a, b):
    return ov(a, b) < TOL


def comps(inter):
    """Bounding box and volume of each connected piece of an intersection."""
    out = []
    if inter.is_empty():
        return out
    for c in inter.decompose():
        v = float(c.volume())
        if v < 1e-9:
            continue
        bb = c.bounding_box()
        out.append(dict(vol_mm3=round(v, 5), x=f4([bb[0], bb[3]]), y=f4([bb[1], bb[4]]), z=f4([bb[2], bb[5]])))
    return out


def plane_region(tm, axis, value, nsign, tol=3e-4):
    """Union of the triangles lying in the plane coord[axis] == value whose outward normal has sign
    nsign along that axis, as a shapely polygon in the two remaining axes (kept in x, y, z order)."""
    tri = tm.triangles
    mask = (np.max(np.abs(tri[:, :, axis] - value), axis=1) < tol) & (nsign * tm.face_normals[:, axis] > 0.999)
    others = [i for i in range(3) if i != axis]
    polys = [Polygon(t[:, others]) for t in tri[mask]]
    polys = [p for p in polys if p.area > 1e-10]
    return unary_union(polys) if polys else Polygon()


def planes(tm, axis, nsign, lo=-1e9, hi=1e9):
    """(coordinate, area) of every axis-aligned planar patch with the given normal sign."""
    tri = tm.triangles
    c = tri[:, :, axis]
    mask = (nsign * tm.face_normals[:, axis] > 0.999) & (np.ptp(c, axis=1) < 6e-4)
    out = {}
    for v, a in zip(c[mask].mean(axis=1), tm.area_faces[mask]):
        if lo <= v <= hi:
            k = round(float(v), 3)
            out[k] = out.get(k, 0.0) + float(a)
    return sorted(out.items())


def band_area(poly, z0, z1):
    return float(poly.intersection(sbox(-500, z0, 500, z1)).area)


def x_intervals(poly, z):
    seg = poly.intersection(LineString([(-500, z), (500, z)]))
    geoms = list(getattr(seg, 'geoms', [seg]))
    return [f4([g.bounds[0], g.bounds[2]]) for g in geoms if not g.is_empty and g.length > 1e-6]


def segments(poly):
    """Boundary segments ((x0,y0),(x1,y1)) of a (multi)polygon after removing collinear points."""
    out = []
    for g in getattr(poly, 'geoms', [poly]):
        g = g.simplify(1e-6)
        for ring in [g.exterior] + list(g.interiors):
            c = list(ring.coords)
            out += list(zip(c[:-1], c[1:]))
    return out


def seglen(s):
    return math.hypot(s[1][0] - s[0][0], s[1][1] - s[0][1])


fa, am = load('compact_frame_a')
fb, bm = load('compact_frame_b')
sl, sm = load('low_captured_sled')
gb, gm = load('adjustable_crimp_b')
HP0 = 55.0                                       # hold position of the exported grip B (build.py:23)
assert abs(gb.bounds[1][1] - (HP0 + 7.0)) < 1e-3, gb.bounds
gl = gb.copy()
gl.apply_translation([0, -HP0, 0])               # grip in local coordinates (trimesh)
glm = gm.translate([0, -HP0, 0])                 # grip in local coordinates (manifold)
RHO = 1.27e-6                                    # kg/mm3, solid PETG (upper bound on part mass)
G = 9.81

# =================================================================== K-07 / K-46: the seam
say('=== K-07 / K-46 : seam at Y = 0 ===')
A_face = plane_region(fa, 1, 0.0, +1)            # half A's faces on the seam plane, normal +Y; coords (x, z)
B_face = plane_region(fb, 1, 0.0, -1)
co = A_face.intersection(B_face)
bands = [(0, 5), (5, 9.9), (9.9, 16), (16, 19), (19, 60)]
k07 = dict(
    butt_face_A_mm2=f4(A_face.area), butt_face_B_mm2=f4(B_face.area), coincident_mm2=f4(co.area),
    coincident_bounds_xz=f4(co.bounds), coincident_centroid_z=f4(co.centroid.y),
    coincident_by_z_band={f'{a}-{b}': f4(band_area(co, a, b)) for a, b in bands},
    coincident_x_intervals={str(z): x_intervals(co, z) for z in (2.5, 7.5, 13.0, 17.5)})
slab = am ^ mbox(-300, 300, -0.6, -0.5, -5, 60)  # section of half A just inside the seam
k07['section_at_seam_mm2'] = f4(slab.volume() / 0.1)
k07['section_centroid_z'] = f4(to_tm(slab).center_mass[2])
k07['section_top_z'] = f4(slab.bounding_box()[5])
for key, val in k07.items():
    say(' ', key, val)

# seam slack: free travel of half A away from half B along Y before the tooth flanks touch
def sep(d):
    return ov(am.translate([0, -d, 0]), bm)

slack_samples = {d: round(sep(d), 5) for d in (0.0, 0.05, 0.10, 0.15, 0.20, 0.205, 0.21, 0.215, 0.22, 0.25, 0.30, 0.50)}
lo, hi = 0.0, 0.5
touch = sep(0.0) + 1e-5                           # overlap volume that counts as "the flanks have met"
assert sep(hi) > touch
for _ in range(30):
    mid = (lo + hi) / 2
    if sep(mid) < touch:
        lo = mid
    else:
        hi = mid
n_, w_, L_, fit_ = 4.0, 8.0, 6.0, 0.2             # build.py:62-63 seam_tooth_neck_half, head_half, reach, seam_fit
st = (w_ - n_) / (L_ + 2.0)                       # tooth flank dx/dy: the prism runs from y = -2 to y = L (build.py:101)
ss = (w_ - n_) / (L_ + fit_ + 2.0)                # socket flank dx/dy: from y = -2 to y = L + fit
slack_calc = (fit_ - (st - ss) * (L_ + 2.0)) / ss # first touch is at the tooth tip corner, y = L - d
k07['seam_slack_measured_mm'] = f4(hi)
k07['seam_slack_calculated_mm'] = f4(slack_calc)
k07['seam_slack_build_py_formula_mm'] = f4(fit_ / ((w_ - n_) / L_))
k07['separation_overlap_mm3_by_d'] = slack_samples
say('  slack measured', f4(hi), 'calculated', f4(slack_calc), 'build.py formula', f4(fit_ / ((w_ - n_) / L_)))
say('  overlap by separation', slack_samples)

# win-stop contact: grip terminal face against the palm inner wall
wall_candidates = planes(fb, 1, -1, 100, 120)
wall_y = max(wall_candidates, key=lambda t: t[1])[0]
wall_y = float(np.mean([v for v in fb.vertices[:, 1] if abs(v - wall_y) < 2e-3]))
wall = plane_region(fb, 1, wall_y, -1)
term = plane_region(gb, 1, HP0 + 7.0, +1)
stop = wall.intersection(term)
win0 = wall_y - (HP0 + 7.0)
k07['palm_inner_wall_y'] = f4(wall_y)
k07['palm_inner_wall_planar_bounds_xz'] = f4(wall.bounds)
k07['stop_contact_planar_mm2'] = f4(stop.area)
k07['stop_contact_bounds_xz'] = f4(stop.bounds)
k07['stop_contact_centroid_z'] = f4(stop.centroid.y)
k07['grip_terminal_face_mm2'] = f4(term.area)
k07['stop_overlap_at_limit_mm3'] = round(ov(gm.translate([0, win0, 0]), bm), 6)
k07['stop_contact_by_volume_method_mm2'] = f4(ov(gm.translate([0, win0 + 0.1, 0]), bm) / 0.1)
k07['win_travel_by_setting_mm'] = {str(hp): f4(wall_y - (hp + 7.0)) for hp in (50, 55, 60, 65)}
back_candidates = planes(fb, 1, -1, 105, wall_y - 0.01)
back_y = max(back_candidates, key=lambda t: t[1])[0]
back = plane_region(fb, 1, back_y, -1, tol=2e-3).intersection(plane_region(sl, 1, float(sl.bounds[1][1]), +1))
k07['backup_stop_face_y'] = f4(back_y)
k07['backup_stop_contact_mm2'] = f4(back.area)
k07['backup_stop_contact_bounds_xz'] = f4(back.bounds)
k07['sled_short_of_backup_stop_at_win_mm'] = {str(hp): f4((back_y - sl.bounds[1][1]) - (wall_y - (hp + 7.0))) for hp in (50, 55, 60, 65)}
k07['sled_length_left_in_loser_half_at_reach90_win_mm'] = f4(sl.bounds[1][1] - (wall_y - 57.0))
for key in ('palm_inner_wall_y', 'palm_inner_wall_planar_bounds_xz', 'stop_contact_planar_mm2', 'stop_contact_bounds_xz',
            'stop_contact_centroid_z', 'grip_terminal_face_mm2', 'stop_overlap_at_limit_mm3', 'stop_contact_by_volume_method_mm2',
            'win_travel_by_setting_mm', 'backup_stop_face_y', 'backup_stop_contact_mm2', 'backup_stop_contact_bounds_xz',
            'sled_short_of_backup_stop_at_win_mm', 'sled_length_left_in_loser_half_at_reach90_win_mm'):
    say(' ', key, k07[key])

# load-line heights: finger face, crimp top, palm ramp
finger = plane_region(gb, 1, HP0 - 7.0, -1)
k07['finger_face_planar_bounds_xz'] = f4(finger.bounds)
k07['finger_face_mm2'] = f4(finger.area)
k07['crimp_top_z'] = f4(gb.bounds[1][2])
k07['grip_up_facing_planes'] = [(z, f4(a)) for z, a in planes(gb, 2, +1) if a > 50]
nrm = fb.face_normals
tri = fb.triangles
s2 = math.sqrt(0.5)
mask = ((np.abs(nrm[:, 0]) < 1e-3) & (np.abs(nrm[:, 1] - s2) < 1e-3) & (np.abs(nrm[:, 2] - s2) < 1e-3)
        & (np.abs(tri[:, :, 0]).max(axis=1) <= 57.001) & (fb.area_faces > 1.0))
pts = tri[mask].reshape(-1, 3)
ramp_y = [float(pts[:, 1].min()), float(pts[:, 1].max())]
ramp_z = [float(pts[:, 2].max()), float(pts[:, 2].min())]         # z at ramp_y[0], z at ramp_y[1]
crest_z = float(fb.vertices[:, 2].max())
crest_y = fb.vertices[fb.vertices[:, 2] > crest_z - 1e-3][:, 1]
k07['palm_ramp_planar_y'] = f4(ramp_y)
k07['palm_ramp_planar_z_at_those_y'] = f4(ramp_z)
k07['palm_ramp_planar_mm2'] = f4(fb.area_faces[mask].sum())
k07['palm_ramp_pitch_deg'] = f4(math.degrees(math.atan2(ramp_z[0] - ramp_z[1], ramp_y[1] - ramp_y[0])))
k07['palm_crest_z'] = f4(crest_z)
k07['palm_crest_y'] = f4([crest_y.min(), crest_y.max()])
k07['wrist_edge_y'] = f4(fb.bounds[1][1])
k07['thumb_face_at_wrist_edge_bounds_xz'] = f4(plane_region(fb, 1, float(fb.bounds[1][1]), +1).bounds)
k07['volume_mm3'] = dict(frame_a=f4(fa.volume), frame_b=f4(fb.volume), sled=f4(sl.volume), grip=f4(gb.volume))
k07['weight_N_solid_petg'] = {k: f4(v * RHO * G) for k, v in k07['volume_mm3'].items()}
for key in ('finger_face_planar_bounds_xz', 'finger_face_mm2', 'crimp_top_z', 'grip_up_facing_planes', 'palm_ramp_planar_y',
            'palm_ramp_planar_z_at_those_y', 'palm_ramp_planar_mm2', 'palm_ramp_pitch_deg', 'palm_crest_z', 'palm_crest_y',
            'wrist_edge_y', 'thumb_face_at_wrist_edge_bounds_xz', 'volume_mm3', 'weight_N_solid_petg'):
    say(' ', key, k07[key])

# ---- K-07 statics, from the measured geometry (formulas in verify_M4.md)
P = 1000.0
z_top_boss = float(co.bounds[3])                               # top of the butt faces (bosses)
z_top_wall = 16.0
ramp_mid = ((ramp_y[0] + ramp_y[1]) / 2, (ramp_z[0] + ramp_z[1]) / 2)
contacts = {'ramp lower end': (ramp_y[1], ramp_z[1]), 'cluster Z 20': (ramp_y[0] + ramp_z[0] - 20.0, 20.0),
            'ramp middle': ramp_mid, 'cluster Z 28': (ramp_y[0] + ramp_z[0] - 28.0, 28.0), 'ramp upper end': (ramp_y[0], ramp_z[0])}
rows = []
for name, (yp, zp) in contacts.items():
    row = dict(palm_contact=name, y=f4(yp), z=f4(zp))
    for label, zr in (('boss_top', z_top_boss), ('wall_top', z_top_wall), ('section_centroid', k07['section_centroid_z'])):
        row[f'opening_Nm_about_{label}'] = f4(P * (zp - zr) / 1000.0)
    row['down_force_needed_N_table_reacted'] = f4(max(0.0, P * (zp - z_top_boss) / yp))
    row['down_force_needed_N_reacted_55mm_out'] = f4(max(0.0, P * (zp - z_top_boss) / (yp - 55.0)))
    row['closing_Nm_at_250N_475N'] = f4([250 * yp / 1000.0, 475 * yp / 1000.0])
    row['closing_Nm_at_250N_475N_reacted_55mm_out'] = f4([250 * (yp - 55.0) / 1000.0, 475 * (yp - 55.0) / 1000.0])
    rows.append(row)
    say('  statics', row)
k07['statics_at_1000N'] = rows
k07['ramp_friction_cone_min_down_over_push'] = {str(mu): f4((1 - mu) / (1 + mu)) for mu in (0.4, 0.5, 0.62, 0.72, 0.84, 1.0)}
z_teeth_mid = z_top_boss / 2.0
k07['hand_held_tooth_tension_over_push'] = {name: f4((zp - z_top_boss) / (z_top_boss - z_teeth_mid)) for name, (yp, zp) in contacts.items()}
# win stop, winner's half: opening = F_A (z_p - z_top) - (F_A - F_B)(z_s - z_top)
zs = float(stop.centroid.y)
k07['win_stop_opening_Nm_winner_half'] = {
    f'F_A=1000,F_B={fb_}': {name: f4((1000.0 * (zp - z_top_boss) - (1000.0 - fb_) * (zs - z_top_boss)) / 1000.0)
                            for name, (yp, zp) in contacts.items()} for fb_ in (0.0, 500.0, 1000.0)}
say('  ramp friction cone, minimum down/push', k07['ramp_friction_cone_min_down_over_push'])
say('  hand-held tooth tension / push', k07['hand_held_tooth_tension_over_push'])
say('  win stop opening moment on the winner half', k07['win_stop_opening_Nm_winner_half'])
R['K-07'] = k07

# ---- K-46 extras: square seam edges, boss step, boss ends
k46 = {}
for letter, tm in (('A', fa), ('B', fb)):
    top19 = plane_region(tm, 2, 19.0, +1)                       # (x, y)
    top16 = plane_region(tm, 2, 16.0, +1)
    seam19 = rim19 = seam16 = 0.0
    for s in segments(top19):
        (x0, y0), (x1, y1) = s
        if abs(y0) < 1e-3 and abs(y1) < 1e-3:
            seam19 += seglen(s)
        elif min(y0, y1) > -1e-3 and max(y0, y1) < 6.3 and not (abs(x0 - x1) < 1e-6 and min(abs(abs(x0) - 46.0), abs(abs(x0) - 70.0)) < 1e-3):
            rim19 += seglen(s)
    for s in segments(top16):
        (x0, y0), (x1, y1) = s
        if abs(y0) < 1e-3 and abs(y1) < 1e-3:
            seam16 += seglen(s)
    face = A_face if letter == 'A' else B_face                  # (x, z)
    vert = {}
    horiz = {}
    for s in segments(face):
        (x0, z0), (x1, z1) = s
        if abs(x0 - x1) < 1e-6:
            vert[round(abs(x0), 3)] = vert.get(round(abs(x0), 3), 0.0) + seglen(s)
        elif abs(z0 - z1) < 1e-6:
            horiz[round(z0, 3)] = horiz.get(round(z0, 3), 0.0) + seglen(s)
    k46[letter] = dict(boss_top_bounds_xy=f4(top19.bounds), boss_top_mm2=f4(top19.area),
                       seam_edge_on_boss_tops_z19_mm=f4(seam19), tooth_or_socket_rim_on_boss_tops_z19_mm=f4(rim19),
                       seam_edge_on_wall_tops_z16_mm=f4(seam16),
                       seam_face_vertical_edges_by_abs_x_mm={str(k): f4(v) for k, v in sorted(vert.items())},
                       seam_face_horizontal_edges_by_z_mm={str(k): f4(v) for k, v in sorted(horiz.items())},
                       seam_face_perimeter_mm=f4(sum(seglen(s) for s in segments(face))))
    say('  K-46 half', letter, k46[letter])
ups = planes(fb, 2, +1, 15.5, 19.5)
k46['up_facing_planes_z15p5_to_19p5_half_B'] = [(z, f4(a)) for z, a in ups]
end = plane_region(fb, 1, 18.0, +1)                             # boss end faces of half B, normal +Y, coords (x, z)
k46['boss_end_face_y'] = 18.0
k46['boss_end_face_bounds_xz'] = f4(end.bounds)
k46['boss_end_face_mm2'] = f4(end.area)
k46['boss_end_face_x_intervals_at_z17p5_and_z8'] = [x_intervals(end, 17.5), x_intervals(end, 8.0)]
tri = fb.triangles
nrm = fb.face_normals
cen = tri.mean(axis=1)
inboss = (np.abs(cen[:, 0]) > 45.9) & (np.abs(cen[:, 0]) < 70.1) & (cen[:, 1] < 18.1) & (cen[:, 2] > 15.9)
k46['sloped_faces_on_bosses_half_B'] = int(np.sum(inboss & (np.abs(nrm[:, 2]) > 0.05) & (np.abs(nrm[:, 2]) < 0.95)))
lipx = [x for x, a in planes(fb, 0, -1, 30, 60) if a > 100]
k46['inner_faces_normal_minus_x_between_x30_x60'] = [(x, f4(a)) for x, a in planes(fb, 0, -1, 30, 60) if a > 20]
k46['boss_inner_face_bounds_yz'] = f4(plane_region(fb, 0, 46.0, -1).bounds)
k46['boss_inner_side_to_lip_edge_mm'] = f4(46.0 - min(lipx))
for key in ('up_facing_planes_z15p5_to_19p5_half_B', 'boss_end_face_bounds_xz', 'boss_end_face_mm2',
            'boss_end_face_x_intervals_at_z17p5_and_z8', 'sloped_faces_on_bosses_half_B',
            'inner_faces_normal_minus_x_between_x30_x60', 'boss_inner_face_bounds_yz', 'boss_inner_side_to_lip_edge_mm'):
    say(' ', key, k46[key])
R['K-46'] = k46
say('  [seam part done at %.1f s, %d booleans]' % (time.time() - T0, NBOOL[0]))

# =================================================================== K-21: the grip
say('=== K-21 : grip on the sled ===')
k21 = {}
# ---- features of the grip (local coordinates)
fin = plane_region(gl, 1, -7.0, -1)
ter = plane_region(gl, 1, +7.0, +1)
k21['finger_face_local_y'] = -7.0
k21['finger_face_planar_bounds_xz'] = f4(fin.bounds)
k21['finger_face_mid_z'] = f4((fin.bounds[1] + fin.bounds[3]) / 2)
k21['terminal_face_bounds_xz'] = f4(ter.bounds)
k21['grip_bounds_local'] = f4(gl.bounds.reshape(-1))
k21['grip_down_facing_planes'] = [(z, f4(a)) for z, a in planes(gl, 2, -1) if a > 5]
k21['grip_faces_normal_plus_y'] = [(y, f4(a)) for y, a in planes(gl, 1, +1) if a > 5]
k21['grip_faces_normal_minus_y'] = [(y, f4(a)) for y, a in planes(gl, 1, -1) if a > 5]
teeth = {}
for name, yb in (('tooth1', -19.0), ('tooth2', -29.0)):
    reg = plane_region(gl, 1, yb, +1)
    teeth[name] = dict(bearing_face_local_y=yb, bounds_xz=f4(reg.bounds), mm2=f4(reg.area))
k21['teeth'] = teeth
nrm = gl.face_normals
tri = gl.triangles
lipmask = (nrm[:, 2] > 0.5) & (np.abs(nrm[:, 0]) > 0.3) & (np.abs(nrm[:, 1]) < 1e-3)
lp = tri[lipmask].reshape(-1, 3)
k21['hook_lip_faces'] = dict(local_y=f4([lp[:, 1].min(), lp[:, 1].max()]), z=f4([lp[:, 2].min(), lp[:, 2].max()]),
                             abs_x=f4([np.abs(lp[:, 0]).min(), np.abs(lp[:, 0]).max()]), triangles=int(lipmask.sum()))
LIP_REAR, LIP_FRONT = float(lp[:, 1].min()), float(lp[:, 1].max())
cm = gl.center_mass
k21['grip_volume_mm3'] = f4(gl.volume)
k21['grip_mass_g_solid_petg'] = f4(gl.volume * RHO * 1000)
k21['grip_centre_of_mass_local_yz'] = f4([cm[1], cm[2]])
for key, val in k21.items():
    say(' ', key, val)

# ---- features of the sled (+Y half)
ks = {}
nrm = sl.face_normals
tri = sl.triangles
fl = (nrm[:, 2] < -0.5) & (np.abs(nrm[:, 0]) > 0.3) & (np.abs(nrm[:, 1]) < 1e-3) & (tri[:, :, 1].min(axis=1) > 0)
fp = tri[fl].reshape(-1, 3)
ks['rail_flank_faces'] = dict(y=f4([fp[:, 1].min(), fp[:, 1].max()]), z=f4([fp[:, 2].min(), fp[:, 2].max()]),
                              abs_x=f4([np.abs(fp[:, 0]).min(), np.abs(fp[:, 0]).max()]))
RAIL_END = float(fp[:, 1].max())
ks['up_facing_planes'] = [(z, f4(a)) for z, a in planes(sl, 2, +1) if a > 20]
cen = tri.mean(axis=1)
inrib = (np.abs(tri[:, :, 0]).max(axis=1) <= 15.01) & (tri[:, :, 2].min(axis=1) >= 12.99) & (tri[:, :, 2].max(axis=1) <= 15.01) & (cen[:, 1] > 0)
wm = {}
for sign in (+1, -1):
    m_ = inrib & (sign * nrm[:, 1] > 0.999)
    for v, a in zip(tri[m_][:, :, 1].mean(axis=1), sl.area_faces[m_]):
        k = (round(float(v), 3), sign)
        wm[k] = wm.get(k, 0.0) + float(a)
ks['notch_walls_y_normalsign_area'] = [(k[0], k[1], f4(a)) for k, a in sorted(wm.items())]
ks['sled_end_y'] = f4(sl.bounds[1][1])
ribend = plane_region(sl, 1, RAIL_END, +1)
ks['faces_at_rail_end_normal_plus_y_bounds_xz'] = f4(ribend.bounds)
ks['faces_at_rail_end_x_intervals_at_z14'] = x_intervals(ribend, 14.0)
for key, val in ks.items():
    say('  sled', key, val)
k21['sled'] = ks
RIB_TOP = 15.0
e1 = RIB_TOP - teeth['tooth1']['bounds_xz'][1]
e2 = RIB_TOP - teeth['tooth2']['bounds_xz'][1]
w1 = teeth['tooth1']['bounds_xz'][2] - teeth['tooth1']['bounds_xz'][0]
zt_nominal = (w1 * e1 * (RIB_TOP - e1 / 2) + w1 * e2 * (RIB_TOP - e2 / 2)) / (w1 * (e1 + e2))
yt_nominal = (e1 * (-19.0) + e2 * (-29.0)) / (e1 + e2)
k21['tooth_engagement_nominal_mm'] = f4([e1, e2])
k21['tooth_bearing_area_nominal_mm2'] = f4(w1 * (e1 + e2))
k21['tooth_reaction_height_nominal_z'] = f4(zt_nominal)
k21['tooth_reaction_local_y_nominal'] = f4(yt_nominal)
say('  tooth engagement', f4([e1, e2]), 'bearing', f4(w1 * (e1 + e2)), 'reaction z', f4(zt_nominal), 'local y', f4(yt_nominal))


# ---- poses
def pose(theta, dz=0.0, hp=HP0, piv=(-20.0, 13.0)):
    """Grip at hold position hp, tilted theta degrees nose-up about the X axis through the local
    point piv = (y, z), then raised dz."""
    py, pz = piv
    return glm.translate([0, -py, -pz]).rotate([theta, 0, 0]).translate([0, py + hp, pz + dz])


def pt(theta, dz, hp, p, piv=(-20.0, 13.0)):
    th = math.radians(theta)
    y, z = p[0] - piv[0], p[1] - piv[1]
    return (piv[0] + hp + y * math.cos(th) - z * math.sin(th), piv[1] + dz + y * math.sin(th) + z * math.cos(th))


def z_interval(theta, hp=HP0, piv=(-20.0, 13.0), zmin=-0.6, zmax=2.0, step=0.02):
    """Lowest free band of vertical position for a given tilt: (z_lo, z_hi) or None."""
    zs = np.arange(zmin, zmax + 1e-9, step)
    i0 = None
    for i, z in enumerate(zs):
        if free(pose(theta, float(z), hp, piv), sm):
            i0 = i
            break
    if i0 is None:
        return None
    i1 = i0
    while i1 + 1 < len(zs) and free(pose(theta, float(zs[i1 + 1]), hp, piv), sm):
        i1 += 1
    lo_ = float(zs[i0])
    if i0 > 0:
        a, b = float(zs[i0 - 1]), float(zs[i0])
        for _ in range(11):
            mid_ = (a + b) / 2
            if free(pose(theta, mid_, hp, piv), sm):
                b = mid_
            else:
                a = mid_
        lo_ = b
    hi_ = float(zs[i1])
    if i1 + 1 < len(zs):
        a, b = float(zs[i1]), float(zs[i1 + 1])
        for _ in range(11):
            mid_ = (a + b) / 2
            if free(pose(theta, mid_, hp, piv), sm):
                a = mid_
            else:
                b = mid_
        hi_ = a
    return lo_, hi_


# ---- vertical play of the seated grip (lift before the hook lips catch the rail flanks)
iv0 = z_interval(0.0)
PLAY = iv0[1]
k21['seated_free_vertical_band_mm'] = f4(iv0)
say('  seated grip: free vertical band', f4(iv0))

# ---- where the lips bear when the grip is tilted nose-up or nose-down (the real pivot)
piv_probe = {}
for th in (+1.0, -1.0):
    iv = z_interval(th)
    c = comps(pose(th, iv[1] + 0.03) ^ sm)
    piv_probe['nose-up 1 deg' if th > 0 else 'nose-down 1 deg'] = dict(
        free_band=f4(iv), lip_contact_local_y=f4([min(x['y'][0] for x in c) - HP0, max(x['y'][1] for x in c) - HP0]),
        lip_contact_z=f4([min(x['z'][0] for x in c), max(x['z'][1] for x in c)]), pieces=len(c))
    say('  lip contact,', 'nose-up 1 deg' if th > 0 else 'nose-down 1 deg', piv_probe['nose-up 1 deg' if th > 0 else 'nose-down 1 deg'])
k21['lip_contact_probe'] = piv_probe

# ---- pose under a level pull: the pull couple turns the grip nose-down until it is wedged between a
#      front support (pushing up) and the hook lips (holding the tail down)
wedge = {}
for hp in (50.0, 55.0, 60.0, 65.0):
    a, b = -4.0, 0.0
    assert z_interval(a, hp) is None
    for _ in range(11):
        mid = (a + b) / 2
        if z_interval(mid, hp) is None:
            a = mid
        else:
            b = mid
    lo_, hi_ = z_interval(b, hp)
    zm = (lo_ + hi_) / 2
    sup = comps(pose(b, lo_ - 0.03, hp) ^ sm)
    lip = comps(pose(b, hi_ + 0.03, hp) ^ sm)
    corner = {k: pt(b, zm, hp, p) for k, p in (('t1_front_bottom', (-19.0, 13.0)), ('t1_rear_bottom', (-21.0, 13.0)),
                                               ('t2_front_bottom', (-29.0, 14.0)), ('t2_rear_bottom', (-31.0, 14.0)))}
    eng1 = max(0.0, RIB_TOP - corner['t1_front_bottom'][1])
    eng2 = max(0.0, RIB_TOP - corner['t2_front_bottom'][1])
    zt = (eng1 * (RIB_TOP - eng1 / 2) + eng2 * (RIB_TOP - eng2 / 2)) / (eng1 + eng2)
    wedge[str(int(hp))] = dict(tilt_deg=f4(b), free_band=f4([lo_, hi_]),
                               support_contact_local_y=f4([min(x['y'][0] for x in sup) - hp, max(x['y'][1] for x in sup) - hp]),
                               support_contact_z=f4([min(x['z'][0] for x in sup), max(x['z'][1] for x in sup)]),
                               support_pieces=[dict(y_local=f4([x['y'][0] - hp, x['y'][1] - hp]), z=x['z'], abs_x=f4(sorted(abs(v) for v in x['x']))) for x in sup],
                               lip_contact_local_y=f4([min(x['y'][0] for x in lip) - hp, max(x['y'][1] for x in lip) - hp]),
                               tooth1_bearing_depth_mm=f4(eng1), tooth2_bearing_depth_mm=f4(eng2),
                               bearing_area_mm2=f4(w1 * (eng1 + eng2)), tooth_reaction_z=f4(zt))
    say('  level-pull pose, setting', int(hp), wedge[str(int(hp))])
k21['pose_under_level_pull'] = wedge

# ---- tilt that lets the grip slide (teeth clear of the rib over a whole 5 mm pitch)
PN = (-40.0, 15.5)                                 # v18's nominal pivot: hook centre, rail top (build.py:400, 406)
def clear_nominal(th):
    return all(free(pose(th, 0.0, HP0 + float(d), PN), sm) for d in np.linspace(0, 5.0, 26))

a, b = 4.0, 8.0
assert clear_nominal(b) and not clear_nominal(a)
for _ in range(12):
    mid = (a + b) / 2
    if clear_nominal(mid):
        b = mid
    else:
        a = mid
REL_NOM = b
k21['release_tilt_about_nominal_pivot_deg'] = f4(REL_NOM)
k21['release_lift_at_bar_and_front_edge_nominal_mm'] = f4([33.0 * math.tan(math.radians(REL_NOM)), 47.0 * math.tan(math.radians(REL_NOM))])
k21['path_to_v18_tilt_max_overlap_mm3'] = round(max(ov(pose(float(t), 0.0, HP0, PN), sm) for t in np.linspace(0, 6.711, 15)), 6)
k21['overlap_at_v18_tilt_6p711_mm3'] = round(ov(pose(6.711, 0.0, HP0, PN), sm), 6)
say('  release tilt about the nominal pivot', f4(REL_NOM), 'lift at bar / front edge', k21['release_lift_at_bar_and_front_edge_nominal_mm'],
    'path overlap', k21['path_to_v18_tilt_max_overlap_mm3'])

PF = (LIP_FRONT, 12.0)                              # near the front end of the hook lips: the pivot when nose-up
def loaded(th):
    iv = z_interval(th, HP0, PF)
    if iv is None:
        return False, None
    z = iv[1] - 0.005
    return all(free(pose(th, z, HP0 + float(d), PF), sm) for d in np.linspace(0, 5.0, 26)), z

a, b = 0.0, 8.0
assert loaded(b)[0] and not loaded(a)[0]
for _ in range(11):
    mid = (a + b) / 2
    if loaded(mid)[0]:
        b = mid
    else:
        a = mid
REL_LOADED = b
zrel = loaded(b)[1]
bar0 = (-7.0, k21['finger_face_mid_z'])
k21['release_tilt_lifted_against_lips_deg'] = f4(REL_LOADED)
k21['release_lifted_dz_mm'] = f4(zrel)
k21['release_lift_at_bar_lifted_against_lips_mm'] = f4(pt(REL_LOADED, zrel, 0.0, bar0, PF)[1] - bar0[1])
k21['release_lift_at_front_edge_lifted_against_lips_mm'] = f4(pt(REL_LOADED, zrel, 0.0, (7.0, 11.2), PF)[1] - 11.2)
say('  release tilt when lifted against the lips', f4(REL_LOADED), 'dz', f4(zrel), 'lift at bar', k21['release_lift_at_bar_lifted_against_lips_mm'],
    'at front edge', k21['release_lift_at_front_edge_lifted_against_lips_mm'])

# ---- what a lifted grip meets as it slides outward (sled centred)
def seated_free(hp, other=None):
    return free(glm.translate([0, hp, 0]), sm if other is None else other)

wins = []
hps = np.round(np.arange(50.0, 106.0001, 0.01), 2)
state = [seated_free(float(h)) for h in hps]
start = None
for h, s in zip(hps, state):
    if s and start is None:
        start = float(h)
    if not s and start is not None:
        wins.append([start, prev])
        start = None
    prev = float(h)
if start is not None:
    wins.append([start, prev])
k21['hold_positions_where_the_grip_can_sit_fully_down'] = wins
say('  positions where a grip can drop fully (theta 0, dz 0), 0.01 mm scan from 50 to 106:', wins)

def theta_rest(hp):
    if seated_free(hp):
        return 0.0
    if not free(pose(8.0, 0.0, hp, PN), sm):
        return None
    a_, b_ = 0.0, 8.0
    for _ in range(12):
        mid_ = (a_ + b_) / 2
        if free(pose(mid_, 0.0, hp, PN), sm):
            b_ = mid_
        else:
            a_ = mid_
    return b_

prof = {}
for h in np.round(np.arange(50.0, 104.01, 0.25), 2):
    t = theta_rest(float(h))
    prof[str(float(h))] = None if t is None else round(t, 3)
k21['least_tilt_about_nominal_pivot_by_hold_position'] = prof
say('  least tilt about the nominal pivot that clears the sled, by hold position (0.25 mm steps):')
keys = list(prof.keys())
for i in range(0, len(keys), 12):
    say('   ', '  '.join(f'{k}:{prof[k]}' for k in keys[i:i + 12]))

# first contact with the palm wall (sled centred): seated pose and tilted pose
def wall_free(hp, th):
    return free(pose(th, 0.0, hp, PN), bm)

for th in (0.0, REL_NOM):
    a, b = 100.0, 106.0
    assert wall_free(a, th) and not wall_free(b, th)
    for _ in range(16):
        mid = (a + b) / 2
        if wall_free(mid, th):
            a = mid
        else:
            b = mid
    k21['hold_position_at_palm_wall_tilt_%.2f' % th] = f4(a)
    say('  grip meets frame B (sled centred) at hold position', f4(a), 'tilt', f4(th))
k21['slide_to_palm_wall_by_setting_mm'] = {str(hp): f4(k21['hold_position_at_palm_wall_tilt_0.00'] - hp) for hp in (50, 55, 60, 65)}

# hook lips against the rail ends
def lips_catch(hp):
    return not free(glm.translate([0, hp, PLAY + 0.2]), sm)

a, b = 80.0, 104.0
assert lips_catch(a) and not lips_catch(b)
for _ in range(16):
    mid = (a + b) / 2
    if lips_catch(mid):
        a = mid
    else:
        b = mid
HOOK_OFF = b
k21['hold_position_where_lips_leave_rail_ends'] = f4(HOOK_OFF)
k21['hold_position_where_lips_start_to_overhang'] = f4(RAIL_END - LIP_FRONT)
k21['hook_off_after_slide_by_setting_mm'] = {str(hp): f4(HOOK_OFF - hp) for hp in (50, 55, 60, 65)}
k21['hook_off_before_wall_mm'] = f4(k21['hold_position_at_palm_wall_tilt_0.00'] - HOOK_OFF)
say('  lips fully on the rails up to hold position', f4(RAIL_END - LIP_FRONT), '; off at', f4(HOOK_OFF),
    '; slide to wall', k21['slide_to_palm_wall_by_setting_mm'], '; hook off after', k21['hook_off_after_slide_by_setting_mm'])
say('  [kinematics done at %.1f s, %d booleans]' % (time.time() - T0, NBOOL[0]))

# ---- force balance (formulas in verify_M4.md)
YF = -7.0
zfs = [k21['finger_face_mid_z'], 24.8, k21['finger_face_planar_bounds_xz'][3], k21['grip_bounds_local'][5]]
claimed0 = [0.265, 0.322, 0.383, 0.443]
claimed25 = [0.391, 0.448, 0.509, 0.570]

def thr(zf, yh, zt, yt, mu, alpha_deg=0.0):
    """up/pull at which the front leaves its support, pivot at local y = yh.
    alpha > 0: loaded tooth faces raked so the pull drives the teeth down; alpha < 0: tapered teeth."""
    return ((zf - zt) + math.tan(math.atan(mu) + math.radians(alpha_deg)) * (yt - yh)) / (YF - yh)

wz = np.mean([w['tooth_reaction_z'] for w in wedge.values()])
wd1 = np.mean([w['tooth1_bearing_depth_mm'] for w in wedge.values()])
wd2 = np.mean([w['tooth2_bearing_depth_mm'] for w in wedge.values()])
wy = (wd1 * (-19.0) + wd2 * (-29.0)) / (wd1 + wd2)
e1_lift = max(0.0, e1 - PLAY)                      # tooth 1 depth left once the grip is level and up against the lips
e2_lift = max(0.0, e2 - PLAY)
zt_lift = RIB_TOP - e1_lift / 2
k21['tooth_depth_left_when_lifted_level_against_lips_mm'] = f4([e1_lift, e2_lift])
table = []
for i, zf in enumerate(zfs):
    row = dict(force_height_z=f4(zf), claimed_no_friction=claimed0[i], claimed_friction_0p25=claimed25[i])
    for mu in (0.0, 0.25, 0.6):
        row[f'reviewer_formula_pivot_-40_mu_{mu}'] = f4(thr(zf, -40.0, zt_nominal, yt_nominal - 1.0, mu))
        row[f'start_of_lift_pivot_lip_rear_mu_{mu}'] = f4(thr(zf, LIP_REAR, wz, wy, mu))
        row[f'release_pivot_lip_front_mu_{mu}'] = f4(thr(zf, LIP_FRONT, zt_lift, -19.0, mu))
    table.append(row)
    say('  threshold up/pull', row)
k21['threshold_up_over_pull'] = table
k21['threshold_deg'] = [{k: (f4(math.degrees(math.atan(v))) if k != 'force_height_z' else v) for k, v in row.items()} for row in table]
for row in k21['threshold_deg']:
    say('  threshold degrees', row)
k21['levers_mm'] = dict(finger_face_to_lip_rear=f4(YF - LIP_REAR), finger_face_to_hook_centre_claimed=33.0,
                        finger_face_to_lip_front=f4(YF - LIP_FRONT), finger_face_to_lip_middle=f4(YF - (LIP_REAR + LIP_FRONT) / 2))
say('  levers', k21['levers_mm'], 'level-pull tooth reaction z', f4(wz), 'local y', f4(wy), 'lifted', f4(zt_lift))
# rake and taper (E-03 fix 2 and S-01 path A), at the 24.8 pad height
rk = {}
for label, al in (('as_is', 0.0), ('rake_20deg', 20.0), ('taper_14deg', -14.0)):
    rk[label] = {f'mu_{mu}': dict(reviewer_formula=f4(math.degrees(math.atan(thr(24.8, -40.0, zt_nominal, yt_nominal - 1.0, mu, al)))),
                                  release_pivot_lip_front=f4(math.degrees(math.atan(thr(24.8, LIP_FRONT, zt_lift, -19.0, mu, al)))))
                 for mu in (0.0, 0.25, 0.6)}
    say('  threshold deg at pad height 24.8,', label, rk[label])
k21['rake_and_taper_threshold_deg_at_z24p8'] = rk

# stay-up condition once the teeth are out: the pull is resisted by the grip's own inertia at its centre of mass
k21['stay_up_threshold_up_over_pull'] = {str(f4(zf)): f4((zf - cm[2]) / (YF - LIP_FRONT)) for zf in zfs}
say('  stay-up threshold after release (pivot lip front)', k21['stay_up_threshold_up_over_pull'])

# line of action of a hand that squeezes with no help from the arm: fingertip pad to palm contact
dirs = {}
palm_pts = {'crest': (float(np.mean(crest_y)), crest_z), 'ramp upper end': (ramp_y[0], ramp_z[0]), 'ramp middle': ramp_mid}
for name, (yp, zp) in palm_pts.items():
    d = {}
    for hp in (50, 65):
        d[f'start, setting {hp}'] = f4(math.degrees(math.atan2(zp - 24.8, yp - (hp - 7.0))))
    d['at the win stop'] = f4(math.degrees(math.atan2(zp - 24.8, yp - (wall_y - 14.0))))
    dirs[name] = d
    say('  two-force line above level, palm at', name, d)
k21['two_force_line_deg_above_level_pad_z24p8'] = dirs

# can a moving grip drop into the next notch? nose-down drop available while the tooth is over the opening
Ixx = float(gl.moment_inertia[0][0])               # about the centre of mass, density 1 -> mm5
zh = float(np.mean(piv_probe['nose-up 1 deg']['lip_contact_z']))
kP2 = Ixx / gl.volume + (cm[1] - LIP_FRONT) ** 2 + (cm[2] - zh) ** 2
drop = {}
for zf in (zfs[0], 24.8):
    c_ = zf - cm[2]
    drop[str(f4(zf))] = dict(
        tooth1_leading_corner_window_4p75_to_5p25=f4(c_ * (-19.0 - LIP_FRONT) * (math.sqrt(5.25) - math.sqrt(4.75)) ** 2 / kP2),
        tooth1_leading_corner_whole_opening_2p75_to_5p25=f4(c_ * (-19.0 - LIP_FRONT) * (math.sqrt(5.25) - math.sqrt(2.75)) ** 2 / kP2))
k21['radius_of_gyration_sq_about_lip_front_mm2'] = f4(kP2)
k21['nose_down_drop_while_crossing_next_notch_mm'] = drop
k21['leading_corner_height_above_rear_corner_at_release_tilt_mm'] = f4(2.0 * math.sin(math.radians(REL_LOADED)))
say('  k^2 about the lip front', f4(kP2), 'drop while crossing the next notch', drop,
    'needed more than', k21['leading_corner_height_above_rear_corner_at_release_tilt_mm'])
R['K-21'] = k21

(OUT / 'measurements.json').write_text(json.dumps(R, indent=1, default=float), encoding='utf-8')
say('done in %.1f s, %d booleans; wrote %s' % (time.time() - T0, NBOOL[0], OUT / 'measurements.json'))
