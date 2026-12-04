"""Disassembly and assembly paths, swept in small steps on v18's exported STLs.

Each step moves one body (or one rigid group) and reports the worst overlap volume against everything
it could hit, plus where along the step the worst value occurs. Steps: 0.25 mm in translation.
"""
import numpy as np
from common import *

a, b, sl, ga, gb = parts()
STEP = 0.25
RELEASE_DEG = 6.711           # v18 checks.json release_geometry.release_tilt_deg
PIVOT_LOCAL = -40.0           # v18 checks.json release_geometry.pivot_local_y_mm
RAIL_TOP = P['dovetail_top_z_mm']
RIB_CLEAR = P['dovetail_end_y_mm'] - min(P['index_teeth_local_y_mm']) + P['index_tooth_width_mm']   # 86
SWAP_END = max(max(HOLDS), P['dovetail_end_y_mm'] - P['hold_tail_inner_y_mm']) + 2                   # 101


def grip(letter, hp, tilt=0.0, sled_y=0.0, dz=0.0):
    sign, g = (-1, ga) if letter == 'a' else (1, gb)
    m = grip_at(g, sign, hp, letter)
    if tilt:
        m = rot_about(m, 'x', sign * tilt, (0, sign * (hp + PIVOT_LOCAL), RAIL_TOP))
    return m.translate([0, sled_y, dz])


def sweep(label, movers, fixed, note=''):
    """movers: list of (parameter, Manifold). Returns worst overlap and the first blocked parameter."""
    worst = 0.0
    at = None
    first = None
    for q, m in movers:
        v = ov(m, fixed)
        if v > worst:
            worst, at = v, q
        if first is None and v > EPS:
            first = q
    row = dict(step=label, samples=len(movers), worst_overlap_mm3=round(worst, 3), worst_at=at,
               first_blocked_at=first, clear=worst <= EPS)
    if note:
        row['note'] = note
    return row


def rng(x0, x1, step=STEP):
    n = int(round(abs(x1 - x0) / step))
    return [float(v) for v in np.linspace(x0, x1, n + 1)]


def remove_grip(letter, hp, others, sled_y=0.0):
    """Tilt, slide out past the rib, lay flat, slide off the rails, lift out. Returns step rows."""
    rows = []
    fixed = others
    rows.append(sweep(f'grip {letter}: tilt front up 0 to {RELEASE_DEG} deg at setting {hp}',
                      [(t, grip(letter, hp, t, sled_y)) for t in rng(0, RELEASE_DEG, 0.25)] +
                      [(RELEASE_DEG, grip(letter, hp, RELEASE_DEG, sled_y))], fixed))
    rows.append(sweep(f'grip {letter}: slide outward tilted, {hp} to {RIB_CLEAR:g}',
                      [(h, grip(letter, h, RELEASE_DEG, sled_y)) for h in rng(hp, RIB_CLEAR)], fixed))
    rows.append(sweep(f'grip {letter}: lay flat at {RIB_CLEAR:g}',
                      [(t, grip(letter, RIB_CLEAR, t, sled_y)) for t in rng(RELEASE_DEG, 0, 0.25)], fixed))
    rows.append(sweep(f'grip {letter}: slide outward flat, {RIB_CLEAR:g} to {SWAP_END:g}',
                      [(h, grip(letter, h, 0, sled_y)) for h in rng(RIB_CLEAR, SWAP_END)], fixed))
    rows.append(sweep(f'grip {letter}: lift straight out at {SWAP_END:g}',
                      [(z, grip(letter, SWAP_END, 0, sled_y, z)) for z in rng(0, 40)], fixed))
    return rows


R = {}

# ---------------------------------------------------------------- D0: start state, as used
start = sl + grip('a', 55) + grip('b', 55)
R['start_state_overlap_mm3'] = dict(moving_vs_frame=ov(start, a + b), grip_a_vs_sled=ov(grip('a', 55), sl),
                                    grip_b_vs_sled=ov(grip('b', 55), sl), a_vs_b=ov(a, b))

# ---------------------------------------------------------------- D1: the instruction as written in model.json
# "To open the frame, push the sled fully into one half again and lift the other half straight up."
D1 = []
for hp in HOLDS:
    mv = sl + grip('a', 55) + grip('b', hp)
    D1.append(sweep(f'as written: push sled with both grips (B at {hp}) toward B, 0 to park {PARK:.3f}',
                    [(y, mv.translate([0, y, 0])) for y in rng(0, 55.25)] + [(PARK, mv.translate([0, PARK, 0]))], a + b))
# furthest the loaded sled gets with B at 50 is the win stop; lift A from there
y_stop = PALM_FRONT - 57.0
mv = (sl + grip('a', 55) + grip('b', 50)).translate([0, y_stop, 0])
D1.append(sweep(f'as written: lift half A with the loaded sled at its B stop ({y_stop:.3f})',
                [(z, a.translate([0, 0, z])) for z in rng(0, 25)], b + mv))
# bare sled parked, grip A still on, lift A (the other half) as the instruction says
mv = (sl + grip('a', 55)).translate([0, PARK, 0])
D1.append(sweep('as written: grip B removed, sled parked in B, grip A still on, lift half A',
                [(z, a.translate([0, 0, z])) for z in rng(0, 25)], b + mv))
R['D1_instruction_as_written'] = D1

# ---------------------------------------------------------------- D2: a path that works, step by step
D2 = []
D2 += remove_grip('b', 55, a + b + sl + grip('a', 55))
D2 += remove_grip('a', 55, a + b + sl)
D2.append(sweep(f'bare sled: slide into half B, 0 to park {PARK:.3f}',
                [(y, sl.translate([0, y, 0])) for y in rng(0, 55.25)] + [(PARK, sl.translate([0, PARK, 0]))], a + b))
parked = sl.translate([0, PARK, 0])
D2.append(sweep('lift half A straight up 0 to 40 (teeth leave the sockets at 19)',
                [(z, a.translate([0, 0, z])) for z in rng(0, 40)], b + parked))
D2.append(sweep('bare sled: slide out of half B through the open seam end, park to -70',
                [(y, sl.translate([0, y, 0])) for y in rng(PARK, -70)], b))
R['D2_working_disassembly'] = D2
R['D2_worst_overlap_mm3'] = max(r['worst_overlap_mm3'] for r in D2)
# closest approach while A lifts (nominal clearance left on the path)
R['D2_lift_min_gap_mm'] = min(gap(a.translate([0, 0, z]), b + parked, 2.0) for z in (0.0, 5.0, 10.0, 18.0))

# ---------------------------------------------------------------- D3: shorter path, one grip left on
D3 = []
mv = (sl + grip('a', 55))
D3.append(sweep('grip A left on: slide sled + grip A into half B to park',
                [(y, mv.translate([0, y, 0])) for y in rng(0, 55.25)] + [(PARK, mv.translate([0, PARK, 0]))], a + b))
for hp in HOLDS:
    grp = b + (sl + grip('a', hp)).translate([0, PARK, 0])
    D3.append(sweep(f'grip A left on at {hp}: lift half B with the sled and grip A in it, 0 to 40',
                    [(z, grp.translate([0, 0, z])) for z in rng(0, 40)], a))
R['D3_one_grip_left_on'] = D3

# ---------------------------------------------------------------- A1: assembly_order as written
A1 = []
for letter in ('a', 'b'):
    fixed = sl
    A1.append(sweep(f'step 1 grip {letter} onto the bare sled: flat {SWAP_END:g} to {RIB_CLEAR:g}',
                    [(h, grip(letter, h)) for h in rng(SWAP_END, RIB_CLEAR)], fixed))
    A1.append(sweep(f'step 1 grip {letter}: tilt at {RIB_CLEAR:g}, slide tilted to 55, drop',
                    [(h, grip(letter, h, RELEASE_DEG)) for h in rng(RIB_CLEAR, 55)] +
                    [(t, grip(letter, 55, t)) for t in rng(RELEASE_DEG, 0, 0.25)], fixed))
for hp in HOLDS:
    mv = sl + grip('a', 55) + grip('b', hp)
    A1.append(sweep(f'step 2 as written: loaded sled (B at {hp}) enters half B from the seam end, -70 to park',
                    [(y, mv.translate([0, y, 0])) for y in rng(-70, 55.25)] + [(PARK, mv.translate([0, PARK, 0]))], b))
mv = (sl + grip('a', 55) + grip('b', 50)).translate([0, y_stop, 0])
A1.append(sweep('step 2 as written: lower half A onto B with the loaded sled at its B stop',
                [(z, a.translate([0, 0, z])) for z in rng(40, 0)], b + mv))
R['A1_assembly_order_as_written'] = A1

# ---------------------------------------------------------------- A2: an order that works
A2 = []
A2.append(sweep('bare sled enters half B from the seam end, -70 to park',
                [(y, sl.translate([0, y, 0])) for y in rng(-70, 55.25)] + [(PARK, parked)], b))
A2.append(sweep('lower half A onto B, 40 to 0', [(z, a.translate([0, 0, z])) for z in rng(40, 0)], b + parked))
A2.append(sweep('slide the sled back to centre', [(y, sl.translate([0, y, 0])) for y in rng(55.25, 0)], a + b))
for letter in ('a', 'b'):
    other = grip('a', 55) if letter == 'b' else None
    fixed = a + b + sl + (other if other is not None else Manifold())
    A2.append(sweep(f'grip {letter}: lower into the closed frame at {SWAP_END:g}, 40 to 0',
                    [(z, grip(letter, SWAP_END, 0, 0, z)) for z in rng(40, 0)], fixed))
    A2.append(sweep(f'grip {letter}: slide inward flat, {SWAP_END:g} to {RIB_CLEAR:g}',
                    [(h, grip(letter, h)) for h in rng(SWAP_END, RIB_CLEAR)], fixed))
    A2.append(sweep(f'grip {letter}: tilt up at {RIB_CLEAR:g}',
                    [(t, grip(letter, RIB_CLEAR, t)) for t in rng(0, RELEASE_DEG, 0.25)], fixed))
    for hp in (50, 65):
        A2.append(sweep(f'grip {letter}: slide inward tilted, {RIB_CLEAR:g} to {hp}, then drop',
                        [(h, grip(letter, h, RELEASE_DEG)) for h in rng(RIB_CLEAR, hp)] +
                        [(t, grip(letter, hp, t)) for t in rng(RELEASE_DEG, 0, 0.25)], fixed))
R['A2_working_assembly'] = A2
R['A2_worst_overlap_mm3'] = max(r['worst_overlap_mm3'] for r in A2)

# ---------------------------------------------------------------- drop-in window and what the grip rests on
g101 = grip('b', SWAP_END)
bb = np.asarray(g101.bounding_box()).reshape(2, 3)
R['drop_in_window'] = dict(sled_end_y=SLED_HALF, palm_wall_y=PALM_FRONT, window_mm=round(PALM_FRONT - SLED_HALF, 3),
                           grip_length_mm=round(float(bb[1, 1] - bb[0, 1]), 3),
                           grip_y_at_drop=[round(float(bb[0, 1]), 3), round(float(bb[1, 1]), 3)],
                           end_clearance_to_palm_wall_mm=round(PALM_FRONT - float(bb[1, 1]), 3),
                           end_clearance_to_sled_end_mm=round(float(bb[0, 1]) - SLED_HALF, 3),
                           free_fall_below_rail_height_mm=first_contact(
                               lambda d: ov(g101.translate([0, 0, -d]), a + b + sl), 0, 12))
# how far the hook is on the rail while the grip is being started inward
R['hook_on_rail_mm_by_position'] = {str(h): round(max(0.0, min(h + P['hook_local_y1_mm'], 54.0) - max(h + P['hook_local_y0_mm'], 4.0)), 2)
                                    for h in (101, 100, 96, 92, 88, 86, 65, 50)}

# ---------------------------------------------------------------- tolerance sensitivity of the frame lift
T = {}
T['lift_with_A_shifted_x_0p15'] = max(ov(a.translate([0.15, 0, z]), b + parked) for z in rng(0, 19, 1.0))
T['lift_with_A_pitched_1deg_about_seam_top'] = max(
    ov(rot_about(a, 'x', -1.0, (0, 0, 19)).translate([0, 0, z]), b + parked) for z in rng(0, 19, 1.0))
T['lower_A_with_sled_0p3_proud_of_seam'] = max(
    ov(a.translate([0, 0, z]), b + sl.translate([0, PARK - 0.3 - (PARK - SLED_HALF), 0])) for z in rng(40, 0, 1.0))
T['lower_A_drawn_back_0p2_with_sled_0p3_proud'] = max(
    ov(a.translate([0, -0.2, z]), b + sl.translate([0, SLED_HALF - 0.3, 0])) for z in rng(40, 0, 1.0))
R['tolerance_probes_mm3'] = {k: round(v, 3) for k, v in T.items()}
save('paths', R)
