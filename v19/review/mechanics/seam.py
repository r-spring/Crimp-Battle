"""Seam between the two frame halves: fit, slack, what blocks each direction. Measured on the STLs."""
import numpy as np
import trimesh
from common import *

a, b, sl, ga, gb = parts()
R = {}

# --- as exported
R['seated_overlap_mm3'] = ov(a, b)
R['seated_min_gap_mm'] = gap(a, b)

# --- tooth and socket outline measured on a plan section at Z = 10
ta = trimesh.load_mesh(V18 / 'assembly' / 'compact_frame_a.stl', process=True)
tb = trimesh.load_mesh(V18 / 'assembly' / 'compact_frame_b.stl', process=True)
va = ta.vertices
tooth = va[(va[:, 1] > 1e-4) & (va[:, 0] > 0)]            # A's material past the seam, +X side
R['tooth_A_past_seam'] = dict(
    x_at_tip=[float(tooth[tooth[:, 1] > 5.9][:, 0].min()), float(tooth[tooth[:, 1] > 5.9][:, 0].max())],
    reach_y=float(tooth[:, 1].max()), z=[float(tooth[:, 2].min()), float(tooth[:, 2].max())])
sa = ta.section(plane_origin=[0, 0, 10], plane_normal=[0, 0, 1])
sb = tb.section(plane_origin=[0, 0, 10], plane_normal=[0, 0, 1])
pa = np.asarray(sa.vertices)[:, :2]
pb = np.asarray(sb.vertices)[:, :2]
neck = pa[(np.abs(pa[:, 1]) < 1e-3) & (pa[:, 0] > 50) & (pa[:, 0] < 66)]
R['tooth_A_width_at_seam_plane_mm'] = float(neck[:, 0].max() - neck[:, 0].min()) if len(neck) else None
R['tooth_A_x_at_seam_plane'] = sorted(set(np.round(neck[:, 0], 3).tolist()))
sock = pb[(pb[:, 0] > 46.5) & (pb[:, 0] < 69.5) & (pb[:, 1] < 7) & (pb[:, 1] > -0.01)]
tip = sock[sock[:, 1] > 6.0]
mouth = sock[np.abs(sock[:, 1]) < 1e-3]
R['socket_B'] = dict(depth_y=float(sock[:, 1].max()),
                     x_at_tip=[float(tip[:, 0].min()), float(tip[:, 0].max())],
                     x_at_mouth=sorted(set(np.round(mouth[:, 0], 3).tolist())))
R['socket_outer_wall_mm'] = dict(at_root_y6=round(70.0 - float(tip[:, 0].max()), 3),
                                 note='boss outer face is X=70; root of the outer finger is at the socket tip')
R['socket_inner_wall_to_boss_inner_face_mm'] = round(float(tip[:, 0].min()) - 46.0, 3)

# --- free play of half A against half B (sled absent), by bisection on overlap volume
R['slack_y_apart_mm'] = first_contact(lambda d: ov(a.translate([0, -d, 0]), b), 0, 3)
R['slack_y_together_mm'] = first_contact(lambda d: ov(a.translate([0, d, 0]), b), 0, 3)
R['slack_x_mm'] = first_contact(lambda d: ov(a.translate([d, 0, 0]), b), 0, 3)
# with A drawn back by half the slack, sideways play grows (taper)
half = (R['slack_y_apart_mm'] or 0) / 2
R['slack_x_with_A_drawn_back_half_slack_mm'] = first_contact(lambda d: ov(a.translate([d, -half, 0]), b), 0, 3)
R['block_volume_at_1mm_apart_mm3'] = ov(a.translate([0, -1.0, 0]), b)
R['block_volume_at_2mm_apart_mm3'] = ov(a.translate([0, -2.0, 0]), b)

# --- rotations of A against B about the seam, sled absent. Pivot chosen at the seam.
# hinge about X (halves folding up or down), pivots at the bottom and top edge of the butt faces
for name, pivot in (('bottom_edge_z0', (0, 0, 0)), ('top_edge_z19', (0, 0, 19)), ('mid_z9.5', (0, 0, 9.5))):
    for sgn, tag in ((1, 'pos'), (-1, 'neg')):
        R[f'hinge_x_{name}_{tag}_deg'] = first_contact(
            lambda d: ov(rot_about(a, 'x', sgn * d, pivot), b), 0, 20, tol=1e-3)
# roll about Y (one half twisting against the other), pivot on the centreline at mid height
for sgn, tag in ((1, 'pos'), (-1, 'neg')):
    R[f'roll_y_{tag}_deg'] = first_contact(lambda d: ov(rot_about(a, 'y', sgn * d, (0, 0, 9.5)), b), 0, 20, tol=1e-3)
    R[f'yaw_z_{tag}_deg'] = first_contact(lambda d: ov(rot_about(a, 'z', sgn * d, (0, 0, 0)), b), 0, 20, tol=1e-3)

# --- straight lift with no sled: is anything at all in the way?
R['lift_no_sled_max_overlap_mm3'] = max(ov(a.translate([0, 0, float(z)]), b) for z in np.arange(0.25, 25.01, 0.25))

# --- vertical lock by the sled. The sled is not fixed: lifting A carries the sled up once A's floor
# reaches it, until the sled's flange meets B's guide lip. Measure both free moves on the meshes.
floor_to_sled = first_contact(lambda d: ov(a.translate([0, 0, d]), sl), 0, 3)       # A rises under the sled
sled_to_lip = first_contact(lambda d: ov(sl.translate([0, 0, d]), b), 0, 3)        # sled rises under B's lip
R['lift_free_before_A_floor_meets_sled_mm'] = floor_to_sled
R['sled_free_rise_under_lip_mm'] = sled_to_lip
R['total_vertical_play_between_halves_sled_centred_mm'] = floor_to_sled + sled_to_lip
# hinge play with the sled centred: A and sled together against B, pivot at the top edge of the seam
free = floor_to_sled + sled_to_lip

# --- how much of the sled is left in the losing half at each player's win stop, per setting
rows = []
for hp in HOLDS:
    travel = PALM_FRONT - (hp + P['hold_terminal_face_local_y_mm'])
    s = sl.translate([0, travel, 0])                      # B wins: sled goes to +Y, leaves half A
    in_a_len = SLED_HALF - travel
    # lock volume: sled material that sits under A's guide lips (lift A 1 mm more than the free play)
    lock = ov(a.translate([0, 0, floor_to_sled + sled_to_lip + 1.0]), s.translate([0, 0, sled_to_lip]))
    under_lip = ov(s.translate([0, 0, sled_to_lip + 0.3]), a)   # sled flange against A's lip, lifted 0.3 into it
    rows.append(dict(setting_mm=hp, reach_mm=133 - (hp - 7), win_travel_mm=round(travel, 3),
                     sled_length_left_in_losing_half_mm=round(in_a_len, 3),
                     flange_under_lip_engagement_mm3_at_0p3=round(under_lip, 3)))
R['sled_lock_at_win_stop'] = rows
R['sled_parked_clear_of_seam_mm'] = PARK - SLED_HALF
R['sled_parked_min_gap_to_other_half_mm'] = gap(sl.translate([0, PARK, 0]), a)
save('seam', R)
