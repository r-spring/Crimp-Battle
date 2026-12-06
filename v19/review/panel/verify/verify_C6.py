"""verify_C6: one measurement for cluster K-41 (consequence skeptic).

Question: K-41 says a grip left past the 65 setting "never latches" and slides 17 to 40 mm to the palm
wall. From build.py the short tooth (local Y -30, 1 mm tall) would stand over the last rib notch (Y 45)
at hold centre 75 exactly when the tall tooth (local Y -20, 2 mm tall) has just passed the rib end (Y 54).
If the exported meshes agree, a grip dropped at hold centre 75 sits flat and is held against the pull by
the 1 mm tooth alone: a fifth, unintended detent 10 mm past the last setting.

Measured here, once, on the v18 assembly meshes (read only):
  1. overlap of the grip with the sled, grip flat at its seated height, hold centre scanned 65 to 90;
  2. at the middle of any clear window near 75: free play and bearing area along the pull, both ways,
     with the 65 setting as the reference; whether it rests on the sled (overlap when lowered);
     overlap with the two frame halves (sled centred).

Run:  python verify_C6.py [--assembly <folder with the v18 assembly STLs>]
Writes v19/review/panel/work/verify_C6/seat75.json. Nothing is written into v18.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold, Mesh

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve()
WORKTREE = HERE.parents[4]                       # verify -> panel -> review -> v19 -> worktree root
MAIN = WORKTREE.parents[2]                       # <main>/.entomatical/wt/<card>
AP = argparse.ArgumentParser()
AP.add_argument('--assembly', default=str(MAIN / 'v18' / 'assembly'))
ARGS = AP.parse_args()
ASM = Path(ARGS.assembly)
OUT = WORKTREE / 'v19' / 'review' / 'panel' / 'work' / 'verify_C6'
OUT.mkdir(parents=True, exist_ok=True)

DEFAULT_HP = 55.0                                # build.py:23 hold_defaults b = 55: the exported grip B sits there


def load(name):
    t = trimesh.load_mesh(ASM / (name + '.stl'), process=True)
    m = Manifold(Mesh(np.asarray(t.vertices, dtype=np.float32), np.asarray(t.faces, dtype=np.uint32)))
    assert str(m.status()) == 'Error.NoError' and m.volume() > 0, (name, m.status())
    return m


def ov(a, b):
    return max(0.0, float((a ^ b).volume()))


sled = load('low_captured_sled')
grip = load('adjustable_crimp_b')
frame = load('compact_frame_a') + load('compact_frame_b')


def at(hp, dy=0.0, dz=0.0):
    """Grip B flat, hold centre hp, then moved dy along the pull (+ is toward B's palm wall) and dz up."""
    return grip.translate([0.0, float(hp - DEFAULT_HP + dy), float(dz)])


CLEAR = 0.01                                     # mm3: the build's own threshold for "no interference"
res = {'assembly_folder': str(ASM), 'clear_threshold_mm3': CLEAR}

# 1. flat grip against the sled, hold centre 65 to 90
scan = []
for hp in [65.0, 66.0, 67.0, 68.0, 69.0, 70.0, 71.0, 72.0, 73.0, 74.0] + \
          [round(74.5 + 0.05 * i, 2) for i in range(0, 31)] + \
          [round(76.5 + 0.5 * i, 1) for i in range(0, 28)]:
    scan.append({'hold_centre_mm': hp, 'overlap_with_sled_mm3': round(ov(at(hp), sled), 4)})
res['flat_grip_scan'] = scan
clear = [r['hold_centre_mm'] for r in scan if r['overlap_with_sled_mm3'] < CLEAR]
res['flat_and_clear_hold_centres_mm'] = clear
near75 = [h for h in clear if 74.0 <= h <= 76.4]
res['clear_window_near_75_mm'] = [min(near75), max(near75)] if near75 else None
beyond = [h for h in clear if h > 76.4]
res['clear_from_mm_outward'] = min(beyond) if beyond else None


def play(hp):
    """Free play along the pull and what stops it, for a flat grip at hold centre hp."""
    out = {'hold_centre_mm': hp, 'overlap_seated_mm3': round(ov(at(hp), sled), 4)}
    for name, sign in (('toward_the_palm_wall', 1.0), ('toward_the_centre', -1.0)):
        free = None
        for i in range(1, 81):                   # 0.0125 mm steps to 1.0 mm
            d = 0.0125 * i
            if ov(at(hp, sign * d), sled) > CLEAR:
                free = d
                break
        row = {'free_play_mm': None if free is None else round(free - 0.0125, 4)}
        if free is not None:
            v1 = ov(at(hp, sign * (free + 0.2)), sled)
            v2 = ov(at(hp, sign * (free + 0.4)), sled)
            row['bearing_area_mm2'] = round((v2 - v1) / 0.2, 2)
        out[name] = row
    out['overlap_when_lowered_0p05_mm3'] = round(ov(at(hp, 0.0, -0.05), sled), 4)
    out['overlap_when_lowered_0p30_mm3'] = round(ov(at(hp, 0.0, -0.30), sled), 4)
    out['overlap_with_frame_sled_centred_mm3'] = round(ov(at(hp), frame), 4)
    return out


res['reference_setting_65'] = play(65.0)
if near75:
    mid = round((min(near75) + max(near75)) / 2, 3)
    res['seat_near_75'] = play(mid)
    # the same position with the teeth alone removed from the question: where are they?
    res['seat_near_75']['note'] = ('tall tooth local Y -20 +/-1 is at Y %.3f to %.3f (rib ends at 54); '
                                   'short tooth local Y -30 +/-1 is at Y %.3f to %.3f (last notch 43.75 to 46.25)'
                                   % (mid - 21, mid - 19, mid - 31, mid - 29))
    res['seat_near_75']['tail_hook_on_rails_mm'] = round(min(mid - 34, 54.0) - max(mid - 46, 4.0), 3)
    res['seat_near_75']['reach_mm'] = round(133.0 - (mid - 7.0), 3)
    res['seat_near_75']['win_travel_mm'] = round(111.7868 - (mid + 7.0), 3)

(OUT / 'seat75.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
print('clear flat positions:', clear)
print('window near 75:', res['clear_window_near_75_mm'], ' clear again from:', res['clear_from_mm_outward'])
print('reference 65:', json.dumps(res['reference_setting_65']))
print('seat near 75:', json.dumps(res.get('seat_near_75')))
print('wrote', OUT / 'seat75.json')
