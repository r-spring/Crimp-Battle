"""Clearances and free play measured on the exported assembly STLs, not on parameters.

Usage:  python assembly_clearances.py OUT.json REVISION_FOLDER

build.py only asks "is the overlap volume zero?". Two faces that touch exactly have zero overlap, so that
question cannot tell 0.000 mm from 0.5 mm. This script measures the distance instead:
  gap(a, b)        smallest distance between two solids (manifold3d min_gap)
  play(a, b, dir)  how far a can move along dir before it starts to overlap b (bisection, 1e-4 mm3)
Nothing here imports the CAD builder. model.json is read for the part list, the four hold positions, the
deck height used as a pivot and the release pivot that build.py assumes.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np
from manifold3d import Manifold, Mesh
from shapely.geometry import GeometryCollection, LineString, Polygon
from shapely.ops import unary_union

SEARCH = 5.0


def load(path):
    raw = Path(path).read_bytes()
    n = struct.unpack('<I', raw[80:84])[0]
    rec = np.frombuffer(raw, dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), count=n, offset=84)
    flat = np.ascontiguousarray(rec['v'].reshape(-1, 3))
    key = flat.view(np.dtype((np.void, 12))).ravel()
    _, first, inv = np.unique(key, return_index=True, return_inverse=True)
    m = Manifold(Mesh(flat[first].astype(np.float32), inv.reshape(-1, 3).astype(np.uint32)))
    assert str(m.status()) == 'Error.NoError', (path, m.status())
    return m, rec['v'].astype(np.float64)


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def gap(a, b):
    return float(a.min_gap(b, SEARCH))


def overlap(a, b):
    return max(0.0, float((a ^ b).volume()))


def play(a, b, direction, limit=3.0, tol=1e-4):
    """Distance a can travel along direction before it overlaps b. None if it never does within limit."""
    d = np.asarray(direction, dtype=float)
    touching = lambda s: overlap(a.translate((d * s).tolist()), b) > 1e-4
    if touching(0.0):
        return 0.0
    if not touching(limit):
        return None
    lo, hi = 0.0, limit
    while hi - lo > tol:
        mid = (lo + hi) / 2
        if touching(mid):
            hi = mid
        else:
            lo = mid
    return round((lo + hi) / 2, 4)


def rot_x(m, deg, y, z):
    return m.translate([0.0, -y, -z]).rotate([deg, 0.0, 0.0]).translate([0.0, y, z])


def bounds(m):
    return np.asarray(m.bounding_box()).reshape(2, 3)


def z_section(m, z):
    region = GeometryCollection()
    for ring in m.slice(float(z)).to_polygons():
        region = region.symmetric_difference(Polygon(ring))
    return region


def spans(region, p0, p1):
    hit = region.intersection(LineString([p0, p1]))
    if hit.is_empty:
        return []
    parts = getattr(hit, 'geoms', [hit])
    axis = 0 if abs(p1[0] - p0[0]) > abs(p1[1] - p0[1]) else 1
    return sorted([[round(g.bounds[axis], 4), round(g.bounds[axis + 2], 4)] for g in parts if g.length > 0])


def normals(tris):
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    return n / np.linalg.norm(n, axis=1)[:, None]


def level_areas(tris, mask):
    out = {}
    for t in tris[mask]:
        key = round(float(t[:, 2].mean()), 3)
        out[key] = out.get(key, 0.0) + float(0.5 * np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])))
    return {str(k): round(a, 2) for k, a in sorted(out.items()) if a > 0.5}


def main():
    out = Path(sys.argv[1]); root = Path(sys.argv[2])
    model = json.loads((root / 'model.json').read_text(encoding='utf-8'))
    P = model['parameters']
    A, At = load(root / 'assembly/compact_frame_a.stl')
    B, Bt = load(root / 'assembly/compact_frame_b.stl')
    S, St = load(root / 'assembly/low_captured_sled.stl')
    CB, CBt = load(root / 'assembly/adjustable_crimp_b.stl')
    frame = A + B
    R = {}

    # ---------------------------------------------------------------- seam between the two halves
    seam = {}
    seam['gap_A_to_B_seated_mm'] = gap(A, B)

    def plane_faces(tris, sign):
        mask = (np.abs(tris[:, :, 1]).max(axis=1) < 1e-4) & (sign * normals(tris)[:, 1] > 0.999)
        return unary_union([Polygon(t[:, [0, 2]]) for t in tris[mask]])
    fa, fb = plane_faces(At, +1), plane_faces(Bt, -1)
    seam['butt_face_area_A_mm2'] = round(fa.area, 2); seam['butt_face_area_B_mm2'] = round(fb.area, 2)
    seam['butt_faces_in_contact_at_zero_clearance_mm2'] = round(fa.intersection(fb).area, 2)
    # tooth and socket, clipped away from the butt faces so the flank gap is what gets measured
    zone = lambda y0: box(40, 75, y0, 8, -1, 25) + box(-75, -40, y0, 8, -1, 25)
    tooth = A ^ zone(0.3); socket = B ^ zone(0.6)
    seam['tooth_to_socket_min_gap_mm'] = round(gap(tooth, socket), 5)
    seam['tooth_to_socket_gap_while_A_is_pulled_back'] = [
        dict(pull_mm=d, gap_mm=round(gap(tooth.translate([0, -d, 0]), socket), 5)) for d in (0.0, 0.05, 0.10, 0.15, 0.20)]
    ra, rb = z_section(A, 10.0), z_section(B, 10.0)
    rows = []
    for y in (0.01, 1.0, 2.0, 3.0, 4.0, 5.0, 5.99):
        ta = spans(ra, (45.0, y), (72.0, y)); tb = spans(rb, (45.0, y), (72.0, y))
        row = dict(y_mm=y, tooth_x=ta, frame_b_material_x=tb)
        if len(ta) == 1 and len(tb) == 2:
            row.update(tooth_width_mm=round(ta[0][1] - ta[0][0], 4), socket_width_mm=round(tb[1][0] - tb[0][1], 4),
                       x_gap_inner_flank_mm=round(ta[0][0] - tb[0][1], 4), x_gap_outer_flank_mm=round(tb[1][0] - ta[0][1], 4),
                       socket_inner_wall_mm=round(tb[0][1] - tb[0][0], 4), socket_outer_wall_mm=round(tb[1][1] - tb[1][0], 4))
        rows.append(row)
    seam['tooth_and_socket_at_z10_plus_x_side'] = rows
    ty = spans(ra, (58.0, -1.0), (58.0, 12.0)); sy = spans(rb, (58.0, 0.0), (58.0, 12.0))
    seam['tooth_tip_y_mm'] = ty[-1][1] if ty else None
    seam['socket_end_y_mm'] = sy[0][0] if sy else None
    seam['tooth_end_gap_mm'] = round(sy[0][0] - ty[-1][1], 4) if ty and sy else None
    seam['pull_apart_slack_before_teeth_touch_mm'] = play(tooth, socket, [0, -1, 0])
    seam['shear_play_plus_x_mm'] = play(tooth, socket, [1, 0, 0])
    seam['shear_play_minus_x_mm'] = play(tooth, socket, [-1, 0, 0])
    v1, v2 = overlap(A.translate([0, -1.0, 0]), B), overlap(A.translate([0, -2.0, 0]), B)
    slack = seam['pull_apart_slack_before_teeth_touch_mm']
    seam['overlap_volume_pulled_1mm_mm3'] = round(v1, 3); seam['overlap_volume_pulled_2mm_mm3'] = round(v2, 3)
    seam['build_py_interlock_formula_with_its_own_0.3_bite_mm2'] = round(v2 / (2.0 - 0.3), 1)
    seam['same_formula_with_measured_slack_mm2'] = round(v2 / (2.0 - slack), 1)
    seam['boss_top_z_mm'] = float(bounds(tooth)[1, 2]); seam['tooth_bottom_z_mm'] = float(bounds(tooth)[0, 2])
    R['seam'] = seam

    # ---------------------------------------------------------------- sled in the channel
    sl = {}
    sl['gap_sled_to_frame_centred_mm'] = round(gap(S, frame), 5)
    sl['play_down_mm'] = play(S, frame, [0, 0, -1]); sl['play_up_mm'] = play(S, frame, [0, 0, 1])
    sl['play_plus_x_mm'] = play(S, frame, [1, 0, 0]); sl['play_minus_x_mm'] = play(S, frame, [-1, 0, 0])
    travel = play(S, frame, [0, 1, 0], limit=80.0)
    sl['bare_sled_travel_to_backup_stop_mm'] = travel
    parked = S.translate([0, travel, 0])
    sl['parked_sled_near_end_y_mm'] = round(float(bounds(parked)[0, 1]), 4)
    sl['parked_sled_margin_to_seam_plane_mm'] = round(float(bounds(parked)[0, 1]), 4)
    sl['gap_parked_sled_to_half_A_seated_mm'] = round(gap(parked, A), 5)
    sl['seam_vertical_shear_play_mm'] = round(sl['play_down_mm'] + sl['play_up_mm'], 4)
    R['sled'] = sl

    # ---------------------------------------------------------------- grip on the sled, every setting
    default = model['hold_defaults']['b']
    zb = bounds(CB)
    sled_end = float(bounds(S)[1, 1]); deck_top = P['sled_deck_top_z_mm']
    base_gap = float(zb[0, 2]) - deck_top
    grips = []
    for hp in model['hold_positions_mm']:
        c = CB.translate([0, hp - default, 0])
        g = dict(setting_mm=hp, gap_grip_to_sled_seated_mm=round(gap(c, S), 5), gap_grip_to_frame_mm=round(gap(c, frame), 5))
        g['grip_front_overhang_past_sled_end_mm'] = round(float(bounds(c)[1, 1]) - sled_end, 4)
        g['overlap_if_lowered_0.05mm_mm3'] = round(overlap(c.translate([0, 0, -0.05]), S), 3)
        g['lift_before_hook_catches_mm'] = play(c, S, [0, 0, 1])
        g['play_plus_y_mm'] = play(c, S, [0, 1, 0]); g['play_minus_y_mm'] = play(c, S, [0, -1, 0])
        g['play_plus_x_mm'] = play(c, S, [1, 0, 0])
        dy = g['play_plus_y_mm']
        # bearing area for a +Y pull: overlap volume per mm of travel past first contact
        g['seated_tooth_bearing_area_mm2'] = round(overlap(c.translate([0, dy + 0.1, 0]), S) / 0.1, 1)
        # loaded pose: the pull couple presses the front down and lifts the tail until the hook lips catch.
        # The grip is let down onto the deck (base-to-deck gap) and turned about the sled's top edge at its end.
        pose = lambda deg: rot_x(c.translate([0, 0, -base_gap]), -deg, sled_end, deck_top)
        free = [round(float(a), 3) for a in np.arange(0.0, 4.001, 0.02) if overlap(pose(float(a)), S) < 1e-3]
        if free:
            top = round(max(free) - 0.02, 3)
            posed = pose(top)
            dyp = play(posed, S, [0, 1, 0])
            g['loaded_pose'] = dict(pivot_y_mm=sled_end, pivot_z_mm=deck_top, drop_mm=round(base_gap, 4),
                                    collision_free_tilt_deg=[min(free), max(free)], free_samples=len(free),
                                    measured_at_deg=top, gap_to_sled_mm=round(gap(posed, S), 4), play_plus_y_mm=dyp,
                                    tooth_bearing_area_mm2=None if dyp is None else round(overlap(posed.translate([0, dyp + 0.1, 0]), S) / 0.1, 1))
        # release pose used by build.py: front tilted up about the hook, pivot at local y = -40, z = rail top
        py, pz = hp + (P['hook_local_y0_mm'] + P['hook_local_y1_mm']) / 2, P['dovetail_top_z_mm']
        g['release_tilt_path_overlap_mm3'] = {str(a): round(overlap(rot_x(c, a, py, pz), S), 4) for a in (1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 6.711)}
        released = rot_x(c, 6.711, py, pz)
        g['release_pose_gap_to_sled_mm'] = round(gap(released, S), 4)
        g['release_pose_gap_to_frame_mm'] = round(gap(released, frame), 4)
        grips.append(g)
    R['grip_b_on_sled'] = grips

    # ---------------------------------------------------------------- features read off the meshes
    feat = {}
    n = normals(CBt); cz = CBt[:, :, 2].mean(axis=1)
    lip = (np.abs(n[:, 0]) > 0.3) & (np.abs(n[:, 2]) > 0.3) & (np.abs(n[:, 1]) < 1e-6) & (cz < 12.2)
    lv = CBt[lip].reshape(-1, 3)
    feat['hook_lip_faces'] = int(lip.sum())
    feat['hook_lip_y_range_mm'] = [round(float(lv[:, 1].min()), 4), round(float(lv[:, 1].max()), 4)]
    feat['hook_lip_length_mm'] = round(float(lv[:, 1].max() - lv[:, 1].min()), 4)
    feat['hook_lip_z_range_mm'] = [round(float(lv[:, 2].min()), 4), round(float(lv[:, 2].max()), 4)]
    feat['hook_lip_abs_offset_from_rail_centre_mm'] = sorted({round(float(abs(abs(x) - 29.0)), 4) for x in lv[:, 0]})
    feat['grip_bounds_mm'] = zb.round(4).tolist()
    feat['grip_downward_faces_area_by_z_mm2'] = level_areas(CBt, n[:, 2] < -0.999)
    feat['grip_upward_faces_area_by_z_mm2'] = level_areas(CBt, n[:, 2] > 0.999)
    sn = normals(St)
    feat['sled_upward_faces_area_by_z_mm2'] = level_areas(St, sn[:, 2] > 0.999)
    feat['sled_downward_faces_area_by_z_mm2'] = level_areas(St, sn[:, 2] < -0.999)
    fn = normals(Bt)
    feat['frame_b_upward_faces_area_by_z_mm2'] = level_areas(Bt, fn[:, 2] > 0.999)
    feat['frame_b_downward_faces_area_by_z_mm2'] = level_areas(Bt, fn[:, 2] < -0.999)
    R['features'] = feat

    out.write_text(json.dumps(R, indent=1), encoding='utf-8')
    print(json.dumps(R, indent=1))


if __name__ == '__main__':
    main()
