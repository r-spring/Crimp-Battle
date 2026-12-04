"""Small measuring kit shared by interface_checks.py and path_checks.py."""
import math

import numpy as np
from manifold3d import Manifold, OpType

# Overlap volume that counts as contact. On a 50 mm long edge biting into a 45 degree face this is
# reached at a depth of about 0.006 mm, and on a 10 mm2 face at 0.0001 mm.
VTOL = 1e-3
BIG = 500.0

# Seam tooth flank: 4 mm of half width gained over 8 mm of length (v18 build.py line 101).
FLANK_DEG = math.degrees(math.atan(0.5))


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def crop(m, x=(-BIG, BIG), y=(-BIG, BIG), z=(-BIG, BIG)):
    return m ^ box(min(x), max(x), min(y), max(y), min(z), max(z))


def union(parts):
    parts = [p for p in parts if not p.is_empty()]
    return Manifold.batch_boolean(parts, OpType.Add) if len(parts) > 1 else parts[0]


def vol(a, b):
    if a.is_empty() or b.is_empty():
        return 0.0
    return max(0.0, float((a ^ b).volume()))


def overlap_info(a, b, top=4):
    """Overlap volume and where it is: the bounding boxes of the largest pieces."""
    i = a ^ b
    v = max(0.0, float(i.volume())) if not i.is_empty() else 0.0
    out = dict(volume_mm3=round(v, 4), pieces=[])
    if v <= VTOL:
        return out
    rows = []
    for c in i.decompose():
        cv = float(c.volume())
        if cv <= 1e-5:
            continue
        b0 = c.bounding_box()
        rows.append((cv, [round(float(t), 2) for t in b0]))
    rows.sort(reverse=True)
    out['piece_count'] = len(rows)
    for cv, b0 in rows[:top]:
        out['pieces'].append(dict(volume_mm3=round(cv, 4), x=[b0[0], b0[3]], y=[b0[1], b0[4]], z=[b0[2], b0[5]],
                                  thickness_mm=round(min(b0[3] - b0[0], b0[4] - b0[1], b0[5] - b0[2]), 3)))
    return out


def probe(moving, fixed, direction, limit=3.0, step=0.05, tol=0.002, start=0.0):
    """Signed free travel of `moving` along `direction` before it bites into `fixed`.

    Positive: clearance, the distance travelled from `start` before contact (plus `start`).
    Negative: the two already overlap; the distance `moving` must back off to come clear.
    None: nothing met within `limit`, or (when overlapping) not cleared within `limit`.
    """
    if moving.is_empty() or fixed.is_empty():
        return None
    d = np.asarray(direction, dtype=float)
    d = d / np.linalg.norm(d)

    def hit(t):
        return vol(moving.translate([float(v) for v in d * t]), fixed) > VTOL

    t = start
    if not hit(t):
        while t < start + limit:
            t2 = min(t + step, start + limit)
            if hit(t2):
                lo, hi = t, t2
                while hi - lo > tol:
                    mid = (lo + hi) / 2
                    lo, hi = (lo, mid) if hit(mid) else (mid, hi)
                return round((lo + hi) / 2, 3)
            t = t2
        return None
    while t > start - limit:
        t2 = max(t - step, start - limit)
        if not hit(t2):
            lo, hi = t2, t
            while hi - lo > tol:
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if not hit(mid) else (lo, mid)
            return round((lo + hi) / 2, 3)
        t = t2
    return None


def tilt_about_hook(m, hp, deg, dz=0.0, sign=1):
    """v18's own release motion (build.py lines 400 to 407): rotate about the X axis through the
    middle of the tail hook, at the rail top. Positive `deg` lifts the crimp end."""
    pv = [0.0, sign * (hp - 40.0), 15.5]
    return m.translate([-pv[0], -pv[1], -pv[2]]).rotate([sign * deg, 0, 0]).translate([pv[0], pv[1], pv[2] + dz])


def ymin(m):
    return float(m.bounding_box()[1])


def ymax(m):
    return float(m.bounding_box()[4])
