"""One-off look at the v18 exported meshes: bounds, print offsets, horizontal face levels."""
import sys
from pathlib import Path
import numpy as np
import trimesh

SRC = Path(sys.argv[1])
NAMES = ['compact_frame_a', 'compact_frame_b', 'low_captured_sled', 'adjustable_crimp_a', 'adjustable_crimp_b']
np.set_printoptions(precision=4, suppress=True, linewidth=200)
for n in NAMES:
    a = trimesh.load_mesh(SRC / 'assembly' / f'{n}.stl', process=True)
    p = trimesh.load_mesh(SRC / 'print' / f'{n}.stl', process=True)
    off = a.bounds[0] - p.bounds[0]
    print(f'== {n}')
    print('  assembly bounds', a.bounds.round(4).tolist(), 'watertight', a.is_watertight, 'vol', round(float(a.volume), 1))
    print('  print    bounds', p.bounds.round(4).tolist(), 'extents', p.extents.round(4).tolist())
    print('  offset print->assembly', off.round(4).tolist(), ' max bounds mismatch after offset',
          float(np.abs((p.bounds + off) - a.bounds).max()))
    # horizontal faces: area by z level and by up/down normal (print orientation)
    nz = p.face_normals[:, 2]
    zc = p.triangles[:, :, 2]
    flat = np.abs(np.abs(nz) - 1) < 1e-6
    levels = {}
    for z, s, ar in zip(zc[flat, 0], np.sign(nz[flat]), p.area_faces[flat]):
        key = (round(float(z), 3), 'up' if s > 0 else 'down')
        levels[key] = levels.get(key, 0.0) + float(ar)
    print('  horizontal faces in print orientation (z, facing, area mm2, z/0.2):')
    for (z, s), ar in sorted(levels.items()):
        frac = z / 0.2
        on = abs(frac - round(frac)) < 1e-3
        print(f'    z={z:8.3f} {s:4s} area={ar:10.2f}  layers={frac:7.2f} {"on boundary" if on else "OFF BOUNDARY"}')
