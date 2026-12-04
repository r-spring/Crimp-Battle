"""Ergonomic and hand-safety measurements on the exported v18 meshes. Read only.

Reads  <v18>/assembly/*.stl and <v18>/checks.json. Writes geometry.json next to this file.
Nothing is written into v18.

Run:  python measure_geometry.py [--v18 "C:/.../Crimp Battle/v18"]

What it measures (all on the exported STLs, device frame: X across, Y pull, Z up, player B at +Y):
  parts            bounds, solid volume, solid PETG mass
  underside        what touches the table: flat area at Z=0, any recess for feet or pads
  palm_section     the palm block profile at X=0: wall, crest, slope, wrist edge, with fitted radii
  crimp_section    the crimp profile at X=0: flat finger face, crest radius, terminal face
  sharp_edges      convex edges with a dihedral over 30 degrees (no fillet), by hand-contact region
  closing_gap      the pocket between the crimp's terminal face and the palm wall, per reach setting
  side_slot        the running slot between the moving grip and the fixed guide lip
  seam_lock        how much sled is left in the loser's half when the winner reaches the stop
  start_mark       the sled centre mark against the seam it has to be lined up with
"""
import argparse
import json
import math
import os

import numpy as np
import trimesh
from manifold3d import Manifold, Mesh

V18_DEFAULT = r'C:\Users\rober\Documents\3D Designs\Crimp Battle\v18'
PETG_G_CM3 = 1.27
PARTS = ('compact_frame_a', 'compact_frame_b', 'low_captured_sled', 'adjustable_crimp_a', 'adjustable_crimp_b')
SHARP_DEG = 30.0      # fillets here are tessellated in steps of 11.25 degrees or less


def load(v18, name):
    return trimesh.load(os.path.join(v18, 'assembly', name + '.stl'), process=True)


def manifold(t):
    m = Manifold(Mesh(np.asarray(t.vertices, dtype=np.float32), np.asarray(t.faces, dtype=np.uint32)))
    assert not m.is_empty(), 'mesh did not import as a manifold'
    return m


def r3(v):
    return [round(float(x), 3) for x in v]


# ------------------------------------------------------------------ sections
def section_loops(t, origin, normal, keep):
    """Closed section loops as 2D arrays in the two kept axes."""
    s = t.section(plane_origin=origin, plane_normal=normal)
    assert s is not None, ('no section', origin, normal)
    return [np.asarray(loop)[:, keep] for loop in s.discrete]


def simplify(loop, tol_deg=0.05):
    """Drop collinear points so every remaining vertex is a real corner of the profile."""
    p = [tuple(q) for q in loop]
    if np.allclose(p[0], p[-1]):
        p = p[:-1]
    changed = True
    while changed and len(p) > 3:
        changed = False
        out = []
        n = len(p)
        for i in range(n):
            a = np.subtract(p[i], p[i - 1])
            b = np.subtract(p[(i + 1) % n], p[i])
            la, lb = np.linalg.norm(a), np.linalg.norm(b)
            if la < 1e-7:
                changed = True
                continue
            turn = math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1])) if lb > 1e-7 else 0.0
            if abs(turn) < tol_deg:
                changed = True
                continue
            out.append(p[i])
        p = out
    return np.asarray(p)


def turns(p):
    """Per vertex: turning angle in degrees and the two edge lengths."""
    n = len(p)
    rows = []
    for i in range(n):
        a = p[i] - p[i - 1]
        b = p[(i + 1) % n] - p[i]
        ang = math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1]))
        rows.append((float(p[i][0]), float(p[i][1]), ang, float(np.linalg.norm(a)), float(np.linalg.norm(b))))
    return rows


def fillet_runs(p, max_step_deg=SHARP_DEG, max_chord=1.5):
    """Runs of small turns joined by short chords are tessellated fillets. Radius from chord and step."""
    rows = turns(p)
    n = len(rows)
    start = next((i for i in range(n) if abs(rows[i][2]) >= max_step_deg), 0)     # a real corner, never inside a fillet
    runs, cur = [], []
    for k in range(1, n + 1):
        i = (start + k) % n
        ang, la = rows[i][2], rows[i][3]
        small = 0.5 < abs(ang) < max_step_deg
        if small and cur and la < max_chord:
            cur.append(i)
        else:
            if len(cur) >= 3:
                runs.append(cur)
            cur = [i] if small else []
    if len(cur) >= 3:
        runs.append(cur)
    out = []
    for run in runs:
        angs = [rows[i][2] for i in run]
        chords = [rows[i][4] for i in run[:-1]]
        step = float(np.mean(np.abs(angs[1:-1])))          # the first and last are half steps at the tangent points
        radius = float(np.mean(chords)) / (2 * math.sin(math.radians(step) / 2))
        a, b = rows[run[0]], rows[run[-1]]
        out.append(dict(from_yz=[round(a[0], 3), round(a[1], 3)], to_yz=[round(b[0], 3), round(b[1], 3)],
                        total_turn_deg=round(abs(float(np.sum(angs))), 2), steps=len(run),
                        fitted_radius_mm=round(radius, 3)))
    return out


def sharp_corners(p, min_deg=SHARP_DEG):
    return [dict(yz=[round(y, 3), round(z, 3)], turn_deg=round(a, 1)) for y, z, a, _, _ in turns(p) if abs(a) >= min_deg]


# ------------------------------------------------------------------ sharp edges
def sharp_convex_edges(t, min_deg=SHARP_DEG):
    ang = np.degrees(t.face_adjacency_angles)
    sel = (ang > min_deg) & t.face_adjacency_convex
    e = t.face_adjacency_edges[sel]
    p0, p1 = t.vertices[e[:, 0]], t.vertices[e[:, 1]]
    return p0, p1, ang[sel]


def edge_group(p0, p1, ang, mask, note):
    L = np.linalg.norm(p1 - p0, axis=1)
    if not mask.any():
        return dict(note=note, edges=0, total_length_mm=0.0)
    pts = np.vstack([p0[mask], p1[mask]])
    return dict(note=note, edges=int(mask.sum()), total_length_mm=round(float(L[mask].sum()), 2),
                dihedral_deg=[round(float(ang[mask].min()), 1), round(float(ang[mask].max()), 1)],
                longest_straight_mm=round(float(L[mask].max()), 2),
                bounds_min=r3(pts.min(axis=0)), bounds_max=r3(pts.max(axis=0)))


def both(p0, p1, f):
    return f(p0) & f(p1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--v18', default=V18_DEFAULT)
    ap.add_argument('--out', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'geometry.json'))
    a = ap.parse_args()
    checks = json.load(open(os.path.join(a.v18, 'checks.json'), encoding='utf-8'))
    reach = {int(r['hold_centre_mm']): r for r in checks['reach_checks']}
    T = {n: load(a.v18, n) for n in PARTS}
    M = {n: manifold(t) for n, t in T.items()}
    out = {}

    # ---------------------------------------------------------------- parts and mass
    out['parts'] = {n: dict(bounds_mm=np.round(t.bounds, 3).tolist(), volume_cm3=round(float(t.volume) / 1000, 2),
                            solid_petg_mass_g=round(float(t.volume) / 1000 * PETG_G_CM3, 1),
                            watertight=bool(t.is_watertight)) for n, t in T.items()}
    moving = sum(out['parts'][n]['solid_petg_mass_g'] for n in ('low_captured_sled', 'adjustable_crimp_a', 'adjustable_crimp_b'))
    frame = sum(out['parts'][n]['solid_petg_mass_g'] for n in ('compact_frame_a', 'compact_frame_b'))
    out['mass'] = dict(density_g_cm3=PETG_G_CM3, note='solid CAD volume, so an upper bound; a sliced part with infill is lighter',
                       moving_sled_and_two_grips_g=round(moving, 1), two_frame_halves_g=round(frame, 1),
                       whole_device_g=round(moving + frame, 1), whole_device_weight_N=round((moving + frame) * 9.81 / 1000, 2))

    # ---------------------------------------------------------------- what touches the table
    under = {}
    for n in ('compact_frame_a', 'compact_frame_b'):
        t = T[n]
        tri, nz = t.triangles, t.face_normals[:, 2]
        zc = tri[:, :, 2]
        flat0 = (np.abs(zc).max(axis=1) < 1e-4) & (nz < -0.999)
        # any downward flat face above the table would be a recess (a pocket for a foot or a pad)
        recess = (nz < -0.999) & (zc.min(axis=1) > 0.05) & (zc.max(axis=1) < 4.9)
        down_levels = {}
        for z, ar in zip(np.round(zc[nz < -0.999].mean(axis=1), 2), t.area_faces[nz < -0.999]):
            down_levels[float(z)] = down_levels.get(float(z), 0.0) + float(ar)
        v0 = tri[flat0].reshape(-1, 3)
        under[n] = dict(flat_contact_area_at_z0_mm2=round(float(t.area_faces[flat0].sum()), 1),
                        contact_bounds_xy_mm=[r3(v0.min(axis=0)[:2]), r3(v0.max(axis=0)[:2])],
                        downward_flat_faces_between_z0_05_and_z4_9=int(recess.sum()),
                        downward_flat_area_by_z_mm2={str(k): round(v, 1) for k, v in sorted(down_levels.items())})
    out['underside'] = under

    # ---------------------------------------------------------------- palm block profile at X = 0
    fb = T['compact_frame_b']
    loops = [simplify(l) for l in section_loops(fb, [0.0, 0, 0], [1, 0, 0], [1, 2])]
    palm = max(loops, key=lambda l: l[:, 1].max())            # the loop that reaches the crest
    rows = [r for r in turns(palm) if r[0] > 105.0]
    out['palm_section_x0'] = dict(
        profile_yz_turn=[[round(y, 3), round(z, 3), round(ang, 2)] for y, z, ang, _, _ in rows],
        fillets=[f for f in fillet_runs(palm) if f['from_yz'][0] > 105.0],
        sharp_corners=[c for c in sharp_corners(palm) if c['yz'][0] > 105.0],
        crest_top_z_mm=round(float(palm[:, 1].max()), 3),
        crest_top_y_mm=round(float(palm[np.argmax(palm[:, 1]), 0]), 3),
        rear_face_y_mm=round(float(palm[:, 0].max()), 3))
    pal = out['palm_section_x0']
    wall_y = min(y for y, z, _ in pal['profile_yz_turn'] if z > 25.0)
    wall_flat_top = max(z for y, z, _ in pal['profile_yz_turn'] if abs(y - wall_y) < 1e-3)
    wall_flat_bottom = min(z for y, z, _ in pal['profile_yz_turn'] if abs(y - wall_y) < 1e-3)
    rear_y = pal['rear_face_y_mm']
    rear_flat_top = max(z for y, z, _ in pal['profile_yz_turn'] if abs(y - rear_y) < 1e-3)
    pal.update(inner_wall_y_mm=round(wall_y, 3), inner_wall_flat_z_mm=[round(wall_flat_bottom, 3), round(wall_flat_top, 3)],
               rear_face_flat_top_z_mm=round(rear_flat_top, 3),
               block_depth_at_base_mm=round(rear_y - wall_y, 3))

    # ---------------------------------------------------------------- crimp profile at X = 0 (grip b at its exported setting)
    cb = T['adjustable_crimp_b']
    export_centre = float(checks['parts'][4]['bounds_mm'][1][1]) - 7.0      # terminal face is 7 past the centre
    cl = [simplify(l) for l in section_loops(cb, [0.0, 0, 0], [1, 0, 0], [1, 2])]
    crimp = max(cl, key=lambda l: l[:, 1].max())
    crows = turns(crimp)
    term_y = float(crimp[:, 0].max())
    far_y = min(y for y, z, _, _, _ in crows if z > 20.0)
    out['crimp_section_x0'] = dict(
        exported_hold_centre_mm=export_centre,
        profile_yz_turn=[[round(y, 3), round(z, 3), round(ang, 2)] for y, z, ang, _, _ in crows if z > 17.0],
        fillets=[f for f in fillet_runs(crimp) if f['from_yz'][1] > 17.0],
        sharp_corners=[c for c in sharp_corners(crimp) if c['yz'][1] > 17.0],
        top_z_mm=round(float(crimp[:, 1].max()), 3),
        far_finger_face_y_mm=round(far_y, 3), terminal_face_y_mm=round(term_y, 3),
        finger_face_flat_z_mm=[round(min(z for y, z, _, _, _ in crows if abs(y - far_y) < 1e-3 and z > 17), 3),
                               round(max(z for y, z, _, _, _ in crows if abs(y - far_y) < 1e-3), 3)],
        terminal_face_flat_z_mm=[round(min(z for y, z, _, _, _ in crows if abs(y - term_y) < 1e-3), 3),
                                 round(max(z for y, z, _, _, _ in crows if abs(y - term_y) < 1e-3), 3)],
        bar_depth_mm=round(term_y - far_y, 3), bar_x_extent_mm=r3([cb.vertices[cb.vertices[:, 2] > 19.5][:, 0].min(),
                                                                    cb.vertices[cb.vertices[:, 2] > 19.5][:, 0].max()]))

    # ---------------------------------------------------------------- sharp convex edges by hand-contact region
    sharp = {}
    p0, p1, ang = sharp_convex_edges(fb)
    ax = lambda p: np.abs(p[:, 0])
    g = {}
    g['palm ramp side edges, crest to wrist (|X| 50.9 to 57, Z over 14.2)'] = both(p0, p1, lambda p: (p[:, 1] > 111.9) & (p[:, 2] > 14.2) & (ax(p) > 50.9) & (ax(p) < 57.01))
    g['palm inner wall vertical corners (|X| = 57, Y = wall)'] = both(p0, p1, lambda p: (np.abs(p[:, 1] - wall_y) < 0.01) & (np.abs(ax(p) - 57) < 0.01) & (p[:, 2] > 15.9))
    corner = both(p0, p1, lambda p: (ax(p) > 105) & (p[:, 1] > 129))
    g['thumb wall outer rear corner: top edges (Z over 12)'] = corner & both(p0, p1, lambda p: p[:, 2] > 12.0)
    g['thumb wall outer rear corner: vertical edge at |X| = 117, Y = 133'] = corner & (np.abs(p0[:, 2] - p1[:, 2]) > 5.0)
    g['thumb wall outer rear corner: bottom edges on the table (Z under 2)'] = corner & both(p0, p1, lambda p: p[:, 2] < 2.0)
    g['guide wall top edges (Z = 16), inner and outer'] = both(p0, p1, lambda p: (np.abs(p[:, 2] - 16) < 0.01) & (p[:, 1] < wall_y + 0.01)) & (np.linalg.norm(p1 - p0, axis=1) > 20)
    g['seam boss top perimeter (Z = 19)'] = both(p0, p1, lambda p: np.abs(p[:, 2] - 19) < 0.01)
    g['seam, edges on the split face and socket walls (Y under 6.5, Z over 5.05)'] = both(p0, p1, lambda p: (p[:, 1] < 6.5) & (p[:, 2] > 5.05)) & ~g['seam boss top perimeter (Z = 19)']
    done = np.zeros(len(ang), dtype=bool)
    sharp['compact_frame_b'] = {}
    for k, mask in g.items():
        sharp['compact_frame_b'][k] = edge_group(p0, p1, ang, mask, '')
        done |= mask
    sharp['compact_frame_b']['all other sharp convex edges'] = edge_group(p0, p1, ang, ~done, 'floor perimeter, channel, stops, brace roots')
    c0, c1, cang = sharp_convex_edges(cb)
    cg = {}
    cg['crimp bar end faces (|X| = 39, Z over 18.9)'] = both(c0, c1, lambda p: (np.abs(np.abs(p[:, 0]) - 39) < 0.01) & (p[:, 2] > 18.9))
    cg['grip deck perimeter (Z = 18.8)'] = both(c0, c1, lambda p: np.abs(p[:, 2] - 18.8) < 0.01)
    cg['grip terminal face vertical corners and slot edges (Y = terminal face)'] = both(c0, c1, lambda p: np.abs(p[:, 1] - term_y) < 0.01) & ~cg['grip deck perimeter (Z = 18.8)'] & ~cg['crimp bar end faces (|X| = 39, Z over 18.9)']
    cdone = np.zeros(len(cang), dtype=bool)
    sharp['adjustable_crimp_b'] = {}
    for k, mask in cg.items():
        sharp['adjustable_crimp_b'][k] = edge_group(c0, c1, cang, mask, '')
        cdone |= mask
    sharp['adjustable_crimp_b']['all other sharp convex edges'] = edge_group(c0, c1, cang, ~cdone, 'underside, teeth, grooves')
    out['sharp_convex_edges_over_30deg'] = sharp

    # ---------------------------------------------------------------- the closing pocket
    # channel cross-section at Y = 60, clear of the seam boss and the palm block
    chan = np.vstack([simplify(l) for l in section_loops(fb, [0, 60.0, 0], [0, 1, 0], [0, 2])])
    lip_inner = float(np.abs(chan[np.abs(chan[:, 1] - 16.0) < 1e-3, 0]).min())
    lower_inner = float(np.abs(chan[(np.abs(chan[:, 1] - 5.0) < 1e-3) & (np.abs(chan[:, 0]) < 56.9), 0]).max())
    out['channel_section_y60'] = dict(profile_xz=[[round(float(x), 4), round(float(z), 4)] for x, z in chan if x > 0])
    floor_top = 5.0
    crimp_top = out['crimp_section_x0']['top_z_mm']
    term_flat_top = out['crimp_section_x0']['terminal_face_flat_z_mm'][1]
    settings = []
    for hc, r in sorted(reach.items()):
        start_gap = wall_y - (hc + 7.0)
        settings.append(dict(hold_centre_mm=hc, reach_mm=r['reach_mm'], gap_at_start_mm=round(start_gap, 3),
                             win_travel_mm=r['win_travel_mm'], gap_at_win_stop_mm=round(start_gap - r['win_travel_mm'], 4),
                             travel_spent_inside_the_25_to_0_mm_band_mm=round(min(25.0, start_gap), 3)))
    # the V notch left above the flat contact when the two faces meet
    notch = []
    for z in (term_flat_top, term_flat_top + 0.5, term_flat_top + 1.0, term_flat_top + 1.5, crimp_top):
        h = z - term_flat_top
        r_c = crimp_top - term_flat_top                      # the crimp crest radius
        notch.append(dict(z_mm=round(z, 3), gap_mm=round(r_c - math.sqrt(max(0.0, r_c * r_c - h * h)), 3)))
    out['closing_gap'] = dict(
        palm_inner_wall_y_mm=round(wall_y, 3), settings=settings,
        pocket_width_between_guide_lips_mm=round(2 * lip_inner, 3), pocket_width_below_lips_mm=round(2 * lower_inner, 3),
        pocket_depth_crimp_top_to_floor_mm=round(crimp_top - floor_top, 3),
        flat_on_flat_contact_z_mm=[out['crimp_section_x0']['terminal_face_flat_z_mm'][0], term_flat_top],
        contact_area_mm2=checks['exported_contact_measurements'][1]['total_planar_contact_area_mm2'],
        notch_above_the_contact_at_the_stop=notch,
        step_crimp_top_to_wall_flat_top_mm=round(wall_flat_top - crimp_top, 3),
        step_crimp_top_to_palm_crest_mm=round(pal['crest_top_z_mm'] - crimp_top, 3),
        en349=dict(finger_min_gap_mm=25.0, cannot_enter_mm=4.0))

    # ---------------------------------------------------------------- running slot beside the grip
    grip_half = float(np.abs(cb.vertices[:, 0]).max())
    grip_side_z = [float(cb.vertices[np.abs(np.abs(cb.vertices[:, 0]) - grip_half) < 1e-3][:, 2].min()),
                   float(cb.vertices[np.abs(np.abs(cb.vertices[:, 0]) - grip_half) < 1e-3][:, 2].max())]
    out['side_slot'] = dict(grip_half_width_mm=round(grip_half, 3), guide_lip_inner_x_mm=round(lip_inner, 4),
                            slot_width_each_side_mm=round(lip_inner - grip_half, 4),
                            guide_lip_top_z_mm=16.0, grip_side_face_z_mm=r3(grip_side_z),
                            slot_depth_mm=round(16.0 - grip_side_z[0], 3),
                            bar_end_x_mm=out['crimp_section_x0']['bar_x_extent_mm'][1],
                            ledge_beside_bar_end_mm=round(lip_inner - out['crimp_section_x0']['bar_x_extent_mm'][1], 3))

    # ---------------------------------------------------------------- seam lock at the win stop
    A, B, S = M['compact_frame_a'], M['compact_frame_b'], M['low_captured_sled']
    sled_len = float(T['low_captured_sled'].bounds[1][1] - T['low_captured_sled'].bounds[0][1])
    lock = []
    for label, travel in [('centred start', 0.0)] + [(f"B wins at reach {r['reach_mm']:g}", r['win_travel_mm']) for _, r in sorted(reach.items())] + \
                         [('sled at the backup stop (the open position)', float(checks['backup_stop_checks'][0]['bare_sled_limit_mm']))]:
        Sm = S.translate([0, travel, 0])
        lock.append(dict(case=label, sled_y_mm=round(travel, 4),
                         sled_length_left_in_half_a_mm=round(max(0.0, sled_len / 2 - travel), 4),
                         half_a_lifted_2mm_overlap_with_sled_mm3=round(float((A.translate([0, 0, 2.0]) ^ Sm).volume()), 2),
                         half_a_lowered_2mm_overlap_with_sled_mm3=round(float((A.translate([0, 0, -2.0]) ^ Sm).volume()), 2)))
    out['seam_lock'] = dict(note='Half A is the loser\'s half when B wins. The seam teeth have vertical walls, so only sled lying in both halves stops one half lifting off the other.',
                            sled_length_mm=round(sled_len, 3), cases=lock,
                            seam_slack_before_teeth_bite_mm=checks['nominal_retention_checks'][1].get('taper_bite_mm'))

    # ---------------------------------------------------------------- tail to centre bridge, per setting
    sl = T['low_captured_sled']
    bridge = sl.vertices[sl.vertices[:, 2] > 18.0]
    bridge_half_y = float(np.abs(bridge[bridge[:, 2] < 18.85][:, 1]).max())
    out['tail_to_bridge_gap_mm'] = {str(r['reach_mm']): round(hc - 45.0 - bridge_half_y, 3) for hc, r in sorted(reach.items())}

    # ---------------------------------------------------------------- start mark against the seam
    mark = sl.vertices[sl.vertices[:, 2] > 18.85]
    fa = T['compact_frame_a']
    top19 = fa.vertices[np.abs(fa.vertices[:, 2] - 19.0) < 1e-3]
    tooth = top19[top19[:, 1] > 0.01]
    out['start_mark'] = dict(
        mark_x_mm=r3([mark[:, 0].min(), mark[:, 0].max()]), mark_y_mm=r3([mark[:, 1].min(), mark[:, 1].max()]),
        mark_top_z_mm=round(float(mark[:, 2].max()), 3), mark_height_above_bridge_mm=round(float(mark[:, 2].max()) - 18.8, 3),
        bridge_half_width_x_mm=round(float(np.abs(bridge[:, 0]).max()), 3),
        seam_reference_nearest_to_the_mark=dict(guide_lip_top_z_mm=16.0, guide_lip_inner_x_mm=round(lip_inner, 3),
                                                 lateral_gap_from_mark_end_mm=round(lip_inner - float(mark[:, 0].max()), 3),
                                                 height_below_mark_mm=round(float(mark[:, 2].max()) - 16.0, 3)),
        seam_on_boss_top_z19=dict(boss_x_mm=r3([np.abs(top19[:, 0]).min(), np.abs(top19[:, 0]).max()]),
                                  half_a_tooth_crosses_seam_to_y_mm=round(float(tooth[:, 1].max()), 3) if len(tooth) else None,
                                  tooth_x_mm=r3([np.abs(tooth[:, 0]).min(), np.abs(tooth[:, 0]).max()]) if len(tooth) else None),
        parallax_mm_per_10deg=dict({str(el): round((float(mark[:, 2].max()) - 16.0) / math.tan(math.radians(el)), 2) for el in (20, 30, 45, 60)}))

    # ---------------------------------------------------------------- layer stair steps on the hand surfaces (Z up on the bed)
    def crest_steps(radius, layer):
        steps = []
        for k in range(1, 6):
            d0, d1 = (k - 1) * layer, k * layer                  # depth below the crest top
            w = math.sqrt(max(0.0, radius ** 2 - (radius - d1) ** 2)) - math.sqrt(max(0.0, radius ** 2 - (radius - d0) ** 2))
            steps.append(dict(layer_below_top=k, tread_mm=round(w, 3), riser_mm=layer))
        return steps
    slope = next(f for f in pal['fillets'] if f['total_turn_deg'] < 60)        # the wrist fillet starts where the slope ends
    crest = next(f for f in pal['fillets'] if f['total_turn_deg'] > 100)
    slope_rise = crest['to_yz'][1] - slope['from_yz'][1]
    out['layer_steps'] = dict(
        orientation='as exported in print/: assembled Z up, so every hand surface is built from horizontal layers',
        crimp_crest_r2={f'{h} mm layers': crest_steps(2.0, h) for h in (0.2, 0.12, 0.08)},
        palm_crest_r2={'0.2 mm layers': crest_steps(2.0, 0.2)},
        palm_slope_45deg=dict(planar_rise_mm=round(slope_rise, 3), planar_length_mm=round(slope_rise * math.sqrt(2), 3),
                              riser_mm=0.2, tread_mm=0.2, pitch_along_slope_mm=round(0.2 * math.sqrt(2), 3),
                              steps_at_0_2mm=int(round(slope_rise / 0.2)), ridge_direction='along X, across the pull'),
        finger_face='vertical, so no steps: layer lines run along the bar',
        thumb_face='vertical, so no steps')

    with open(a.out, 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=1)
    brief = {k: v for k, v in out.items() if k not in ('palm_section_x0', 'crimp_section_x0', 'parts', 'channel_section_y60')}
    brief['palm_section_x0'] = {k: v for k, v in out['palm_section_x0'].items() if k != 'profile_yz_turn'}
    brief['crimp_section_x0'] = {k: v for k, v in out['crimp_section_x0'].items() if k != 'profile_yz_turn'}
    for k, v in brief.items():
        print('==', k)
        if isinstance(v, dict):
            for kk, vv in v.items():
                print('  ', kk, ':', json.dumps(vv))
        else:
            print('  ', json.dumps(v))
    print('wrote', a.out)


if __name__ == '__main__':
    main()
