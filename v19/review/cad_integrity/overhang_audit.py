"""Area of each print STL that faces down and is not on the bed, by overhang angle.

Usage:  python overhang_audit.py OUT.json PRINT.stl [PRINT.stl ...]

build.py records `printable: true` for every part as a constant. This is the measurement that constant
stands in for: faces whose slope from vertical is more than 45 degrees and which do not sit on the bed.
It does not decide whether a flat face is a bridge (held at both ends) or a cantilever; it lists them by
height so the builder can look at each one.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np


def read(path):
    raw = Path(path).read_bytes()
    n = struct.unpack('<I', raw[80:84])[0]
    rec = np.frombuffer(raw, dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), count=n, offset=84)
    return rec['v'].astype(np.float64)


def main():
    out = Path(sys.argv[1]); report = {}
    for arg in sys.argv[2:]:
        t = read(arg)
        cr = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        area = 0.5 * np.linalg.norm(cr, axis=1)
        nz = cr[:, 2] / (2 * area)
        zc = t[:, :, 2].mean(axis=1); zmin = t[:, :, 2].min(axis=1)
        from_vertical = np.degrees(np.arcsin(np.clip(-nz, -1, 1)))
        off_bed = zmin > 0.02
        flat = off_bed & (from_vertical > 89.0)
        steep = off_bed & (from_vertical > 45.0) & ~flat
        levels = {}
        for a, z in zip(area[flat], zc[flat]):
            levels[round(float(z), 3)] = levels.get(round(float(z), 3), 0.0) + float(a)
        bands = {}
        for a, ang in zip(area[steep], from_vertical[steep]):
            key = '%d-%d deg' % (int(ang // 5) * 5, int(ang // 5) * 5 + 5)
            bands[key] = bands.get(key, 0.0) + float(a)
        name = Path(arg).parent.name + '/' + Path(arg).name
        report[name] = dict(bed_contact_area_mm2=round(float(area[(zmin <= 0.02) & (nz < -0.999)].sum()), 2),
                            flat_downward_faces_off_bed_mm2_by_z={str(k): round(v, 2) for k, v in sorted(levels.items()) if v > 0.05},
                            sloped_overhang_over_45deg_mm2_by_angle={k: round(v, 2) for k, v in sorted(bands.items()) if v > 0.05},
                            total_flat_off_bed_mm2=round(float(area[flat].sum()), 2),
                            total_sloped_over_45deg_mm2=round(float(area[steep].sum()), 2))
        print(name, json.dumps(report[name]))
    out.write_text(json.dumps(report, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
