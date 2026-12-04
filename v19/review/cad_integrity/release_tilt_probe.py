"""How far can the grip tilt for release, and how much do its teeth clear the sled at each tilt?

Usage:  python release_tilt_probe.py OUT.json REVISION_FOLDER

build.py certifies the release path at one angle (release_deg, 6.711 degrees in v18) with an "overlap = 0"
test. This probe measures, on the exported assembly STLs:
  - the largest front-up tilt about build.py's pivot (hold centre - 40 mm, z 15.5) at which the grip still
    does not overlap the sled, in 0.1 degree steps: the hard stop a hand feels;
  - the smallest distance between the grip's two teeth and the sled at the certified tilt, at 8 degrees and
    at the hard stop, with the grip at a notch position (settings 50 and 65);
  - the same distance with the grip between two notches (position 52.5), where the teeth pass over the rib.
Grip B is used; grip A is the same solid turned half a turn. Needs assembly_clearances.py next to this file.

This file is the saved copy of the probe that produced the numbers in cad_integrity.md (C-09).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assembly_clearances as ac  # noqa: E402

PIVOT_BEHIND_HOLD_MM = 40.0   # build.py line 400: (hook_local_y0 + hook_local_y1) / 2 = -40
PIVOT_Z_MM = 15.5             # build.py line 406: dovetail_top_z_mm
CERTIFIED_TILT_DEG = 6.711    # checks.json release_geometry.release_tilt_deg


def main():
    out = Path(sys.argv[1]); root = Path(sys.argv[2])
    sled, _ = ac.load(root / 'assembly' / 'low_captured_sled.stl')
    grip, _ = ac.load(root / 'assembly' / 'adjustable_crimp_b.stl')
    half_a, _ = ac.load(root / 'assembly' / 'compact_frame_a.stl')
    half_b, _ = ac.load(root / 'assembly' / 'compact_frame_b.stl')
    frame = half_a + half_b
    # The two teeth of grip B at its default setting (55): inside the central channel, below its roof.
    teeth = grip ^ ac.box(-15.2, 15.2, 23.5, 36.5, 12.5, 15.999)
    report = dict(pivot_behind_hold_mm=PIVOT_BEHIND_HOLD_MM, pivot_z_mm=PIVOT_Z_MM, at_notch_positions=[], between_notches=[])
    for hp in (50, 65):
        c = grip.translate([0, hp - 55, 0]); t = teeth.translate([0, hp - 55, 0])
        py, pz = hp - PIVOT_BEHIND_HOLD_MM, PIVOT_Z_MM
        last = None
        for a in np.arange(6.7, 25.01, 0.1):
            if ac.overlap(ac.rot_x(c, float(a), py, pz), sled) > 1e-3:
                break
            last = float(a)
        row = dict(setting_mm=hp, largest_collision_free_tilt_deg=round(last, 1), tilts=[])
        for a in (CERTIFIED_TILT_DEG, 8.0, last):
            tt = ac.rot_x(t, a, py, pz)
            row['tilts'].append(dict(tilt_deg=round(a, 3), teeth_to_sled_gap_mm=round(ac.gap(tt, sled), 4),
                                     lowest_tooth_z_mm=round(float(ac.bounds(tt)[0, 2]), 4),
                                     grip_to_frame_gap_mm=round(ac.gap(ac.rot_x(c, a, py, pz), frame), 4)))
        report['at_notch_positions'].append(row)
        print(json.dumps(row))
    hp = 52.5
    t = teeth.translate([0, hp - 55, 0]); py = hp - PIVOT_BEHIND_HOLD_MM
    for a in (CERTIFIED_TILT_DEG, 8.0, 10.0):
        row = dict(position_mm=hp, tilt_deg=a, teeth_to_sled_gap_mm=round(ac.gap(ac.rot_x(t, a, py, PIVOT_Z_MM), sled), 4))
        report['between_notches'].append(row)
        print(json.dumps(row))
    out.write_text(json.dumps(report, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
