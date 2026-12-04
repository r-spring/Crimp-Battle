"""Hand-calculation checks for behaviour in use. Arithmetic only: every load is an assumption, stated below.

Reads geometry.json and hand_pose_v18.json (written by the two measuring scripts in this folder),
<root>/v18/model.json (the build parameters) and the v18 assembly meshes (for centres of mass).
Writes use_loads.json here. Nothing is written into v18.

Run:  python use_loads.py [--root "C:/.../Crimp Battle"]

Loads used (v04/research/DESIGN_BRIEF.md): finger pull per hand 351 to 576 N (line 55), heel down-force
100 to 190 N at a 400 N pull (line 116), thumb push 110 N (line 130). Pressure thresholds
(v04/research/digest/anthropometrics.md line 46): discomfort finger 188, palm 200, thenar 100 kPa;
pain finger 560, palm 576, thenar 505 kPa. Friction coefficients are assumed ranges, not measured.
"""
import argparse
import json
import math
import os
import sys

sys.dont_write_bytecode = True

import measure_geometry as G            # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
AP = argparse.ArgumentParser()
AP.add_argument('--root', default=r'C:\Users\rober\Documents\3D Designs\Crimp Battle')
ARGS = AP.parse_args()
V18 = os.path.join(ARGS.root, 'v18')
GEO = json.load(open(os.path.join(HERE, 'geometry.json'), encoding='utf-8'))
POSE = json.load(open(os.path.join(HERE, 'hand_pose_v18.json'), encoding='utf-8'))
PAR = json.load(open(os.path.join(V18, 'model.json'), encoding='utf-8'))['parameters']
G_N = 9.81
out = {}


def r(v, n=2):
    return round(float(v), n)


# ---------------------------------------------------------------- 1 palm brace: friction the palm needs
def mu_needed(theta_deg, push, down):
    """Palm pushes the frame toward the opponent with `push` and down with `down` on a surface whose
    tangent rises toward the opponent at theta. Friction coefficient needed for it not to slide up and over."""
    t = math.radians(theta_deg)
    return (push * math.cos(t) - down * math.sin(t)) / (push * math.sin(t) + down * math.cos(t))


touching = [x for x in POSE['flat_posture'] if abs(x['palm']['gap_to_block_mm']) <= 1.0]
pitches = sorted(abs(x['solved_mc_pitch_deg']) for x in touching)
cases = [(400, 100), (400, 190), (200, 100), (200, 50)]
out['palm_brace'] = dict(
    note='flat posture: the palm line touches the crest arc, so the contact slope equals the palm pitch; heel on the slope: 45 degrees',
    postures_with_palm_within_1mm=len(touching), of=len(POSE['flat_posture']),
    palm_pitch_deg_min_median_max=[r(pitches[0]), r(pitches[len(pitches) // 2]), r(pitches[-1])],
    friction_needed={f'push {p} N, down {d} N': dict(
        crest_at_min_pitch=r(mu_needed(pitches[0], p, d)), crest_at_max_pitch=r(mu_needed(pitches[-1], p, d)),
        slope_45deg=r(mu_needed(45.0, p, d))) for p, d in cases},
    down_force_needed_for_400N_push={f'mu {mu}': dict(
        crest_at_max_pitch_N=r(400 * (math.cos(math.radians(pitches[-1])) - mu * math.sin(math.radians(pitches[-1])))
                               / (math.sin(math.radians(pitches[-1])) + mu * math.cos(math.radians(pitches[-1]))), 0),
        slope_45deg_N=r(400 * (1 - mu) / (1 + mu), 0)) for mu in (0.3, 0.5, 0.8)})

# ---------------------------------------------------------------- 2 contact pressure estimates
hands = POSE['hands']
crest_r = GEO['palm_section_x0']['fillets'][0]['fitted_radius_mm']
slope_len = GEO['layer_steps']['palm_slope_45deg']['planar_length_mm']
tf = POSE['geometry']['thumb_contact_face']
flat_h = tf['z_mm'][1] - tf['z_mm'][0]
ip_breadth = dict(p5m=22.0, p50m=24.0, p95m=26.0)            # DESIGN_BRIEF.md B1, thumb IP breadth
press = dict(
    crest=dict(assumption='line contact across the hand breadth; band width along the palm 4 mm (wrapped on the 2 mm arc) to 8 mm (soft tissue spread)',
               crest_radius_mm=crest_r,
               kPa={pc: {f'{n} N on {w} mm band': r(n / (hands[pc]['HB'] * w) * 1000, 0) for n in (200, 400) for w in (4, 8)}
                    for pc in ('p5m', 'p50m', 'p95m')}),
    slope=dict(assumption='heel on the slope: full planar slope length times 0.8 of the hand breadth', slope_length_mm=slope_len,
               kPa={pc: {f'{n} N': r(n / (0.8 * hands[pc]['HB'] * slope_len) * 1000, 0) for n in (200, 400)} for pc in ('p5m', 'p50m', 'p95m')}),
    thumb_wall=dict(assumption='pad bears on the flat only: flat height times thumb IP breadth', flat_height_mm=flat_h,
                    area_cm2={pc: r(flat_h * b / 100) for pc, b in ip_breadth.items()},
                    kPa_at_110N={pc: r(110 / (flat_h * b) * 1000, 0) for pc, b in ip_breadth.items()},
                    brief_minimum_area_cm2=5.0))
out['contact_pressure_estimates'] = press

# ---------------------------------------------------------------- 3 grip lock against a pull that points upward
pivot_y = (PAR['hook_local_y0_mm'] + PAR['hook_local_y1_mm']) / 2          # build.py line 400
face_y = -PAR['crimp_depth_mm'] / 2
arm_u = face_y - pivot_y                                                   # upward force lever about the hook
teeth_y, teeth_h = PAR['index_teeth_local_y_mm'], PAR['index_tooth_heights_mm']
rib_top = PAR['index_rib_top_z_mm']
z_t = sum(h * (rib_top - h / 2) for h in teeth_h) / sum(teeth_h)           # bearing height, weighted by tooth depth
arm_t = sum(h * (y - pivot_y) for y, h in zip(teeth_y, teeth_h)) / sum(teeth_h)
ff = GEO['crimp_section_x0']['finger_face_flat_z_mm']
pads = sorted(POSE['geometry']['deck_z_mm'] + x['solved_pad_z_mm'] for x in POSE['flat_posture'])
release_deg = 6.711                                                        # checks.json release_geometry
rows = {}
for label, zf in (('middle of the flat face', (ff[0] + ff[1]) / 2), ('lowest solved pad centre', pads[0]),
                  ('top of the flat face', ff[1]), ('crimp top', GEO['crimp_section_x0']['top_z_mm'])):
    rows[label] = dict(force_height_z_mm=r(zf), **{
        f'tooth friction {mu}': dict(up_over_pull_ratio=r(((zf - z_t) + mu * arm_t) / arm_u, 3),
                                     pull_angle_above_level_deg=r(math.degrees(math.atan(((zf - z_t) + mu * arm_t) / arm_u)), 1))
        for mu in (0.0, 0.25)})
term = PAR['hold_terminal_face_local_y_mm']
wall = PAR['palm_front_y_mm']
out['grip_release_under_upward_pull'] = dict(
    model='moments about the tail hook: the upward part of the finger force lifts the front, the pull couple (finger force above, tooth reaction below) '
          'and tooth friction hold it down; the front lifts when up/pull exceeds the ratio',
    hook_pivot_local_y_mm=pivot_y, finger_face_local_y_mm=face_y, upward_force_lever_mm=arm_u,
    tooth_bearing_height_z_mm=r(z_t, 3), tooth_friction_lever_mm=r(arm_t, 3), solved_pad_centre_z_mm_min_max=[r(pads[0]), r(pads[-1])],
    threshold=rows,
    lift_at_the_bar_to_clear_both_teeth_mm=r(arm_u * math.tan(math.radians(release_deg))),
    lift_at_the_front_edge_mm=r((term - pivot_y) * math.tan(math.radians(release_deg))),
    after_release_with_the_sled_centred={str(int(hc)): dict(
        slide_to_the_palm_wall_mm=r(wall - (hc + term), 3),
        tail_hook_fully_off_the_rails_after_mm=r(PAR['dovetail_end_y_mm'] - PAR['hook_local_y0_mm'] - hc, 1),
        loose_before_the_wall=bool(PAR['dovetail_end_y_mm'] - PAR['hook_local_y0_mm'] < wall - term))
        for hc in PAR['hold_positions_mm']},
    bounding_pull_directions_deg=dict(
        note='not measured: directions from the lowest solved pad centre to two possible anchors of the hand',
        toward_the_palm_crest_at_start={str(int(hc)): r(math.degrees(math.atan(
            (GEO['palm_section_x0']['crest_top_z_mm'] - pads[0]) / (GEO['palm_section_x0']['crest_top_y_mm'] - (hc + face_y)))), 1)
            for hc in PAR['hold_positions_mm']},
        toward_the_palm_crest_at_the_stop=r(math.degrees(math.atan(
            (GEO['palm_section_x0']['crest_top_z_mm'] - pads[0]) / (GEO['palm_section_x0']['crest_top_y_mm'] - (wall - PAR['crimp_depth_mm'])))), 1),
        toward_a_wrist_30_to_60_above_the_crest_and_120_behind_the_face=[
            r(math.degrees(math.atan((GEO['palm_section_x0']['crest_top_z_mm'] + h - pads[0]) / 120.0)), 1) for h in (30, 60)]))

# ---------------------------------------------------------------- 4 lifting an end, and the seam when the sled has left
mass = {p: G.load(V18, p) for p in G.PARTS}
vol = {p: abs(float(t.volume)) / 1000 * G.PETG_G_CM3 / 1000 for p, t in mass.items()}     # kg, solid
cy = {p: float(t.center_mass[1]) for p, t in mass.items()}
end_y = GEO['palm_section_x0']['rear_face_y_mm']
crest_y, crest_z = GEO['palm_section_x0']['crest_top_y_mm'], GEO['palm_section_x0']['crest_top_z_mm']
travel90 = GEO['closing_gap']['settings'][0]['win_travel_mm']
moving = ('low_captured_sled', 'adjustable_crimp_a', 'adjustable_crimp_b')
# B has won at reach 90: sled and both grips have moved +travel90
w_b = (vol['compact_frame_b'] + sum(vol[p] for p in moving)) * G_N
m_b = (vol['compact_frame_b'] * (end_y - cy['compact_frame_b']) + sum(vol[p] * (end_y - (cy[p] + travel90)) for p in moving)) * G_N
w_all = sum(vol.values()) * G_N
m_all = sum(vol[p] * (end_y - cy[p]) for p in vol) * G_N                    # sled centred
yf_stop = wall - PAR['crimp_depth_mm']
yf_start = {int(hc): hc + face_y for hc in PAR['hold_positions_mm']}


def lift(weight, com_y, y_lo, y_hi, y_up, downs=()):
    """Smallest upward force at y_up that the table can no longer balance, for a body lying flat from y_lo to y_hi.
    Vertical forces only: the weight at com_y and palm down-forces given as (y, newtons). One end starts to rise
    when the moments about the other end's bottom edge no longer balance."""
    res = {'carried_off_the_table_N': r(weight + sum(d for _, d in downs))}
    for name, piv in (('high_Y_end_rises_pivot_on_the_low_Y_edge_N', y_lo), ('low_Y_end_rises_pivot_on_the_high_Y_edge_N', y_hi)):
        res[name] = r((weight * abs(com_y - piv) + sum(d * abs(y - piv) for y, d in downs)) / abs(y_up - piv))
    res['first_to_happen_N'] = min(res.values())
    return res


com_b = end_y - m_b / w_b
com_all = end_y - m_all / w_all
out['lifting_an_end'] = dict(
    model='vertical forces only, body lying flat on the table: an upward finger force at the crimp far face against the solid weight and '
          'any palm down-force on a crest. Player B is at +Y, so the high-Y end is the wrist end of B. The horizontal squeeze forces of two '
          'players squeezing equally cancel and are left out; one hand squeezing alone adds a couple of its push times the lever below.',
    corrected='an earlier version counted the palm push as an outside force without the finger pull that opposes it, and looked at one pivot only',
    one_hand_squeeze_couple_lever_mm=[r(crest_z - pads[-1]), r(crest_z - pads[0])],
    palm_down_force_acts_at_y_mm=r(crest_y, 3),
    solid_weight_N=dict(half_b_with_sled_and_grips=r(w_b), whole_device=r(w_all)),
    centre_of_mass_y_mm={p: r(v) for p, v in cy.items()} | dict(half_b_with_sled_and_grips_at_the_reach_90_stop=r(com_b), whole_device=r(com_all)),
    winner_half_b_alone_at_the_reach_90_stop=dict(
        note='sled and both grips lie in half B (0.21 mm of sled left in half A); half B lies from Y 0 to 133; fingers on the bar at the stop',
        finger_face_y_mm=r(yf_stop, 3),
        palm_off=lift(w_b, com_b, 0.0, end_y, yf_stop),
        palm_pressing_50_N=lift(w_b, com_b, 0.0, end_y, yf_stop, [(crest_y, 50.0)]),
        palm_pressing_100_N=lift(w_b, com_b, 0.0, end_y, yf_stop, [(crest_y, 100.0)])),
    whole_device_sled_centred_player_b_pulls_up={str(hc): dict(
        finger_face_y_mm=r(y, 3),
        no_palm_on_it=lift(w_all, com_all, -end_y, end_y, y),
        only_player_b_palm_pressing_100_N=lift(w_all, com_all, -end_y, end_y, y, [(crest_y, 100.0)]),
        both_palms_pressing_100_N=lift(w_all, com_all, -end_y, end_y, y, [(crest_y, 100.0), (-crest_y, 100.0)]),
        both_palms_pressing_190_N=lift(w_all, com_all, -end_y, end_y, y, [(crest_y, 190.0), (-crest_y, 190.0)]))
        for hc, y in yf_start.items()})
play = (PAR['guide_lip_bottom_z_mm'] - PAR['sled_base_top_z_mm']) + (PAR['sled_bottom_z_mm'] - PAR['floor_thickness_mm'])
out['seam_when_the_sled_has_left'] = dict(
    vertical_play_of_the_sled_in_the_channel_mm=r(play),
    cases=[dict(case=c['case'], sled_left_in_the_losing_half_mm=c['sled_length_left_in_half_a_mm'],
                free_hinge_angle_deg=(r(math.degrees(math.atan(play / c['sled_length_left_in_half_a_mm'])), 1)
                                      if c['sled_length_left_in_half_a_mm'] > 0 else 90.0),
                blocking_volume_mm3=c['half_a_lifted_2mm_overlap_with_sled_mm3'])
           for c in GEO['seam_lock']['cases']],
    seam_tooth_height_mm=PAR['seam_boss_top_z_mm'])

# ---------------------------------------------------------------- 5 sliding on the table, and the hit at the stop
w = GEO['mass']['whole_device_weight_N']
out['sliding_on_the_table'] = dict(
    underside='flat PETG, no feet, no pad, no recess (measure_geometry.py underside)',
    assumed_friction_coefficients=[0.2, 0.3, 0.4],
    arm_pull_that_slides_it_N={f'no palm pressing down, mu {mu}': r(mu * w) for mu in (0.2, 0.3, 0.4)} | {
        f'both palms pressing {d} N each, mu {mu}': r(mu * (w + 2 * d), 0) for d in (100, 190) for mu in (0.2, 0.4)},
    brief='DESIGN_BRIEF.md line 266: rubber feet alone slip at about 72 N; line 297 (F11): the frame is clamped to the table')
m_sled = GEO['mass']['moving_sled_and_two_grips_g'] / 1000
out['hit_at_the_stop'] = dict(
    note='energy the unopposed finger force puts into the sled and hand before the stop: force times remaining travel. Assumed forces.',
    moving_mass_solid_kg=m_sled,
    energy_J={f'{f} N over {d} mm': r(f * d / 1000) for f in (50, 100, 200) for d in (15, 30, r(travel90, 1))},
    sled_speed_if_all_of_it_went_into_the_sled_m_s={f'{f} N over {d} mm': r(math.sqrt(2 * f * d / 1000 / m_sled), 1)
                                                     for f in (50, 100) for d in (15, 30)},
    stop='flat PETG on flat PETG, %.1f mm2, no bumper; backup stop 0.5 mm behind' % GEO['closing_gap']['contact_area_mm2'])

with open(os.path.join(HERE, 'use_loads.json'), 'w', encoding='utf-8') as fh:
    json.dump(out, fh, indent=1)
for k, v in out.items():
    print('==', k)
    for kk, vv in v.items():
        print('  ', kk, ':', json.dumps(vv))
print('wrote', os.path.join(HERE, 'use_loads.json'))
