"""S- strength review: sled section with a raised rib and shallower notches (fix option for S-02/S-05).

Copies v18/cad/{build,cadlib,threads}.py into a local cache (never runs anything inside v18),
changes only the rib/notch parameters, builds the sled and reports the worst notch section.
Run: python option_sled_rib.py [path-to-v18]
"""
from pathlib import Path
import sys, shutil, json, importlib
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
V18 = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r'C:\Users\rober\Documents\3D Designs\Crimp Battle\v18')
cache = HERE / '.cache_v18cad'
cache.mkdir(exist_ok=True)
for n in ('build.py', 'cadlib.py', 'threads.py'):
    shutil.copy2(V18 / 'cad' / n, cache / n)
sys.path.insert(0, str(cache))
import numpy as np, trimesh
from shapely.geometry import Polygon, GeometryCollection
from shapely.geometry.polygon import orient
build = importlib.import_module('build')

def region(mesh, origin, normal, cols):
    reg = GeometryCollection()
    for loop in mesh.section(plane_origin=origin, plane_normal=normal).discrete:
        reg = reg.symmetric_difference(Polygon(loop[:, cols]).buffer(0))
    return reg

def props(reg):
    polys = [reg] if reg.geom_type == 'Polygon' else list(reg.geoms)
    A = Sz = Izz = 0.0
    for p in polys:
        p = orient(p, 1.0)
        for ring in [p.exterior, *p.interiors]:
            pts = np.asarray(ring.coords)[:-1]; x, z = pts[:, 0], pts[:, 1]
            nx, nz = np.roll(x, -1), np.roll(z, -1); c = x * nz - nx * z
            A += c.sum() / 2; Sz += ((z + nz) * c).sum() / 6; Izz += ((z * z + z * nz + nz * nz) * c).sum() / 12
    cz = Sz / A
    return dict(area_mm2=A, centroid_mm=cz, I_mm4=Izz - A * cz * cz, high_mm=reg.bounds[3])

def worst(rib_top, notch_floor):
    build.P['index_rib_top_z_mm'] = rib_top
    build.P['index_notch_floor_z_mm'] = notch_floor
    m = build.sled().to_mesh()
    tm = trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=True)
    p = props(region(tm, [0, 20.0, 0], [0, 1, 0], [0, 2]))
    top = p['high_mm']
    return dict(rib_top=rib_top, notch_floor=notch_floor, area_mm2=round(p['area_mm2'], 1), centroid=round(p['centroid_mm'], 2),
                I=round(p['I_mm4']), top_fibre_z=round(top, 2),
                stress_top_MPa_force_z28p8=round(1000 / p['area_mm2'] + 1000 * (28.8 - p['centroid_mm']) * (top - p['centroid_mm']) / p['I_mm4'], 2),
                stress_notch_floor_MPa=round(1000 / p['area_mm2'] + 1000 * (28.8 - p['centroid_mm']) * (notch_floor - p['centroid_mm']) / p['I_mm4'], 2))

rows = [worst(15.0, 13.0), worst(15.8, 14.0), worst(15.8, 13.0)]
(HERE / 'option_sled_rib.json').write_text(json.dumps(rows, indent=1) + '\n', encoding='utf-8')
print(json.dumps(rows, indent=1))
