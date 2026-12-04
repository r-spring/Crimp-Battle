"""verify_C4.py: the one measurement behind the K-21 verdict (consequence skeptic, label verify_C4).

Question. E-03 takes moments about a fixed pivot at the middle of the tail hook (local Y -40) with the
finger force at a fixed height, and calls the result the angle at which the grip lets go. The hook lips
exist only from the tail to hook_local_y1_mm (build.py:43, 190 to 195), so the lever depends on which
end of the lips bears, and the bar rises with the grip while the notch wall does not. This script
follows the grip along the lift path and reads, at each pose:
  - where the hook lips bear on the rails (overlap clipped to the hook zone, so tooth contact is not
    read as lip contact),
  - how deep each tooth still is in the rib and where it bears on the notch wall,
  - the up/pull ratio that holds the grip in that pose (moments about the lip contact).

Pose family: grip B at setting 50, rotated about the X axis through the hook middle at rail-top height
(v18's own pivot, build.py:400 to 407) by a tilt t (front up positive), then raised until the lips catch.
With a net upward force on the grip the lips stay against the rails, so these are the poses the grip
passes through. t = -1.566 degrees is the loaded pose measured by the mechanics review
(mechanics/out/grip.json, loaded_rock, setting 50); it is taken from there, not re-measured.

Decided before the run: if the lips bear at their front end (within 2 mm of local Y -34) once the
front is up, and the ratio needed rises along the path, E-03's number is the onset of lift and not
the release, and the verdict is "overstated" with the peak of the path as the threshold. If the lips
kept bearing at the tail end all the way (lever 38 mm or more), E-03's band would stand ("confirmed").

Anchor printed in the same run: the lift at which the lips catch a level grip, 1.149 mm in
mechanics/out/grip.json (play_up_before_hook_catches_mm).

Reads (read only): <v18>/assembly/low_captured_sled.stl, adjustable_crimp_b.stl, <v18>/model.json.
Writes: <scratch>/verify_C4_result.json. Nothing else.

Run:  python verify_C4.py "<path to v18>" "<scratch folder>"
"""
import sys

sys.dont_write_bytecode = True

import json
import math
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold, Mesh

V18 = Path(sys.argv[1])
OUT = Path(sys.argv[2])
P = json.loads((V18 / 'model.json').read_text(encoding='utf-8'))['parameters']
EPS = 0.01                      # mm3, the overlap threshold v18 and the mechanics review use
HP = 50.0                       # hold centre used here (reach 90)
DEFAULT_B = P['hold_defaults']['b']
RIB_TOP = P['index_rib_top_z_mm']                       # 15.0
RAIL_TOP = P['dovetail_top_z_mm']                       # 15.5
HOOK0, HOOK1 = P['hook_local_y0_mm'], P['hook_local_y1_mm']   # -46, -34
QY, QZ = HP + (HOOK0 + HOOK1) / 2, RAIL_TOP             # v18's pivot: hook middle, rail top
FACE_Y = -P['crimp_depth_mm'] / 2                       # finger face, local Y -7
TEETH = list(zip(P['index_teeth_local_y_mm'], P['index_tooth_heights_mm']))   # (-20, 2.0), (-30, 1.0)
HALF_W = P['index_tooth_width_mm'] / 2                  # 1.0
PADS = (('middle of the flat face', 22.9), ('lowest solved pad centre', 24.78),
        ('top of the flat face', 26.8), ('crimp top', 28.8))               # heights E-03 used
LOADED_TILT = -1.566            # mechanics/out/grip.json, player b, setting 50, loaded_rock.total_deg
OVER = 0.02                     # mm pushed past first contact to read where the contact is


def load(name):
    t = trimesh.load_mesh(V18 / 'assembly' / f'{name}.stl', process=True)
    m = Manifold(Mesh(np.asarray(t.vertices, dtype=np.float32), np.asarray(t.faces, dtype=np.uint32)))
    assert str(m.status()) == 'Error.NoError' and m.volume() > 0, (name, m.status())
    return m


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def ov(one, two):
    return max(0.0, float((one ^ two).volume()))


ROT = 1.0                       # set below from the mesh, so that a positive tilt is front up for player B


def pose(m, tilt, lift, dy=0.0):
    """Tilt about the X axis through (QY, QZ), front up positive for player B, then move by (dy, lift)."""
    return m.translate([0, -QY, -QZ]).rotate([ROT * tilt, 0, 0]).translate([0, QY + dy, QZ + lift])


def tp(y_local, z, tilt, lift, dy=0.0):
    """The same move applied to one point given in grip-local Y and assembly Z. Returns sled-frame (y, z)."""
    th = math.radians(tilt)
    a, b = HP + y_local - QY, z - QZ
    return QY + a * math.cos(th) - b * math.sin(th) + dy, QZ + a * math.sin(th) + b * math.cos(th) + lift


def back(y, z, tilt, lift, dy=0.0):
    """Sled-frame point back to grip-local Y and seated Z."""
    th = math.radians(tilt)
    a, b = y - dy - QY, z - lift - QZ
    return QY + a * math.cos(th) + b * math.sin(th) - HP, QZ - a * math.sin(th) + b * math.cos(th)


def first_contact(fn, lo, hi, tol=5e-4):
    """Largest value in [lo, hi] before the overlap fn(value) exceeds EPS; None if fn(lo) already overlaps."""
    if fn(lo) > EPS:
        return None
    if fn(hi) <= EPS:
        return hi
    while hi - lo > tol:
        mid = (lo + hi) / 2
        if fn(mid) > EPS:
            hi = mid
        else:
            lo = mid
    return lo


def centroid(m):
    """Centre of the overlap body (volume centroid; the bounding box centre if that fails), its volume and Y range."""
    vol = float(m.volume())
    bb = np.asarray(m.bounding_box()).reshape(2, 3)
    c = [float(v) for v in (bb[0] + bb[1]) / 2]
    try:
        me = m.to_mesh()
        tm = trimesh.Trimesh(vertices=np.asarray(me.vert_properties)[:, :3], faces=np.asarray(me.tri_verts), process=False)
        cm = [float(v) for v in tm.center_mass]
        if all(math.isfinite(v) for v in cm) and all(bb[0, i] - 1e-3 <= cm[i] <= bb[1, i] + 1e-3 for i in range(3)):
            c = cm
    except Exception:
        pass
    return c, vol, [float(bb[0, 1]), float(bb[1, 1])]


sled = load('low_captured_sled')
grip = load('adjustable_crimp_b').translate([0, HP - DEFAULT_B, 0])
# sign of the mesh rotation: a positive tilt must raise the bar (front up for player B)
_seated_top = float(np.asarray(grip.bounding_box()).reshape(2, 3)[1, 2])
if float(np.asarray(pose(grip, 3.0, 0.0).bounding_box()).reshape(2, 3)[1, 2]) < _seated_top:
    ROT = -1.0
# clipped before moving: the hook zone (lips, local Y -47 to -33.5) and the two teeth below the channel roof
g_hook = grip ^ box(-60, 60, HP - 47.0, HP - 33.5, 0, 40)
g_teeth = grip ^ box(-15.2, 15.2, HP - 32.0, HP - 18.0, 12.0, P['index_channel_roof_z_mm'] - 0.001)


def lift_to_lips(tilt):
    return first_contact(lambda d: ov(pose(g_hook, tilt, d), sled), 0.0, 3.0)


def measure(tilt):
    lift = lift_to_lips(tilt)
    r = dict(tilt_front_up_deg=tilt, lift_until_lips_catch_mm=None if lift is None else round(lift, 4))
    if lift is None:
        return r
    # where the lips bear
    c, vol, yr = centroid(pose(g_hook, tilt, lift + OVER) ^ sled)
    yl, _ = back(c[1], c[2], tilt, lift + OVER)
    r['lip_contact'] = dict(local_y_mm=round(yl, 2), sled_y_mm=round(c[1], 2), z_mm=round(c[2], 2),
                            contact_spans_local_y_mm=[round(yr[0] - HP, 2), round(yr[1] - HP, 2)],
                            overlap_mm3_at_0p02_past=round(vol, 4))
    yh, zh = c[1], c[2]
    # is the whole grip clear of the sled in this pose (0.002 mm short of lip contact)?
    r['whole_grip_overlap_mm3'] = round(ov(pose(grip, tilt, lift - 0.002), sled), 4)
    # teeth: depth left in the rib, read from the front bottom corner of each tooth
    depth = []
    for ly, h in TEETH:
        _, zc = tp(ly + HALF_W, RIB_TOP - h, tilt, lift)
        depth.append(dict(tooth_local_y=ly, depth_in_rib_mm=round(max(0.0, RIB_TOP - zc), 3),
                          front_bottom_corner_z_mm=round(zc, 3)))
    r['teeth'] = depth
    # teeth: bearing on the notch walls, measured by pushing the teeth outward
    free = first_contact(lambda d: ov(pose(g_teeth, tilt, lift, d), sled), 0.0, 1.5)
    r['outward_travel_until_teeth_bear_mm'] = None if free is None else round(free, 4)
    engaged = free is not None and free < 1.5
    if engaged:
        cb, vb, _ = centroid(pose(g_teeth, tilt, lift, free + 0.05) ^ sled)
        r['tooth_bearing'] = dict(area_mm2=round(vb / 0.05, 1), sled_y_mm=round(cb[1], 2), z_mm=round(cb[2], 3))
        yt, zt = cb[1], cb[2]
    else:
        r['tooth_bearing'] = dict(area_mm2=0.0, note='teeth clear of the rib: released')
        return r
    # up/pull that holds this pose: moments about the lip contact, front reaction zero.
    # up * (y_pad - y_lip) = pull * (z_pad - z_tooth) + tooth_term * pull * (y_tooth - y_lip)
    yh += free                  # the lips slide out along the rails with the grip
    rows = {}
    for label, zf in PADS:
        yp, zp = tp(FACE_Y, zf, tilt, lift, free)
        arm_u, arm_c, arm_t = yp - yh, zp - zt, yt - yh
        row = dict(pad_z_now_mm=round(zp, 2), up_lever_mm=round(arm_u, 2), couple_arm_mm=round(arm_c, 2),
                   tooth_lever_mm=round(arm_t, 2))
        for mu in (0.0, 0.25):
            phi = math.atan(mu)
            for name, term in (('vertical teeth (v18)', mu),
                               ('20 degree rake (E-03 fix 2)', math.tan(math.radians(20.0) + phi)),
                               ('14 degree taper (S-01 Path A)', -math.tan(math.radians(14.0) - phi))):
                ratio = (arm_c + term * arm_t) / arm_u
                row[f'{name}, tooth friction {mu}'] = dict(up_over_pull=round(ratio, 3),
                                                           deg_above_level=round(math.degrees(math.atan(ratio)), 1))
        rows[label] = row
    r['up_over_pull_to_hold_this_pose'] = rows
    return r


def tooth1_depth(tilt):
    lift = lift_to_lips(tilt)
    _, zc = tp(TEETH[0][0] + HALF_W, RIB_TOP - TEETH[0][1], tilt, lift)
    return RIB_TOP - zc


# sign check and anchor
bb0 = np.asarray(grip.bounding_box()).reshape(2, 3)
bb3 = np.asarray(pose(grip, 3.0, 0.0).bounding_box()).reshape(2, 3)
anchor = dict(
    lift_until_lips_catch_level_grip_mm=round(lift_to_lips(0.0), 4), mechanics_review_value_mm=1.1494,
    grip_top_z_seated_mm=round(float(bb0[1, 2]), 3), grip_top_z_at_plus_3_deg_mm=round(float(bb3[1, 2]), 3),
    sign_note='front up positive: the bar top must rise at +3 degrees')

# the tilt at which the tall tooth's front bottom corner reaches the rib top (release), by bisection
lo, hi = 0.0, 8.0
while hi - lo > 0.005:
    mid = (lo + hi) / 2
    if tooth1_depth(mid) > 0:
        lo = mid
    else:
        hi = mid
release_tilt = round(lo, 3)

tilts = [LOADED_TILT, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, release_tilt, round(release_tilt + 0.3, 3)]
path = [measure(t) for t in tilts]
_, bar_seated = tp(FACE_Y, 24.78, 0.0, 0.0)
_, bar_release = tp(FACE_Y, 24.78, release_tilt, lift_to_lips(release_tilt))

# poses in which the tall tooth is still in the rib (the last entry of the path is past release)
held = [p for p in path if 'up_over_pull_to_hold_this_pose' in p and p['tilt_front_up_deg'] <= release_tilt]


def col(p, pad, key):
    return p['up_over_pull_to_hold_this_pose'][pad][key]['up_over_pull']


summary = {}
for label, _ in PADS:
    s = {}
    for key in held[0]['up_over_pull_to_hold_this_pose'][label]:
        if not isinstance(held[0]['up_over_pull_to_hold_this_pose'][label][key], dict):
            continue
        onset = col(held[0], label, key)
        peak_pose = max(held, key=lambda p: col(p, label, key))
        peak = col(peak_pose, label, key)
        s[key] = dict(onset_at_the_loaded_pose=dict(up_over_pull=onset, deg=round(math.degrees(math.atan(onset)), 1)),
                      peak_along_the_path=dict(up_over_pull=peak, deg=round(math.degrees(math.atan(peak)), 1),
                                               at_tilt_deg=peak_pose['tilt_front_up_deg']))
    summary[label] = s

result = dict(
    what='K-21: lip contact, tooth engagement and the up/pull ratio along the lift path, grip B at setting 50',
    anchor=anchor, release_tilt_after_the_lips_catch_deg=release_tilt,
    bar_rise_at_release_mm=round(bar_release - bar_seated, 3),
    e03_for_comparison=dict(pivot_local_y_mm=-40.0, up_lever_mm=33.0, tooth_height_z_mm=14.167, tooth_lever_mm=16.667,
                            ratios_no_friction=[0.265, 0.322, 0.383, 0.443], ratios_friction_0p25=[0.391, 0.448, 0.509, 0.570]),
    path=path, summary=summary)
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'verify_C4_result.json').write_text(json.dumps(result, indent=1), encoding='utf-8')

print('anchor', json.dumps(anchor))
print('release tilt after the lips catch, deg:', release_tilt, ' bar rise at release, mm:', result['bar_rise_at_release_mm'])
for p in path:
    t = p.get('teeth', [{}, {}])
    print('tilt %7.3f  lift %s  lips at local Y %s  whole-grip overlap %s  tooth depths %s / %s  bearing %s' % (
        p['tilt_front_up_deg'], p['lift_until_lips_catch_mm'], p.get('lip_contact', {}).get('local_y_mm'),
        p.get('whole_grip_overlap_mm3'), t[0].get('depth_in_rib_mm'), t[1].get('depth_in_rib_mm'),
        json.dumps(p.get('tooth_bearing'))))
    if 'up_over_pull_to_hold_this_pose' in p:
        row = p['up_over_pull_to_hold_this_pose']['lowest solved pad centre']
        print('      pad Z 24.78: levers up %.2f, couple %.2f, tooth %.2f ; ' % (row['up_lever_mm'], row['couple_arm_mm'], row['tooth_lever_mm'])
              + ' ; '.join('%s: %.3f (%.1f deg)' % (k, v['up_over_pull'], v['deg_above_level']) for k, v in row.items() if isinstance(v, dict)))
print('summary', json.dumps(summary, indent=1))
print('wrote', OUT / 'verify_C4_result.json')
