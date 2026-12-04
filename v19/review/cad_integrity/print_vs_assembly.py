"""Is each print STL the same solid as its assembly STL, moved onto the bed?

Usage:  python print_vs_assembly.py OUT.json REVISION_FOLDER

Reads REVISION_FOLDER/assembly/*.stl, REVISION_FOLDER/print/*.stl and REVISION_FOLDER/model.json.
For every name it reports: whether model.json lists it, file dates and hashes, the rigid move from assembly
to print (a pure translation is expected: centre in X and Y, lowest point at Z = 0), the largest vertex
mismatch after that move, the volume difference, the print extents and the margin inside a 256 mm bed.
It also tests whether two print files are the same solid turned 180 degrees about Z.
"""
import hashlib
import json
import struct
import sys
import time
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree


def read(path):
    raw = Path(path).read_bytes()
    n = struct.unpack('<I', raw[80:84])[0]
    rec = np.frombuffer(raw, dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), count=n, offset=84)
    return rec['v'].astype(np.float64), hashlib.sha256(raw).hexdigest()


def volume(t):
    return float(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6.0)


def bbox(t):
    v = t.reshape(-1, 3)
    return v.min(0), v.max(0)


def mismatch(a, b):
    """Largest distance from any vertex of a to the nearest vertex of b, and the reverse."""
    va, vb = np.unique(a.reshape(-1, 3), axis=0), np.unique(b.reshape(-1, 3), axis=0)
    return max(float(cKDTree(vb).query(va)[0].max()), float(cKDTree(va).query(vb)[0].max()))


def main():
    out = Path(sys.argv[1]); root = Path(sys.argv[2])
    model = json.loads((root / 'model.json').read_text(encoding='utf-8'))
    listed = {p['name'] for p in model['parts']}
    names = sorted({p.stem for p in (root / 'assembly').glob('*.stl')} | {p.stem for p in (root / 'print').glob('*.stl')})
    rows = []; prints = {}
    for name in names:
        pa, pp = root / 'assembly' / (name + '.stl'), root / 'print' / (name + '.stl')
        row = dict(name=name, in_model_json=name in listed, assembly_exists=pa.exists(), print_exists=pp.exists())
        if pa.exists() and pp.exists():
            a, ha = read(pa); p, hp = read(pp)
            lo_a, hi_a = bbox(a); lo_p, hi_p = bbox(p)
            move = np.array([-(lo_a[0] + hi_a[0]) / 2, -(lo_a[1] + hi_a[1]) / 2, -lo_a[2]])
            same_order = a.shape == p.shape
            facet_dev = float(np.abs(p - (a + move)).max()) if same_order else None
            row.update(assembly_modified=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(pa.stat().st_mtime)),
                       print_modified=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(pp.stat().st_mtime)),
                       assembly_sha256=ha[:16], print_sha256=hp[:16], facets_assembly=len(a), facets_print=len(p),
                       expected_move_mm=np.round(move, 5).tolist(),
                       facet_by_facet_max_deviation_mm=facet_dev,
                       vertex_set_max_mismatch_mm=mismatch(a + move, p),
                       volume_assembly_mm3=round(volume(a), 4), volume_print_mm3=round(volume(p), 4),
                       volume_difference_mm3=round(volume(p) - volume(a), 5),
                       print_min_mm=np.round(lo_p, 5).tolist(), print_max_mm=np.round(hi_p, 5).tolist(),
                       print_extents_mm=np.round(hi_p - lo_p, 4).tolist(),
                       print_xy_centre_mm=np.round((lo_p[:2] + hi_p[:2]) / 2, 5).tolist(),
                       bed_margin_each_side_mm=np.round((256 - (hi_p - lo_p)[:2]) / 2, 3).tolist())
            prints[name] = p
        rows.append(row)
    # same solid turned half a turn about Z?
    twins = []
    keys = sorted(prints)
    for i, n1 in enumerate(keys):
        for n2 in keys[i + 1:]:
            if prints[n1].shape != prints[n2].shape:
                continue
            turned = prints[n1] * np.array([-1.0, -1.0, 1.0])
            d_turn = mismatch(turned, prints[n2]); d_same = mismatch(prints[n1], prints[n2])
            if min(d_turn, d_same) < 1e-3:
                twins.append(dict(a=n1, b=n2, identical_as_is_mm=d_same, identical_after_180deg_about_z_mm=d_turn))
    newest = max(r['print_modified'] for r in rows if 'print_modified' in r)
    report = dict(revision=str(root), model_json_parts=sorted(listed), files=rows, same_solid_pairs=twins,
                  newest_print_file=newest)
    out.write_text(json.dumps(report, indent=1), encoding='utf-8')
    for r in rows:
        print('%-26s listed=%-5s asm=%s print=%s' % (r['name'], r['in_model_json'], r.get('assembly_modified'), r.get('print_modified')))
        if 'expected_move_mm' in r:
            print('     move=%s facet dev=%s vertex mismatch=%.2e mm  dVol=%+.5f mm3  facets %d/%d' % (
                r['expected_move_mm'], r['facet_by_facet_max_deviation_mm'], r['vertex_set_max_mismatch_mm'],
                r['volume_difference_mm3'], r['facets_assembly'], r['facets_print']))
            print('     print min=%s extents=%s centre=%s bed margin each side (X,Y)=%s' % (
                r['print_min_mm'], r['print_extents_mm'], r['print_xy_centre_mm'], r['bed_margin_each_side_mm']))
    for t in twins:
        print('same solid:', t)


if __name__ == '__main__':
    main()
