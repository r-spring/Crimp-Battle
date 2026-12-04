"""Sled in its channel: running clearance, lips, racking, stops, park. Exported STLs only."""
import numpy as np
from common import *

a, b, sl, ga, gb = parts()
frame = a + b
R = {}
R['centred_overlap_mm3'] = ov(sl, frame)
R['play_x_mm'] = first_contact(lambda d: ov(sl.translate([d, 0, 0]), frame), 0, 3)
R['play_up_mm'] = first_contact(lambda d: ov(sl.translate([0, 0, d]), frame), 0, 3)
R['play_down_mm'] = first_contact(lambda d: ov(sl.translate([0, 0, -d]), frame), 0, 3)
for axis, name, piv in (('z', 'yaw_rack', (0, 0, 7.4)), ('x', 'pitch', (0, 0, 7.4)), ('y', 'roll', (0, 0, 7.4))):
    R[f'{name}_free_deg'] = first_contact(lambda t: ov(rot_about(sl, axis, t, piv), frame), 0, 10, tol=0.002)

# loaded group (longest overhang: both grips at 65) racking at centre and at a win stop
for hp in (50, 65):
    grp = sl + grip_at(ga, -1, hp, 'a') + grip_at(gb, 1, hp, 'b')
    travel = PALM_FRONT - (hp + 7.0)
    R[f'yaw_rack_loaded_both_at_{hp}_centre_deg'] = first_contact(
        lambda t: ov(rot_about(grp, 'z', t, (0, 0, 7.4)), frame), 0, 10, tol=0.002)
    back = grp.translate([0, travel - 0.05, 0])
    R[f'yaw_rack_loaded_both_at_{hp}_0p05_before_stop_deg'] = first_contact(
        lambda t: ov(rot_about(back, 'z', t, (0, travel, 7.4)), frame), 0, 10, tol=0.002)

# backup stops and park
stops = []
for sign in (-1, 1):
    at = ov(sl.translate([0, sign * PARK, 0]), frame)
    beyond = sl.translate([0, sign * (PARK + 0.1), 0]) ^ frame
    bb = np.asarray(beyond.bounding_box()).reshape(2, 3)
    stops.append(dict(direction=sign, park_y=round(PARK, 3), at_park_overlap_mm3=at,
                      stop_contact_area_mm2=round(float(beyond.volume()) / 0.1, 1),
                      stop_contact_z_mm=[round(float(bb[0, 2]), 2), round(float(bb[1, 2]), 2)],
                      stop_contact_x_mm=[round(float(bb[0, 0]), 2), round(float(bb[1, 0]), 2)]))
R['backup_stops'] = stops
R['park_clear_of_seam_mm'] = round(PARK - SLED_HALF, 4)
R['backup_stop_ledge_length_before_palm_block_mm'] = round(PALM_FRONT - STOP_INNER, 3)

# guide lip overhang measured on half B: section at Y = 60
import trimesh
tb = trimesh.load_mesh(V18 / 'assembly' / 'compact_frame_b.stl', process=True)
sec = tb.section(plane_origin=[0, 60, 0], plane_normal=[0, 1, 0])
v = np.asarray(sec.vertices)
right = v[(v[:, 0] > 30) & (v[:, 0] < 58)]
R['channel_section_at_y60_right_side_xz'] = sorted({(round(float(p[0]), 3), round(float(p[2]), 3)) for p in right})
ts = trimesh.load_mesh(V18 / 'assembly' / 'low_captured_sled.stl', process=True)
sec = ts.section(plane_origin=[0, 30, 0], plane_normal=[0, 1, 0])
v = np.asarray(sec.vertices)
R['sled_section_at_y30_right_side_xz'] = sorted({(round(float(p[0]), 3), round(float(p[2]), 3)) for p in v if p[0] > 14})

# vertical lock of the halves by the sled, along the travel: lift A together with the sled's free rise
lock = []
up = R['play_up_mm']
down = R['play_down_mm']
for y in (0, 20, 40, 45, 50, 54.0, 54.787, 55.0, PARK):
    s = sl.translate([0, float(y), up])                       # sled already hard up under B's lips
    blocked = ov(a.translate([0, 0, up + down + 0.5]), s)     # A lifted 0.5 mm past all the play
    lock.append(dict(sled_y=round(float(y), 3), sled_length_in_half_A_mm=round(SLED_HALF - float(y), 3),
                     blocking_volume_at_0p5_mm3=round(blocked, 2)))
R['vertical_lock_vs_sled_position'] = lock
save('sled', R)
