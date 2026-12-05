"""Section properties and contact areas behind the seam stress table, measured once on the judge's build copy
(cad/build.py beside this file; main() does not run). Writes sections.json.

Rotations used for plane sections: [90,0,0] maps (x, y, z) to (x, -z, y), so slicing at level L cuts old Y = L with
slice coordinates (x, -z); [0,-90,0] maps (x, y, z) to (-z, y, x), so slicing at L cuts old X = L with slice
coordinates (-z, y). Sections are turned back to (x, z) or (y, z) before use.
"""
import sys, json
from functools import reduce
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon, box as sbox
from shapely.geometry.polygon import orient

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'cad'))
import build as B
from manifold3d import Manifold

P = B.P


def solid(m):
    return Manifold(m.to_mesh())


def even_odd(rings):
    polys = [Polygon(r).buffer(0) for r in rings if len(r) >= 3]
    return reduce(lambda g, p: g.symmetric_difference(p), polys)


def section_y(m, y):
    """Section at Y = y in (x, z)."""
    rings = [np.column_stack((np.asarray(r)[:, 0], -np.asarray(r)[:, 1])) for r in m.rotate([90, 0, 0]).slice(float(y)).to_polygons()]
    return even_odd(rings)


def section_x(m, x):
    """Section at X = x in (y, z)."""
    rings = [np.column_stack((np.asarray(r)[:, 1], -np.asarray(r)[:, 0])) for r in m.rotate([0, -90, 0]).slice(float(x)).to_polygons()]
    return even_odd(rings)


def props(g, window=None):
    """Area, centroid (first coordinate), second moment about the centroidal axis parallel to Z (bending in plan,
    stress varying along the first coordinate), and the extent along that coordinate."""
    if window is not None:
        g = g.intersection(window)
    polys = [p for p in (list(g.geoms) if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and p.area > 1e-9]
    A = sum(p.area for p in polys)
    c = sum(p.centroid.x * p.area for p in polys) / A
    I = 0.0
    for p in polys:
        p = orient(p, 1.0)
        for ring in [p.exterior] + list(p.interiors):
            r = np.asarray(ring.coords, dtype=float)
            x, z, x2, z2 = r[:-1, 0] - c, r[:-1, 1], r[1:, 0] - c, r[1:, 1]
            I += float(np.sum((x * z2 - x2 * z) * (x * x + x * x2 + x2 * x2))) / 12.0
    lo = min(p.bounds[0] for p in polys)
    hi = max(p.bounds[2] for p in polys)
    zlo = min(p.bounds[1] for p in polys)
    zhi = max(p.bounds[3] for p in polys)
    return dict(area_mm2=round(A, 2), centroid=round(c, 3), I_mm4=round(I, 1), lo=round(lo, 3), hi=round(hi, 3),
                z_lo=round(zlo, 3), z_hi=round(zhi, 3), S_lo_mm3=round(I / (c - lo), 1), S_hi_mm3=round(I / (hi - c), 1))


def vol(a, b):
    return max(0.0, float((a ^ b).volume()))


a, b_plain, b = [solid(m) for m in B.frame_halves()]
out = {}
eps = 0.02
shoulder = P['seam_fit_shoulder_mm']

# Contact areas (projected on a plane across Y) = overlap volume / push, and where the shoulder contact sits in X.
pads = a.translate([0, eps, 0]) ^ b
out['pads_contact_mm2_pair'] = round(float(pads.volume()) / eps, 1)
bb = np.asarray(pads.bounding_box()).reshape(2, 3)
out['pads_bbox_absx_z'] = [round(float(v), 3) for v in (min(abs(bb[0, 0]), abs(bb[1, 0])), max(abs(bb[0, 0]), abs(bb[1, 0])), bb[0, 2], bb[1, 2])]
sh = a.translate([0, -(shoulder + eps), 0]) ^ b
out['shoulder_contact_mm2_pair'] = round(float(sh.volume()) / eps, 1)
sh_plus = sh ^ B.box(0, 200, -50, 50, -5, 40)
bb = np.asarray(sh_plus.bounding_box()).reshape(2, 3)
out['shoulder_contact_plusx_bbox_x'] = [round(float(bb[0, 0]), 3), round(float(bb[1, 0]), 3)]
out['shoulder_contact_plusx_bbox_z'] = [round(float(bb[0, 2]), 3), round(float(bb[1, 2]), 3)]
x_load = (bb[0, 0] + bb[1, 0]) / 2
out['shoulder_load_line_x'] = round(float(x_load), 3)

xo = P['seam_key_out_x_mm']; nw = P['seam_key_neck_w_mm']; ov = P['seam_key_head_over_mm']
ln = P['seam_key_neck_len_mm']; lh = P['seam_key_head_len_mm']; cx = P['seam_fit_x_mm']; ct = P['seam_fit_tip_mm']
lower = P['channel_lower_width_mm'] / 2; upper = P['channel_upper_width_mm'] / 2

# 1 Hook neck, half A, plane Y = 3.5 (cams and groove present): X window just the neck.
neck = props(section_y(a, 3.5), sbox(xo - nw - 0.2, -1, xo + 0.2, 25))
out['neck_plane_y3p5'] = neck
# 2 Hook head ear root, half A, plane X = neck inboard face (xo - nw), Y from ln to ln + lh.
ear = props(section_x(a, xo - nw + 0.001), sbox(ln - 0.001, -1, ln + lh + 0.001, 25))
out['head_ear_root_plane_x'] = ear
# 3 Jaw root, half B, plane X = socket inboard wall (xo - nw - ov - cx), Y 0 to ln - shoulder.
jaw = props(section_x(b, xo - nw - ov - cx - 0.001), sbox(-0.001, -1, ln - shoulder + 0.001, 25))
out['jaw_root_plane_x'] = jaw
# 4 What is left of half B beside the pocket, plane Y = middle of the pocket.
ymid = (ln - shoulder + ln + lh + ct) / 2
sec = section_y(b, ymid)
x_in = xo - nw - ov - cx
win_wall = sbox(lower - 1e-6, -1, x_in + 1e-6, 25).union(sbox(upper - 1e-6, P['guide_lip_bottom_z_mm'] - 1e-6, lower, P['guide_top_z_mm'] + 1e-6))
out['wall_beside_pocket_plane_y'] = dict(y=round(ymid, 3), **props(sec, win_wall))
out['wall_beside_pocket_with_15mm_floor'] = dict(y=round(ymid, 3), **props(sec, win_wall.union(sbox(lower - 15.0, -1, lower, P['floor_thickness_mm'] + 1e-6))))
out['wall_beside_pocket_wall_only'] = dict(y=round(ymid, 3), **props(sec, sbox(lower - 1e-6, -1, x_in + 1e-6, 25)))
# 5 Snap arm, half B, plane Y = 20 (clear of the slot's round end and of the ridge).
arm = props(section_y(b, 20.0), sbox(xo + cx - 0.2, -1, P['seam_boss_x_mm'][1] + 0.2, 25))
out['snap_arm_plane_y20'] = arm
# 6 Ridge base on the arm: length along Y and height on the arm face.
out['ridge_base_mm'] = dict(length_y=P['seam_ridge_y_mm'][1] - P['seam_ridge_y_mm'][0],
                            height_z=2 * (P['seam_ridge_height_mm'] + P['seam_ridge_tip_flat_mm'] / 2))

# Stresses (hand formulas on the measured sections). Load cases: T = 1000 N of seam tension, 500 N per hook;
# Tc = 1380 N (hand-held, palm on the crest, PF's bound for this geometry), 690 N per hook; C = 1000 N compression.
res = {}
for name, Pk in (('T_1000N', 500.0), ('Tc_1380N', 690.0)):
    e_neck = neck['centroid'] - x_load
    s_neck = Pk / neck['area_mm2'] + Pk * e_neck / neck['S_lo_mm3']
    m_ear = Pk * ((xo - nw) - x_load)
    # ear and jaw sections are in (y, z): bending varies along Y; S_lo is the Y-low face (shoulder side on the ear),
    # S_hi the Y-high face (bearing side on the jaw)
    s_ear = m_ear / ear['S_lo_mm3']
    m_jaw = Pk * (x_load - x_in)
    s_jaw = m_jaw / jaw['S_hi_mm3']
    w = out['wall_beside_pocket_plane_y']
    s_wall = Pk / w['area_mm2'] + Pk * (x_load - w['centroid']) * (w['hi'] - w['centroid']) / w['I_mm4']
    wf = out['wall_beside_pocket_with_15mm_floor']
    s_wall_floor = Pk / wf['area_mm2'] + Pk * (x_load - wf['centroid']) * (wf['hi'] - wf['centroid']) / wf['I_mm4']
    wo = out['wall_beside_pocket_wall_only']
    s_wall_only = Pk / wo['area_mm2'] + Pk * (x_load - wo['centroid']) * (wo['hi'] - wo['centroid']) / wo['I_mm4']
    res[name] = dict(neck_MPa=round(s_neck, 1), neck_direct=round(Pk / neck['area_mm2'], 1), neck_arm_mm=round(e_neck, 3),
                     head_ear_bending_MPa=round(s_ear, 1), head_ear_shear_MPa=round(Pk / ear['area_mm2'], 1),
                     jaw_bending_MPa=round(s_jaw, 1), jaw_shear_MPa=round(Pk / jaw['area_mm2'], 1),
                     wall_MPa=round(s_wall, 1), wall_with_floor_MPa=round(s_wall_floor, 1), wall_only_MPa=round(s_wall_only, 1),
                     shoulder_bearing_MPa=round(2 * Pk / out['shoulder_contact_mm2_pair'], 1))
res['C_1000N_pads_MPa'] = round(1000.0 / out['pads_contact_mm2_pair'], 2)
# Snap arm as a cantilever from the slot end to the ridge centre.
L = P['seam_arm_root_y_mm'] - sum(P['seam_ridge_y_mm']) / 2
E = 2000.0
k = 3 * E * arm['I_mm4'] / L ** 3
t = arm['hi'] - arm['lo']
res['snap_arm'] = dict(L_mm=round(L, 2), thickness_mm=round(t, 3), I_mm4=arm['I_mm4'], k_N_per_mm=round(k, 2),
                       root_stress_MPa={str(d): round(1.5 * t * d / L ** 2 * E, 1) for d in (0.75, 0.95, 1.05, 1.20)},
                       force_per_arm_N={str(d): round(k * d, 1) for d in (0.75, 0.95, 1.05, 1.20)},
                       pair_release_N_mu0p3={str(d): round(2 * k * d * 1.3 / 0.7, 1) for d in (0.75, 0.95, 1.05, 1.20)})
out['stresses'] = res
(HERE / 'sections.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
print(json.dumps(out, indent=1))
