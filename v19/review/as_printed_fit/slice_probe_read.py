"""Read the parsed G-code segments from slice_probe.py and answer the Z-quantisation and
first-layer questions. Usage: python slice_probe_read.py <slice dir> <slice2 dir>"""
import json
import sys
from pathlib import Path

import numpy as np

A = Path(sys.argv[1])
B = Path(sys.argv[2])


def load(d, part):
    raw = json.loads((d / part / 'segments.json').read_text(encoding='utf-8'))
    out = {}
    for z, segs in raw.items():
        feats = [s[0] for s in segs]
        arr = np.array([s[1:] for s in segs], dtype=float).reshape(-1, 4)
        out[float(z)] = (feats, arr)
    return out


def centre(layers, z=0.6):
    """Bed position of the part centre from the outer wall bounds of a mid layer."""
    feats, arr = layers[z]
    pts = arr.reshape(-1, 2)
    return (pts[:, 0].min() + pts[:, 0].max()) / 2, (pts[:, 1].min() + pts[:, 1].max()) / 2


def in_region(layers, c, x0, x1, y0, y1):
    """Per layer: extruded length whose midpoint is in the region (part coordinates), by feature."""
    rows = {}
    for z in sorted(layers):
        feats, arr = layers[z]
        if not len(arr):
            continue
        mid = (arr[:, :2] + arr[:, 2:]) / 2 - np.array(c)
        ln = np.linalg.norm(arr[:, 2:] - arr[:, :2], axis=1)
        m = (mid[:, 0] >= x0) & (mid[:, 0] <= x1) & (mid[:, 1] >= y0) & (mid[:, 1] <= y1)
        if m.any():
            by = {}
            for f, l in zip(np.array(feats)[m], ln[m]):
                by[f] = by.get(f, 0.0) + float(l)
            rows[z] = by
    return rows


def outer_extent(layers, c, z, axis=0):
    feats, arr = layers[z]
    m = np.array([f == 'Outer wall' for f in feats])
    pts = arr[m].reshape(-1, 2) - np.array(c)
    return float(pts[:, axis].min()), float(pts[:, axis].max())


print('=== SLED (print z; assembled z = print z + 5.4)')
s = load(A, 'low_captured_sled')
c = centre(s)
print(' bed centre', np.round(c, 3))
for z in (0.2, 0.4, 0.6, 2.0):
    print(f'  layer top z={z}: outer wall centreline X extent {np.round(outer_extent(s, c, z, 0), 3)}  Y extent {np.round(outer_extent(s, c, z, 1), 3)}')
r = in_region(s, c, 23.0, 35.0, 10.0, 50.0)
zs = sorted(r)
print('  rail region (x 23..35, y 10..50): last layers with extrusion:', zs[-3:], ' nominal rail top = 10.1')
for z in zs[-2:]:
    print('     ', z, {k: round(v, 1) for k, v in r[z].items()})
r = in_region(s, c, -17.0, 17.0, -0.3, 0.3)
zs = sorted(r)
print('  centre mark (|y|<0.3): last layers:', zs[-3:], ' nominal mark top = 13.7; bridge top = 13.4')
for z in zs[-3:]:
    print('     ', z, {k: round(v, 1) for k, v in r[z].items()})
# rail flank overhang: first layers where the rail is wider than its neck
r = in_region(s, c, 33.6, 36.2, 10.0, 50.0)
zs = sorted(r)
print('  rail outer flank (x 33.6..36.2): first layers with extrusion:', zs[:6])
for z in zs[:14]:
    print('     ', z, {k: round(v, 1) for k, v in r[z].items()})

print('=== GRIP b (print z; assembled z = print z + 11.2; print y = local y + 19)')
g = load(B, 'adjustable_crimp_b')
c = centre(g)
print(' bed centre', np.round(c, 3))
for z in (0.2, 0.4, 0.6):
    print(f'  layer top z={z}: outer wall centreline X extent {np.round(outer_extent(g, c, z, 0), 3)}  Y extent {np.round(outer_extent(g, c, z, 1), 3)}')
for name, yc, zbot in (('tooth 1 (2.0 high)', -1.0, 1.8), ('tooth 2 (1.0 high)', -11.0, 2.8)):
    r = in_region(g, c, -14.5, 14.5, yc - 0.9, yc + 0.9)
    zs = sorted(r)
    print(f'  {name}: nominal bottom at print z={zbot}; first layers with extrusion: {zs[:5]}')
    for z in zs[:4]:
        print('     ', z, {k: round(v, 1) for k, v in r[z].items()})
r = in_region(g, c, -14.5, 14.5, 4.0, 20.0)
zs = sorted(r)
print('  channel roof (|x|<14.5, print y 4..20): first layers with extrusion:', zs[:4], ' nominal roof underside = 4.8')
for z in zs[:3]:
    print('     ', z, {k: round(v, 1) for k, v in r[z].items()})
r = in_region(g, c, 23.0, 35.0, -10.0, 20.0)
zs = sorted(r)
print('  groove roof (x 23..35): first layers with extrusion:', zs[:4], ' nominal roof underside = 5.4')
for z in zs[:3]:
    print('     ', z, {k: round(v, 1) for k, v in r[z].items()})
# hook lip: material between the groove edge at the bed (x = 29-6.1136 = 22.886) and the wall (21.7)
r = in_region(g, c, 21.75, 23.2, -25.5, -15.5)
zs = sorted(r)
print('  hook lip strip (x 21.75..23.2, tail 10 mm): layers with extrusion:', zs[:8])
for z in zs[:6]:
    print('     ', z, {k: round(v, 1) for k, v in r[z].items()})

for half in ('compact_frame_a', 'compact_frame_b'):
    print(f'=== {half} (print z = assembled z)')
    f = load(B, half)
    c = centre(f)
    print(' bed centre', np.round(c, 3))
    for z in (0.2, 0.4, 0.6):
        print(f'  layer top z={z}: outer wall centreline X extent {np.round(outer_extent(f, c, z, 0), 3)}  Y extent {np.round(outer_extent(f, c, z, 1), 3)}')
    r = in_region(f, c, 41.6, 46.0, -40.0, 40.0)
    zs = sorted(r)
    zs = [z for z in zs if z > 5.2]
    print('  guide lip overhang (x 41.6..46.0, mid length): first layers above the floor with extrusion:', zs[:4],
          ' nominal lip underside = 9.9')
    for z in zs[:4]:
        print('     ', z, {k: round(v, 1) for k, v in r[z].items()})
    feats = sorted({ff for z in f for ff in f[z][0]})
    sup = [z for z in f if any(ff.startswith('Support') for ff in f[z][0])]
    print('  support layers:', len(sup))
