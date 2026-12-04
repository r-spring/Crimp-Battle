"""Shared helpers for the v18 mechanics review. Everything is measured on v18's exported STLs.

Reads v18/assembly/*.stl (assembled positions, read only). Writes nothing into v18.
Axes: X across, Y along the pull (A at -Y, B at +Y), Z up, millimetres.
"""
import json
import math
import os
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold, Mesh

HERE = Path(__file__).resolve().parent


def find_v18():
    env = os.environ.get('CRIMP_V18')
    if env:
        return Path(env)
    for p in HERE.parents:
        if (p / 'v18' / 'assembly' / 'compact_frame_a.stl').exists():
            return p / 'v18'
    raise SystemExit('Set CRIMP_V18 to the v18 folder')


V18 = find_v18()
OUT = HERE / 'out'
OUT.mkdir(exist_ok=True)

# Numbers read from v18/model.json (not recomputed here).
MODEL = json.loads((V18 / 'model.json').read_text(encoding='utf-8'))
P = MODEL['parameters']
HOLDS = P['hold_positions_mm']            # 50, 55, 60, 65
DEFAULT = P['hold_defaults']              # a 55, b 55
PALM_FRONT = P['palm_front_y_mm']         # 111.787
STOP_INNER = P['stop_inner_y_mm']         # 110.287
SLED_HALF = P['sled_length_mm'] / 2       # 55
PARK = STOP_INNER - SLED_HALF             # 55.287
EPS = 0.01                                # mm3, same threshold v18 uses


def load(name):
    t = trimesh.load_mesh(V18 / 'assembly' / f'{name}.stl', process=True)
    m = Manifold(Mesh(np.asarray(t.vertices, dtype=np.float32), np.asarray(t.faces, dtype=np.uint32)))
    assert str(m.status()) == 'Error.NoError' and m.volume() > 0, (name, m.status())
    return m


def parts():
    a = load('compact_frame_a')
    b = load('compact_frame_b')
    sl = load('low_captured_sled')
    ga = load('adjustable_crimp_a')
    gb = load('adjustable_crimp_b')
    return a, b, sl, ga, gb


def grip_at(grip, sign, hp, letter):
    """Exported grip (at its default setting) moved to hold centre hp on a centred sled."""
    return grip.translate([0, sign * (hp - DEFAULT[letter]), 0])


def ov(one, two):
    return max(0.0, float((one ^ two).volume()))


def gap(one, two, search=5.0):
    return float(one.min_gap(two, search))


def rot_about(m, axis, deg, pivot):
    r = [0, 0, 0]
    r['xyz'.index(axis)] = deg
    return m.translate([-pivot[0], -pivot[1], -pivot[2]]).rotate(r).translate(list(pivot))


def first_contact(fn, lo, hi, tol=1e-3, eps=EPS):
    """Largest value in [lo, hi] before fn(value) (an overlap volume) exceeds eps. fn(lo) must be clear."""
    if fn(lo) > eps:
        return None
    if fn(hi) <= eps:
        return hi
    while hi - lo > tol:
        mid = (lo + hi) / 2
        if fn(mid) > eps:
            hi = mid
        else:
            lo = mid
    return lo


def save(name, data):
    (OUT / f'{name}.json').write_text(json.dumps(data, indent=2), encoding='utf-8')
    print(json.dumps(data, indent=2))
