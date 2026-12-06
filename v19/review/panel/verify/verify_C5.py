"""verify_C5: consequence checks for clusters K-22, K-24, K-25 and K-05 of Crimp Battle v18.

Usage (PowerShell, from the worktree root):
  python -B v19\\review\\panel\\verify\\verify_C5.py <v18 folder> <as_printed_fit folder> <BBL profile folder> <output folder>

  <v18 folder>             C:\\Users\\rober\\Documents\\3D Designs\\Crimp Battle\\v18   (read only)
  <as_printed_fit folder>  v19\\review\\as_printed_fit   (review F's model; imported, never written)
  <BBL profile folder>     C:\\Program Files\\Bambu Studio\\resources\\profiles\\BBL   (read only)
  <output folder>          v19\\review\\panel\\work\\verify_C5   (the only place this script writes)

Part 1  reads the installed Bambu Studio presets that decide as-printed size (read, not measured).
Part 2  is arithmetic on v18's CAD numbers (every value is "calculated").
Part 3  is the one measurement: review F's as-printed model, unchanged, with the residual first-layer
        foot and the wall growth varied, to see where its "no free tilt" result for K-22 flips.
"""
import sys

sys.dont_write_bytecode = True   # nothing may be written into the review folder

import json
import math
import re
import time
from pathlib import Path

import numpy as np

V18 = Path(sys.argv[1])
FDIR = Path(sys.argv[2])
PROFILES = Path(sys.argv[3])
OUT = Path(sys.argv[4])
OUT.mkdir(parents=True, exist_ok=True)
result = {}


# ----------------------------------------------------------------------------------------------
# Part 1: installed presets
# ----------------------------------------------------------------------------------------------
def flatten(name, sub):
    choices = list((PROFILES / sub).rglob(name + '.json'))
    assert len(choices) == 1, (name, choices)
    cur = json.loads(choices[0].read_text(encoding='utf-8'))
    out = flatten(cur['inherits'], sub) if cur.get('inherits') else {}
    out.update(cur)
    out.pop('inherits', None)
    return out


def presets():
    rows = {'bundle_version': json.loads((PROFILES.parent / 'BBL.json').read_text(encoding='utf-8')).get('version')}
    pk = ['elefant_foot_compensation', 'xy_hole_compensation', 'xy_contour_compensation', 'outer_wall_line_width',
          'inner_wall_line_width', 'initial_layer_line_width', 'initial_layer_print_height', 'wall_generator',
          'wall_infill_order', 'support_top_z_distance', 'enable_support']
    for name in ('0.20mm Standard @BBL A1', '0.20mm Standard @BBL X1C', '0.20mm Strength @BBL A1',
                 '0.20mm Strength @BBL X1C'):
        c = flatten(name, 'process')
        rows[name] = {k: c.get(k) for k in pk}
        rows[name]['compatible_printers'] = c.get('compatible_printers')
    fk = ['filament_flow_ratio', 'filament_shrink', 'textured_plate_temp', 'textured_plate_temp_initial_layer',
          'temperature_vitrification', 'nozzle_temperature', 'close_fan_the_first_x_layers', 'overhang_fan_speed']
    for name in ('Generic PETG @BBL A1', 'Generic PETG'):
        c = flatten(name, 'filament')
        rows[name] = {k: c.get(k) for k in fk}
    for name in ('Bambu Lab A1 0.4 nozzle', 'Bambu Lab P1S 0.4 nozzle', 'Bambu Lab X1 Carbon 0.4 nozzle'):
        c = flatten(name, 'machine')
        start = c.get('machine_start_gcode', '')
        tpl = PROFILES / 'machine' / f'{name} template machine_start_gcode.json'
        if tpl.exists():
            t = json.loads(tpl.read_text(encoding='utf-8'))
            start = t.get('machine_start_gcode', start) if isinstance(t, dict) else start
        lines = [ln.strip() for ln in start.replace('\\n', '\n').splitlines()]
        rows[name] = {'default_print_profile': c.get('default_print_profile'),
                      'textured_plate_lines': [ln for ln in lines if re.search(r'Textured PEI|G29\.1', ln)]}
    return rows


# ----------------------------------------------------------------------------------------------
# Part 2: arithmetic
# ----------------------------------------------------------------------------------------------
TAN_FLANK = 2.2 / 3.0            # rail flank and hook lip face: 2.2 mm up over 3.0 mm out (build.py:146, 167)
CAD_HOOK_LIFT = 1.151            # measured by F, C, M, P; build.py:146 gives 1.15
CAD_GROOVE_GAP = 0.301           # groove wall to rail side (build.py:195 against 167)
CAD_WIDE_GAP = 0.501             # sled flange to channel wall; grip channel wall to rib side
PIVOT_TO_HOOK_FRONT = 6.0        # build.py:400 to 404 (hook_local_y -46..-34, pivot at -40)
PIVOT_TO_TOOTH2_REAR = 9.0       # tooth 2 at local y -30, 2 mm wide: rear edge at -31
PIVOT_TO_TAIL_END = 5.0          # base ends at local y -45
LIP_TIP_BELOW_PIVOT = 4.3        # lip tip at z 11.2, pivot at z 15.5
TOOTH2_BOTTOM_BELOW_PIVOT = 1.5  # tooth 2 underside z 14.0
RIB_TOP_BELOW_PIVOT = 0.5        # rib top z 15.0


def bisect(f, lo, hi, n=60):
    for _ in range(n):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return (lo + hi) / 2


def theta_min(sag):
    """Smallest tilt (deg) about v18's pivot that lifts tooth 2's rear lower edge over the rib top."""
    f = lambda d: PIVOT_TO_TOOTH2_REAR * math.sin(math.radians(d)) - (TOOTH2_BOTTOM_BELOW_PIVOT + sag) * math.cos(
        math.radians(d)) + RIB_TOP_BELOW_PIVOT
    return bisect(f, 0.0, 20.0)


def hook_lift_used(deg):
    t = math.radians(deg)
    return PIVOT_TO_HOOK_FRONT * math.sin(t) + LIP_TIP_BELOW_PIVOT * (1 - math.cos(t))


def theta_max(lift):
    return bisect(lambda d: hook_lift_used(d) - lift, 0.0, 30.0)


def slab_hook_lift(g, e, ef_layers):
    """Hook lift in a square-slab layer model (review F's asprinted.py), by hand.

    Rail flank layers have mid planes at z 10.9, 11.1 .. 12.9; hook lip layers at 11.3, 11.5, 11.7, 11.9.
    A lip slab and a flank slab overlap in X when (Zr - Zg) > 1.15 - TAN_FLANK * (growth on both faces);
    they then meet after a lift of (Zr - Zg) - 0.2 (two half layers)."""
    best = None
    for j in range(4):
        zg = 11.3 + 0.2 * j
        off = 2 * g + (e if j < ef_layers else 0.0)
        for i in range(11):
            zr = 10.9 + 0.2 * i
            if zr - zg > 1.15 - TAN_FLANK * off + 1e-9:
                t = zr - zg - 0.2
                best = t if best is None or t < best else best
                break
    return None if best is None else round(best, 3)


def squish_for_foot(raw, n_lines, w=0.5, h=0.2):
    """First-layer gap error (mm too low) that pushes `raw` mm of plastic past the commanded edge,
    if the excess of `n_lines` neighbouring first-layer lines ends up at the free edge."""
    spacing = w - h * (1 - math.pi / 4)
    return raw * h / (n_lines * spacing + raw)


def arithmetic():
    r = {}
    r['tilt_window_threshold'] = [
        dict(sag_under_tooth2_mm=s, theta_min_deg=round(theta_min(s), 2),
             hook_lift_needed_mm=round(hook_lift_used(theta_min(s)), 3),
             roof_gap_needed_at_tail_mm=round((PIVOT_TO_TAIL_END + 0.1) * math.sin(math.radians(theta_min(s))), 3))
        for s in (0.0, 0.1, 0.2, 0.3, 0.4)]
    r['theta_max_deg_for_hook_lift'] = {str(h): round(theta_max(h), 2) for h in (1.151, 1.001, 0.9, 0.801, 0.7, 0.601)}
    r['slab_model_hook_lift_reproduces_F'] = dict(
        sliced=slab_hook_lift(0.0, 0.0, 0), nominal=slab_hook_lift(0.10, 0.20, 1), worst=slab_hook_lift(0.15, 0.30, 2),
        nominal_no_foot=slab_hook_lift(0.10, 0.0, 0), worst_no_foot=slab_hook_lift(0.15, 0.0, 0),
        F_reported=dict(sliced=1.001, nominal=0.801, worst=0.601, nominal_no_foot=1.001, worst_no_foot=0.801),
        step_positions_in_2g_plus_e_mm=[round(v / TAN_FLANK, 4) for v in (0.15, 0.35, 0.55)])
    cont = {}
    for tag, g, e, droop in (('good', 0.05, 0.0, 0.05), ('typical_P1S_X1C', 0.075, 0.05, 0.10),
                             ('typical_A1', 0.075, 0.10, 0.10), ('pessimistic_A1', 0.10, 0.15, 0.15),
                             ('F_nominal_no_droop', 0.10, 0.20, 0.0), ('F_worst_no_droop', 0.15, 0.30, 0.0),
                             ('F_worst_with_droop', 0.15, 0.30, 0.20)):
        lift = CAD_HOOK_LIFT - 0.10 - TAN_FLANK * (2 * g + e) - droop
        cont[tag] = dict(g=g, e=e, flank_droop=droop, stair_step_loss=0.10, hook_lift_mm=round(lift, 3),
                         sag_that_closes_the_window_mm=round((lift - 0.689) / 0.70, 3))
    r['continuous_hook_lift'] = cont
    gaps = []
    for g in (0.05, 0.075, 0.10, 0.125, 0.15):
        for e in (0.0, 0.05, 0.10, 0.15, 0.20, 0.30):
            gaps.append(dict(g=g, e=e, groove_flat_mm=round(CAD_GROOVE_GAP - 2 * g, 3),
                             groove_tilted_first_layer_mm=round(CAD_GROOVE_GAP - 2 * g - e, 3),
                             flange_or_rib_first_layer_mm=round(CAD_WIDE_GAP - 2 * g - e, 3),
                             seam_standoff_above_first_layer_mm=round(2 * g, 3),
                             seam_standoff_first_layer_mm=round(2 * (g + e), 3),
                             flank_closing_from_the_feet_mm=round(0.4472 * 2 * e, 3),
                             hook_lift_lost_to_the_foot_mm=round(TAN_FLANK * e, 3)))
    r['gaps_by_g_and_e'] = gaps
    foot = {}
    for tag, raw in (('vendor_A1_0.075', 0.075), ('vendor_X1C_P1S_0.15', 0.15), ('print_review_low_0.10', 0.10),
                     ('print_review_high_0.20', 0.20), ('F_nominal_on_A1_0.275', 0.275),
                     ('F_nominal_on_X1C_0.35', 0.35), ('F_worst_on_A1_0.375', 0.375), ('F_worst_on_X1C_0.45', 0.45)):
        foot[tag] = {f'gap_low_by_mm_if_{n}_lines_feed_the_edge': round(squish_for_foot(raw, n), 3) for n in (1, 2, 3)}
    r['first_layer_squish_needed_for_a_raw_foot'] = foot
    # K-05
    tooth_h, sin_flank, cos_flank = 19.0, math.sin(math.atan(0.5)), math.cos(math.atan(0.5))
    lean = {}
    for lift in (0.1, 0.2, 0.3, 0.5):
        lean[str(lift)] = dict(
            uniform_bow_over_66_5mm=round(sin_flank * 2 * tooth_h * (2 * lift / 66.5), 3),
            local_curl_over_last_40mm=round(sin_flank * 2 * tooth_h * (2 * lift / 40.0), 3),
            v_gap_at_boss_top_uniform_bow=round(2 * tooth_h * (2 * lift / 66.5), 3))
    r['K05_flank_closing_at_tooth_top_mm_by_seam_end_lift'] = lean
    r['K05_shrink'] = dict(
        spacing_change_at_0_1_percent_mm=round(116 * 0.001, 3), per_tooth_mm=round(116 * 0.001 / 2, 3),
        cad_side_play_each_way_mm=0.104, share_of_side_play_used=round(116 * 0.001 / 2 / 0.104, 2),
        shrink_difference_that_uses_all_of_it_percent=round(2 * 0.104 / 116 * 100, 3),
        side_play_each_way_for_flank_clearance_0_16_mm=round(0.16 / cos_flank, 3),
        shrink_difference_that_uses_that_percent=round(2 * (0.16 / cos_flank) / 116 * 100, 3))
    return r


# ----------------------------------------------------------------------------------------------
# Part 3: review F's as-printed model with the foot and the growth varied (sled and grip B only)
# ----------------------------------------------------------------------------------------------
GRID = [  # (g per face, e residual foot on layer 1, sag under flat undersides); fixed before the run
    (0.10, 0.00, 0.20),   # anchor: review F's "feet removed, nominal" run, which gave 7.75 to 8.75 degrees
    (0.10, 0.05, 0.20),
    (0.10, 0.10, 0.20),
    (0.05, 0.00, 0.20),
    (0.05, 0.05, 0.20),
    (0.05, 0.10, 0.20),
    (0.05, 0.15, 0.20),
    (0.10, 0.05, 0.10),   # same hook lift as row 2, half the tooth sag
]
HP = 55.0     # grip B is exported at hold centre 55
MID = 57.5    # half way between two settings


def classify(piece):
    """Name an overlap piece by where it is (grip B at hold 57.5: tail end y 12.5, tooth 2 y 26.5 to 28.5)."""
    x0, x1 = sorted(abs(v) for v in piece['x'])
    z0, z1 = piece['z']
    y0, y1 = piece['y']
    if x1 <= 15.6:
        return 'channel_roof_on_rib_top_at_the_tail' if y1 < 20.0 else 'tooth_on_rib'
    if z0 >= 15.3:
        return 'groove_roof_on_rail_top'
    if z1 <= 13.3:
        return 'hook_lip_on_rail_flank'
    return 'groove_wall_on_rail_head_side'


def sweep():
    sys.path.insert(0, str(FDIR))
    import asprinted as ap                                   # review F's model, unchanged
    from fitlib import VTOL, crop, overlap_info, probe, tilt_about_hook, vol

    def build(name, g, e, sag):
        m = ap.load_stl(V18 / 'print' / f'{name}.stl')
        off = ap.print_to_assembly_offset(V18, name)
        pm, _ = ap.as_printed(m, g=g, ef=e, ef_layers=1 if e > 0 else 0, sag=sag)
        return pm.translate(off)

    rows = []
    for g, e, sag in GRID:
        t0 = time.monotonic()
        S = build('low_captured_sled', g, e, sag)
        G = build('adjustable_crimp_b', g, e, sag)
        Sh = crop(S, y=(-6, 60))
        row = dict(g=g, e=e, sag=sag, two_g_plus_e=round(2 * g + e, 3))
        # The same probes as review F's interface_checks.grip_checks (lines 128 and 139 to 147).
        fx = crop(Sh, x=(20, 38), z=(12.9, 15.8))
        row['groove_inner_wall_to_rail_side'] = probe(crop(G, x=(18, 22.9), y=(12, 52), z=(13.2, 15.4)), fx, (1, 0, 0))
        row['groove_outer_wall_to_rail_side'] = probe(crop(G, x=(35.1, 39.5), y=(12, 52), z=(13.2, 15.4)), fx, (-1, 0, 0))
        row['hook_lip_lift_before_catch'] = probe(crop(G, x=(20, 38), y=(HP - 46.5, HP - 33.6), z=(11.0, 12.05)),
                                                  crop(Sh, x=(20, 38), z=(10.5, 13.4)), (0, 0, 1), limit=2.5)
        row['groove_roof_to_rail_top'] = probe(crop(G, x=(23, 35), y=(14, 50), z=(15.9, 17.2)),
                                               crop(Sh, x=(21, 37), z=(13.0, 15.9)), (0, 0, -1))
        row['channel_roof_to_rib_top'] = probe(crop(G, x=(-14, 14), y=(HP - 17, HP - 2), z=(15.3, 16.6)),
                                               crop(Sh, x=(-16, 16), z=(13.0, 15.3)), (0, 0, -1))
        rib = crop(Sh, x=(-16, 16), z=(10.5, 15.5))
        row['tooth2_bottom_to_notch_floor'] = probe(
            crop(G, x=(-14.5, 14.5), y=(HP - 30.5, HP - 29.5), z=(12.0, 15.9)), rib, (0, 0, -1))
        row['slab_hook_lift_predicted'] = slab_hook_lift(g, e, 1 if e > 0 else 0)

        def at(hp):
            return G.translate([0, hp - HP, 0])

        # Review F's path_checks 5a: free tilt angles about v18's pivot, half way between settings.
        angles = [round(float(v), 2) for v in np.arange(0.0, 12.01, 0.25)]
        free = [a for a in angles if vol(tilt_about_hook(at(MID), MID, a), Sh) <= VTOL]
        row['free_tilt_deg_v18_pivot'] = [min(free), max(free)] if free else None
        row['free_count'] = len(free)
        # Review F's path_checks 5b: pivot free to ride up or down.
        grid = {}
        for dz in [round(float(v), 2) for v in np.arange(-0.6, 1.01, 0.2)]:
            ok = [a for a in [round(float(v), 2) for v in np.arange(3.0, 12.01, 0.5)]
                  if vol(tilt_about_hook(at(MID), MID, a, dz=dz), Sh) <= VTOL]
            grid[str(dz)] = [min(ok), max(ok)] if ok else None
        row['free_tilt_deg_by_pivot_height'] = grid
        row['any_free_pose_pivot_free'] = any(v is not None for v in grid.values())
        for a in (6.711, 7.75, 8.25):
            info = overlap_info(tilt_about_hook(at(MID), MID, a), Sh, top=8)
            kinds = {}
            for p in info['pieces']:
                k = classify(p)
                kinds[k] = round(kinds.get(k, 0.0) + p['volume_mm3'], 4)
            row[f'overlap_at_{a}_deg'] = dict(volume_mm3=info['volume_mm3'], by_kind=kinds, pieces=info['pieces'])
        row['theta_min_by_hand_deg'] = round(theta_min(sag), 2)
        row['theta_max_by_hand_from_measured_hook_lift_deg'] = (
            round(theta_max(row['hook_lip_lift_before_catch']), 2) if row['hook_lip_lift_before_catch'] else None)
        row['seconds'] = round(time.monotonic() - t0, 1)
        rows.append(row)
        print(json.dumps({k: v for k, v in row.items() if not k.startswith('overlap_at') and k != 'free_tilt_deg_by_pivot_height'}),
              flush=True)
        for a in (6.711, 7.75, 8.25):
            o = row[f'overlap_at_{a}_deg']
            print(f'    at {a} deg: {o["volume_mm3"]} mm3 {o["by_kind"]}', flush=True)
        print('    pivot free:', {k: v for k, v in grid.items() if v}, flush=True)
    return rows


if __name__ == '__main__':
    result['presets'] = presets()
    print('== Part 1: presets')
    print(json.dumps(result['presets'], indent=1))
    result['calculated'] = arithmetic()
    print('== Part 2: calculated')
    print(json.dumps({k: v for k, v in result['calculated'].items() if k != 'gaps_by_g_and_e'}, indent=1))
    (OUT / 'verify_C5_results.json').write_text(json.dumps(result, indent=1), encoding='utf-8')
    print('== Part 3: review F model, foot and growth varied (measured)', flush=True)
    result['measured_K22_sweep'] = sweep()
    (OUT / 'verify_C5_results.json').write_text(json.dumps(result, indent=1), encoding='utf-8')
    print('written', OUT / 'verify_C5_results.json')
