"""Direct look at the v18 assembly STLs: where is the channel wall, where is the seam boss face?"""
import sys
from pathlib import Path
import numpy as np
import trimesh

src = Path(sys.argv[1])
for name in ('compact_frame_a', 'compact_frame_b'):
    m = trimesh.load_mesh(src / 'assembly' / f'{name}.stl', process=True)
    sec = m.section(plane_origin=[0, 0, 7.0], plane_normal=[0, 0, 1])
    pts = np.asarray(sec.vertices)[:, :2]
    print(name, 'section at z = 7.0 (flange height): vertices with 45.5 < x < 47')
    sel = pts[(pts[:, 0] > 45.5) & (pts[:, 0] < 47.0)]
    for x in sorted({round(float(v), 4) for v in sel[:, 0]}):
        ys = sel[np.abs(sel[:, 0] - x) < 1e-3][:, 1]
        print(f'   x = {x:8.4f}   y from {ys.min():9.4f} to {ys.max():9.4f}   ({len(ys)} vertices)')
    # vertical faces whose normal is -X (facing the channel from the +X side), between floor and lip
    tri = m.triangles
    n = m.face_normals
    cen = tri.mean(axis=1)
    face = (n[:, 0] < -0.999) & (cen[:, 0] > 40) & (cen[:, 0] < 50)
    for x in sorted({round(float(v), 4) for v in tri[face][:, :, 0].ravel()}):
        f = face & (np.abs(tri[:, 0, 0] - x) < 1e-3)
        t = tri[f]
        print(f'   -X facing face at x = {x:8.4f}: area {m.area_faces[f].sum():9.2f} mm2, y {t[:, :, 1].min():8.3f}..{t[:, :, 1].max():8.3f}, z {t[:, :, 2].min():6.3f}..{t[:, :, 2].max():6.3f}')
s = trimesh.load_mesh(src / 'assembly' / 'low_captured_sled.stl', process=True)
print('sled half width at flange', float(s.bounds[1, 0]), ' -> clearance to x=46.0:', 46.0 - float(s.bounds[1, 0]),
      ' to x=46.369:', 46.369 - float(s.bounds[1, 0]))
