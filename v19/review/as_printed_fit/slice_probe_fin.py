"""Is the 0.07 mm deck-edge fin beside the outer tail recess printed? And the 0.7 mm centre mark?"""
import json
import sys
from pathlib import Path
import numpy as np

d = Path(sys.argv[1])
raw = json.loads((d / 'low_captured_sled' / 'segments.json').read_text(encoding='utf-8'))
c = np.array([128.0, 128.0])
for z in ('4.800', '5.000', '5.200', '5.400', '5.600', '5.800'):
    segs = raw[z]
    arr = np.array([s[1:] for s in segs], dtype=float)
    feats = np.array([s[0] for s in segs])
    mid = (arr[:, :2] + arr[:, 2:]) / 2 - c
    ln = np.linalg.norm(arr[:, 2:] - arr[:, :2], axis=1)
    out = {}
    for name, (x0, x1, y0, y1) in {'fin x 40.45..41.0, y 10..40': (40.45, 41.0, 10, 40),
                                   'recess floor edge x 39.9..40.45': (39.9, 40.45, 10, 40),
                                   'deck end x 40.45..41.0, y 47..52': (40.45, 41.0, 47, 52)}.items():
        m = (mid[:, 0] >= x0) & (mid[:, 0] <= x1) & (mid[:, 1] >= y0) & (mid[:, 1] <= y1)
        by = {}
        for f, l in zip(feats[m], ln[m]):
            by[str(f)] = round(by.get(str(f), 0.0) + float(l), 1)
        out[name] = by
    print('layer top z', z, out)
