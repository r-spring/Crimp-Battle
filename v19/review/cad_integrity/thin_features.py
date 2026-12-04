"""Thin walls, hairline features and narrow gaps in one printable STL, found the way a slicer meets them.

Usage:  python thin_features.py OUT.json PART.stl [PART.stl ...]

The mesh is cut into sections and each section is tested with 2D morphology (shapely):
  opening by 0.4 mm  -> material narrower than 0.8 mm (less than two 0.4 mm perimeters)
  opening by 0.2 mm  -> material narrower than 0.4 mm (less than one extrusion; a slicer drops it)
  closing by 0.2 mm  -> gaps inside the part narrower than 0.4 mm (a slicer fuses them)
Sections:
  Z layers at 0.2 mm (mid-layer heights 0.1, 0.3, ...)   -> walls and gaps in the layer plane
  X stations and Y stations every 0.25 mm                 -> features thin in Z (fewer than two layers)
Mitre joins keep sharp corners, so a clean rectangle loses nothing. Pieces under 0.03 mm2 are ignored.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np
from manifold3d import Manifold, Mesh
from shapely.geometry import Polygon, GeometryCollection
from shapely.validation import make_valid

MIN_PIECE_MM2 = 0.03
DELTA = 0.004  # so that a wall of exactly 0.8 mm (or 0.4 mm) is not reported


def load_manifold(path):
    raw = Path(path).read_bytes()
    n = struct.unpack('<I', raw[80:84])[0]
    rec = np.frombuffer(raw, dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), count=n, offset=84)
    flat = np.ascontiguousarray(rec['v'].reshape(-1, 3))
    key = flat.view(np.dtype((np.void, 12))).ravel()
    _, first, inv = np.unique(key, return_index=True, return_inverse=True)
    m = Manifold(Mesh(flat[first].astype(np.float32), inv.reshape(-1, 3).astype(np.uint32)))
    assert str(m.status()) == 'Error.NoError', (path, m.status())
    return m


def section(m, h):
    region = GeometryCollection()
    for ring in m.slice(float(h)).to_polygons():
        if len(ring) < 3:
            continue
        p = Polygon(ring)
        if not p.is_valid:
            p = make_valid(p)
        if p.area > 0:
            region = region.symmetric_difference(p)
    return region


def pieces(geom):
    if geom.is_empty:
        return []
    if geom.geom_type == 'Polygon':
        return [geom]
    return [g for g in getattr(geom, 'geoms', []) if g.geom_type == 'Polygon']


def width_estimate(p):
    # for a strip of width w and length L >> w: 2*area/perimeter -> w
    return 2 * p.area / p.length if p.length else 0.0


def morph(region, radius, closing=False):
    r = radius - DELTA
    if closing:
        out = region.buffer(r, join_style=2, mitre_limit=5).buffer(-r, join_style=2, mitre_limit=5)
        return out.difference(region)
    out = region.buffer(-r, join_style=2, mitre_limit=5).buffer(r, join_style=2, mitre_limit=5)
    return region.difference(out)


def scan(m, axis, stations, tests):
    """axis 'z': layer plane (u=x, v=y). axis 'x': plane x=const (u=y, v=z). axis 'y': plane y=const (u=x, v=z)."""
    if axis == 'x':
        mm = m.rotate([0.0, -90.0, 0.0])      # new z = x, new x = -z, y unchanged
        back = lambda u, v: (v, -u)           # section (x', y') = (-z, y)  ->  (u=y, v=z)
    elif axis == 'y':
        mm = m.rotate([90.0, 0.0, 0.0])       # new z = y, new y = -z, x unchanged
        back = lambda u, v: (u, -v)           # section (x', y') = (x, -z)  ->  (u=x, v=z)
    else:
        mm = m
        back = lambda u, v: (u, v)
    rows = []
    for h in stations:
        region = section(mm, h)
        if region.is_empty:
            continue
        for name, radius, closing in tests:
            for p in pieces(morph(region, radius, closing)):
                if p.area < MIN_PIECE_MM2:
                    continue
                x0, y0, x1, y1 = p.bounds
                (a0, b0), (a1, b1) = back(x0, y0), back(x1, y1)
                u0, u1 = sorted((a0, a1)); v0, v1 = sorted((b0, b1))
                rows.append(dict(axis=axis, station=round(float(h), 4), test=name, area_mm2=round(p.area, 4),
                                 width_mm=round(width_estimate(p), 4),
                                 u=[round(u0, 3), round(u1, 3)], v=[round(v0, 3), round(v1, 3)]))
    return rows


def group(rows):
    """Merge the same piece seen at consecutive stations into one feature."""
    feats = {}
    for r in rows:
        key = (r['axis'], r['test'], round(r['u'][0] * 2) / 2, round(r['u'][1] * 2) / 2, round(r['v'][0] * 2) / 2, round(r['v'][1] * 2) / 2)
        f = feats.setdefault(key, dict(axis=r['axis'], test=r['test'], stations=[], u=r['u'], v=r['v'], width_min=9e9, width_max=0, area_max=0))
        f['stations'].append(r['station'])
        f['width_min'] = min(f['width_min'], r['width_mm']); f['width_max'] = max(f['width_max'], r['width_mm'])
        f['area_max'] = max(f['area_max'], r['area_mm2'])
        f['u'] = [min(f['u'][0], r['u'][0]), max(f['u'][1], r['u'][1])]
        f['v'] = [min(f['v'][0], r['v'][0]), max(f['v'][1], r['v'][1])]
    out = []
    for f in feats.values():
        st = sorted(f.pop('stations'))
        f['station_range'] = [st[0], st[-1]]; f['stations_hit'] = len(st)
        out.append(f)
    return sorted(out, key=lambda f: (f['axis'], f['test'], f['station_range'][0], f['u'][0]))


def main():
    out = Path(sys.argv[1])
    report = {}
    for arg in sys.argv[2:]:
        m = load_manifold(arg)
        b = np.asarray(m.bounding_box()).reshape(2, 3)
        zs = np.arange(b[0, 2] + 0.1, b[1, 2], 0.2)
        xs = np.arange(b[0, 0] + 0.125, b[1, 0], 0.25)
        ys = np.arange(b[0, 1] + 0.125, b[1, 1], 0.25)
        rows = scan(m, 'z', zs, [('wall<0.8', 0.4, False), ('wall<0.4', 0.2, False), ('gap<0.4', 0.2, True)])
        rows += scan(m, 'x', xs, [('thin<0.4', 0.2, False), ('gap<0.4', 0.2, True)])
        rows += scan(m, 'y', ys, [('thin<0.4', 0.2, False), ('gap<0.4', 0.2, True)])
        feats = group(rows)
        name = Path(arg).parent.name + '/' + Path(arg).name
        report[name] = dict(bounds_mm=b.round(4).tolist(), raw_hits=len(rows), features=feats)
        print('==', name, 'bounds', b.round(3).tolist(), 'raw hits', len(rows), 'features', len(feats))
        for f in feats:
            ax = f['axis']
            plane = {'z': ('x', 'y'), 'x': ('y', 'z'), 'y': ('x', 'z')}[ax]
            print('   %s-sections %-9s %s=%.3f..%.3f (%d hit)  %s=[%.2f,%.2f] %s=[%.2f,%.2f]  width %.3f..%.3f mm  area<=%.3f' % (
                ax, f['test'], ax, f['station_range'][0], f['station_range'][1], f['stations_hit'],
                plane[0], f['u'][0], f['u'][1], plane[1], f['v'][0], f['v'][1], f['width_min'], f['width_max'], f['area_max']))
    out.write_text(json.dumps(report, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
