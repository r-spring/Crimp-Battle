"""Re-run v18's assembly, disassembly and grip-adjustment paths with the as-printed parts.

Paths (v18 model.json assembly_order and adjustment_instructions, build.py lines 440 to 460):
  1. slide the bare sled into one half and park it against that half's backup stop;
  2. lower the other half straight down until the seam teeth mesh (and the reverse: lift it off);
  3. slide the sled back to the centre and through its whole travel;
  4. lower each grip in at the palm end, slide it inward onto the rails, tilt it over the rib,
     slide it to each setting and let it drop;
  5. tilt, slide and drop between the four settings.
Every step is swept in small increments. For each step the worst overlap and where it is are kept.

Usage: python path_checks.py [v18 folder] [output folder] [scenario ...]
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

import asprinted as ap
from fitlib import VTOL, crop, overlap_info, tilt_about_hook, union, vol
from interface_checks import seam_checks, sled_checks

SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ap.V18
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent
WANT = sys.argv[3:] or ['cad', *ap.SCENARIOS]
RELEASE_DEG = 6.711          # v18 checks.json release_geometry.release_tilt_deg
SETTINGS = (50, 55, 60, 65)  # hold centres for the 90, 85, 80 and 75 mm reaches


def sweep(label, poses, moving_at, fixed, keep=None):
    """Overlap along a path. `poses` is a list of numbers, `moving_at(p)` the moved part."""
    worst, worst_p, first = 0.0, None, None
    profile = []
    for p in poses:
        v = vol(moving_at(p), fixed)
        profile.append((round(float(p), 3), round(v, 4)))
        if v > VTOL and first is None:
            first = float(p)
        if v > worst:
            worst, worst_p = v, float(p)
    out = dict(path=label, samples=len(profile), worst_overlap_mm3=round(worst, 4), worst_at=worst_p,
               first_contact_at=first, clear=worst <= VTOL)
    if worst > VTOL:
        out['where_at_worst'] = overlap_info(moving_at(worst_p), fixed)
    if keep:
        out['profile'] = [row for row in profile if row[0] in keep]
    return out


def frame_closing(A, B, S, seam, sled):
    """Sled parked in one half, the other half lowered straight down. Both directions."""
    r = {}
    An, Bn = crop(A, y=(-25, 9)), crop(B, y=(-2, 25))
    park = sled['park_travel'] - 0.005           # just short of contact with the stop
    heights = [round(float(d), 2) for d in np.arange(0.0, 20.01, 0.1)] + [25.0, 30.0, 40.0]
    heights = heights[::-1]                      # lowering: start high
    held = seam['halves_held_apart_by_butt_faces_mm']
    held_body = seam['halves_held_apart_if_feet_are_relieved_mm']
    # Sled parked in A, B lowered. The sled only matters near its inner end.
    S_in_A = crop(S.translate([0, -park, 0]), y=(-12, 6))
    S_in_B = crop(S.translate([0, park, 0]), y=(-6, 12))
    cases = [('straight_down_at_cad_position', 0.0)]
    if held > 0:
        cases.append(('halves_held_apart_by_butt_faces', held))
    if held_body > 0 and held_body != held:
        # The feet are still on the parts here; this is the pose where the faces above the feet touch.
        cases.append(('pressed_until_faces_above_the_feet_touch', held_body))
    for tag, dy in cases:
        r[f'B_lowered_onto_A__teeth_and_butt_faces__{tag}'] = sweep(
            'B down onto A', heights, lambda d, dy=dy: Bn.translate([0, dy, d]), An)
        r[f'B_lowered_past_sled_parked_in_A__{tag}'] = sweep(
            'B down past the parked sled', heights, lambda d, dy=dy: Bn.translate([0, dy, d]), S_in_A)
        r[f'A_lowered_onto_B__teeth_and_butt_faces__{tag}'] = sweep(
            'A down onto B', heights, lambda d, dy=dy: An.translate([0, -dy, d]), Bn)
        r[f'A_lowered_past_sled_parked_in_B__{tag}'] = sweep(
            'A down past the parked sled', heights, lambda d, dy=dy: An.translate([0, -dy, d]), S_in_B)
    r['note'] = ('Taking the halves apart is the same set of poses in the opposite order, so the same '
                 'overlaps apply to lifting a half off.')
    return r


def sled_paths(A, B, S, sled):
    r = {}
    park = round(sled['park_travel'] - 0.005, 3)  # just short of contact with the stop
    Ac = crop(A, x=(-60, 60), z=(0, 20))
    Bc = crop(B, x=(-60, 60), z=(0, 20))
    # 1. Bare sled pushed into half A from the open seam end, to the backup stop.
    start = 112.0 - 55.0                          # sled just outside half A
    poses = [round(float(v), 2) for v in np.arange(start, -park, -1.0)] + [-park]
    r['sled_slides_into_half_A_from_the_seam_end'] = sweep(
        'sled into A', poses, lambda yc: S.translate([0, yc, 0]), Ac, keep=(start, 40.0, 20.0, 0.0, -20.0, -40.0, -park))
    # 3. Frame closed (halves at their CAD positions): sled from park to centre and on to the far stop.
    F = union([Ac, Bc])
    poses = [-park] + [round(float(v), 2) for v in np.arange(-54.5, 54.51, 0.5)] + [park]
    r['sled_slides_through_the_closed_frame'] = sweep(
        'sled park to park', poses, lambda yc: S.translate([0, yc, 0]), F, keep=(-park, -40.0, -20.0, 0.0, 20.0, 40.0, park))
    return r


def grip_paths(G0, S, B):
    """Grip B. G0 is the grip as exported, at hold centre 55."""
    r = {}
    Sh = crop(S, y=(-6, 60))
    Bc = crop(B, x=(-60, 60), y=(0, 125))
    fixed = union([Sh, Bc])

    def at(hp):
        return G0.translate([0, hp - 55.0, 0])

    # 4a. Lowered in at the palm end (hold centre 101, build.py line 408), frame closed, sled centred.
    r['grip_lowered_in_at_palm_end'] = sweep('grip down at hold 101', [float(v) for v in np.arange(40.0, -0.01, -1.0)],
                                             lambda d: at(101.0).translate([0, 0, d]), fixed)
    # 4b. Slid inward flat until the far tooth reaches the rib end (hold 86), then tilted.
    r['grip_slides_in_flat_101_to_86'] = sweep('grip flat', [float(v) for v in np.arange(101.0, 85.99, -0.5)],
                                               at, fixed)
    r['grip_slides_in_tilted_86_to_50'] = sweep(
        'grip tilted at the v18 release angle', [float(v) for v in np.arange(86.0, 49.99, -0.25)],
        lambda hp: tilt_about_hook(at(hp), hp, RELEASE_DEG), fixed)
    # 5a. Release: tilt about v18's own pivot with the teeth over a notch wall (half way between
    # settings), which is where the teeth have to be clear for the grip to slide.
    angles = [round(float(v), 2) for v in np.arange(0.0, 12.01, 0.25)]
    for mid in (52.5, 57.5, 62.5):
        free = [a for a in angles if vol(tilt_about_hook(at(mid), mid, a), Sh) <= VTOL]
        v_design = overlap_info(tilt_about_hook(at(mid), mid, RELEASE_DEG), Sh)
        r[f'release_window_between_settings_hold_{mid}'] = dict(
            free_angles_deg=[min(free), max(free)] if free else None, free_count=len(free),
            at_v18_release_angle=v_design)
    # 5b. The same with the pivot free to ride up or down: is there any pose that frees the grip?
    grid = {}
    for dz in [round(float(v), 2) for v in np.arange(-0.6, 1.01, 0.2)]:
        row = [a for a in [round(float(v), 2) for v in np.arange(3.0, 12.01, 0.5)]
               if vol(tilt_about_hook(at(57.5), 57.5, a, dz=dz), Sh) <= VTOL]
        grid[str(dz)] = [min(row), max(row)] if row else None
    r['release_window_pivot_height_free_hold_57.5'] = grid
    # 5c. Tilting up out of each setting and dropping into it: v18's pivot, grip free to shift along
    # the rails within its tooth backlash. Reported per angle: the smallest overlap over the shifts.
    shifts = (0.0, -0.05, 0.05, -0.1, 0.1, -0.2, 0.2)
    lift_angles = [round(float(v), 2) for v in np.arange(0.0, RELEASE_DEG + 0.3, 0.5)] + [RELEASE_DEG]
    for hp in SETTINGS:
        rows, worst = [], (0.0, None, None)
        for a in lift_angles:
            best = None
            for dy in shifts:
                v = vol(tilt_about_hook(at(hp + dy), hp + dy, a), Sh)
                if best is None or v < best[0]:
                    best = (v, dy)
                if v <= VTOL:
                    break
            rows.append((a, round(best[0], 4), best[1]))
            if best[0] > worst[0]:
                worst = (best[0], a, best[1])
        out = dict(per_angle_deg_overlap_mm3_shift_mm=rows, worst_overlap_mm3=round(worst[0], 4), worst_at_deg=worst[1],
                   clear=worst[0] <= VTOL)
        if worst[0] > VTOL:
            out['where_at_worst'] = overlap_info(tilt_about_hook(at(hp + worst[2]), hp + worst[2], worst[1]), Sh)
        r[f'tilt_up_and_drop_at_hold_{hp}'] = out
    # 5d. Sliding between the settings at v18's release angle.
    r['slide_tilted_between_settings_50_to_65'] = sweep(
        'grip tilted at the v18 release angle', [float(v) for v in np.arange(50.0, 65.01, 0.25)],
        lambda hp: tilt_about_hook(at(hp), hp, RELEASE_DEG), fixed, keep=(50.0, 52.5, 55.0, 57.5, 60.0, 62.5, 65.0))
    return r


def json_order_check(parts):
    """model.json assembly_order puts the grips on the sled BEFORE the frame is closed. Control
    case only: with both grips at the 90 mm reach the loaded sled is pushed into half A until grip
    A's face meets A's palm wall, then B is lowered."""
    A, B, S = parts['compact_frame_a'], parts['compact_frame_b'], parts['low_captured_sled']
    ga = parts['adjustable_crimp_a'].translate([0, 5, 0])      # exported at hold 55; move to hold 50
    gb = parts['adjustable_crimp_b'].translate([0, -5, 0])
    travel = 111.78679656440357 - 57.0                          # win travel at hold 50
    load = union([S, ga, gb]).translate([0, -travel, 0])
    Bn = crop(B, y=(-2, 40))
    heights = [float(v) for v in np.arange(40.0, -0.01, -0.5)]
    out = sweep('B down onto A with the loaded sled in A', heights, lambda d: Bn.translate([0, 0, d]), load)
    out['loaded_sled_reaches_past_seam_plane_mm'] = round(float(load.bounding_box()[4]), 3)
    out['bare_sled_end_past_seam_plane_mm'] = round(float(S.translate([0, -travel, 0]).bounding_box()[4]), 3)
    return out


def run(name, parts):
    t0 = time.monotonic()
    A, B, S = parts['compact_frame_a'], parts['compact_frame_b'], parts['low_captured_sled']
    seam, sled = seam_checks(A, B), sled_checks(A, B, S)
    out = dict(frame_closing=frame_closing(A, B, S, seam, sled), sled=sled_paths(A, B, S, sled),
               grip_b=grip_paths(parts['adjustable_crimp_b'], S, B))
    if name == 'cad':
        out['model_json_order_grips_first'] = json_order_check(parts)
    out['seconds'] = round(time.monotonic() - t0, 1)
    print(f'{name}: {out["seconds"]} s', flush=True)
    return out


def brief(v):
    if isinstance(v, dict) and 'worst_overlap_mm3' in v:
        txt = f"worst {v['worst_overlap_mm3']:.3f} mm3"
        if v.get('worst_at') is not None and v['worst_overlap_mm3'] > VTOL:
            txt += f" at {v['worst_at']}"
        if v.get('first_contact_at') is not None:
            txt += f", first contact at {v['first_contact_at']}"
        w = v.get('where_at_worst', {}).get('pieces') or []
        if w:
            p = w[0]
            txt += f" | biggest piece {p['volume_mm3']} mm3 x{p['x']} y{p['y']} z{p['z']} ({v['where_at_worst'].get('piece_count')} pieces)"
        return txt
    return json.dumps(v)


def main():
    results = {}
    for scen in WANT:
        if scen == 'cad':
            parts = ap.build_cad(SRC)
        else:
            parts, _ = ap.build_all(SRC, scen)
        results[scen] = run(scen, parts)
    target = OUT / 'path_results.json'
    if target.exists():
        old = json.loads(target.read_text(encoding='utf-8'))
        old.update(results)
        results = old
    target.write_text(json.dumps(results, indent=1), encoding='utf-8')
    for scen in results:
        print(f'\n===== {scen}')
        for group, rows in results[scen].items():
            if not isinstance(rows, dict):
                continue
            print(f'  -- {group}')
            if 'worst_overlap_mm3' in rows:
                print('     ', brief(rows))
                continue
            for key, v in rows.items():
                print(f'     {key}: {brief(v)}')


if __name__ == '__main__':
    main()
