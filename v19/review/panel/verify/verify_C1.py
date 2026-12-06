"""verify_C1: the two measurements behind the consequence check of K-11 and K-12 (Crimp Battle v18).

rocked   Loaded pose of grip B on the sled, built the way v19/review/mechanics/grip.py builds it (teeth backed
         0.12 mm off the notch wall, rock about the tall tooth's tip until the underside lands on the sled,
         then about the sled's end until the hook lips catch), then pushed along the pull onto the notch
         wall. Reports where tooth 1 meets its land, the height of the tooth root above that contact, the
         height of the contact above the notch floor, and whether tooth 2 touches at the same push.
slice    Grip B flat on the bed with supports (Bambu Lab A1, 0.20 mm Standard, Generic PETG), and the G-code
         read at the tooth root: what the layers of tooth 1 are made of and which feature the first roof
         layer over the tooth is. The slicer code is adapted from v19/review/slice_v18/slice_v18.py.

    python verify_C1.py rocked
    python verify_C1.py slice

Reads v18 (read only). Writes only into ..\\work\\verify_C1\\ (this script's scratch folder).
"""
from pathlib import Path
import json
import math
import re
import subprocess
import sys
import time
import zipfile
import xml.etree.ElementTree as ET

import numpy as np
import trimesh
from manifold3d import Manifold, Mesh

HERE = Path(__file__).resolve().parent
WORK = HERE.parent / 'work' / 'verify_C1'
WORK.mkdir(parents=True, exist_ok=True)


def find_v18():
    for parent in HERE.parents:
        if (parent / 'v18' / 'model.json').exists():
            return parent / 'v18'
    raise SystemExit('v18/model.json not found above this script')


V18 = find_v18()
P = json.loads((V18 / 'model.json').read_text(encoding='utf-8'))['parameters']
RIB_TOP = P['index_rib_top_z_mm']            # 15.0
ROOF = P['index_channel_roof_z_mm']          # 16.0
FLOOR = P['index_notch_floor_z_mm']          # 13.0
TOOTH_T = P['index_tooth_width_mm']          # 2.0 along the pull
TOOTH_B = 2 * P['index_tooth_half_x_mm']     # 30.0 across
LAND_T = P['hold_pitch_mm'] - TOOTH_T - 2 * P['index_tooth_fit_mm']   # 2.5
TEETH = list(zip(P['index_teeth_local_y_mm'], P['index_tooth_heights_mm']))   # (-20, 2.0), (-30, 1.0)
SLED_HALF = P['sled_length_mm'] / 2          # 55
DEFAULT_B = P['hold_defaults']['b']          # 55
S_TOOTH = TOOTH_B * TOOTH_T ** 2 / 6         # 20 mm3
S_LAND = TOOTH_B * LAND_T ** 2 / 6           # 31.25 mm3


# ---------------------------------------------------------------- mesh helpers (as in mechanics/common.py)
def load(name):
    t = trimesh.load_mesh(V18 / 'assembly' / f'{name}.stl', process=True)
    m = Manifold(Mesh(np.asarray(t.vertices, dtype=np.float32), np.asarray(t.faces, dtype=np.uint32)))
    assert str(m.status()) == 'Error.NoError' and m.volume() > 0, (name, m.status())
    return m


def ov(one, two):
    return max(0.0, float((one ^ two).volume()))


def rot_about(m, deg, pivot):
    """Rotate about the X axis through pivot."""
    return m.translate([-pivot[0], -pivot[1], -pivot[2]]).rotate([deg, 0, 0]).translate(list(pivot))


def first_contact(fn, lo, hi, tol=1e-3, eps=0.01):
    """Largest value in [lo, hi] before fn(value) (an overlap volume) exceeds eps."""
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


def cube(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def move_point(p, steps):
    """Apply the same rigid moves to a point: ('t', dy) or ('r', deg, pivot) about X."""
    q = np.array(p, dtype=float)
    for step in steps:
        if step[0] == 't':
            q = q + np.array([0.0, step[1], 0.0])
        else:
            th = math.radians(step[1])
            pv = np.array(step[2], dtype=float)
            d = q - pv
            q = pv + np.array([d[0], d[1] * math.cos(th) - d[2] * math.sin(th), d[1] * math.sin(th) + d[2] * math.cos(th)])
    return q


def solid_stats(m):
    v = float(m.volume())
    if v <= 0:
        return None
    mesh = m.to_mesh()
    tm = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts), process=False)
    bb = np.asarray(m.bounding_box()).reshape(2, 3)
    return dict(volume_mm3=round(v, 5), z_min=round(float(bb[0, 2]), 3), z_max=round(float(bb[1, 2]), 3),
                y_min=round(float(bb[0, 1]), 3), y_max=round(float(bb[1, 1]), 3),
                x_min=round(float(bb[0, 0]), 2), x_max=round(float(bb[1, 0]), 2),
                centroid_z=round(float(tm.center_mass[2]), 3))


def rocked():
    sl = load('low_captured_sled')
    gb = load('adjustable_crimp_b')
    rows = []
    for hp in (50, 65):
        g = gb.translate([0, hp - DEFAULT_B, 0])
        play_out = first_contact(lambda d: ov(g.translate([0, d, 0]), sl), 0, 2)
        out = play_out - 0.12
        g1 = g.translate([0, out, 0])
        p1 = (0.0, hp - 19 + out, FLOOR)                       # outward edge of the tall tooth's tip
        t1 = first_contact(lambda t: ov(rot_about(g1, -t, p1), sl), 0, 3, tol=0.002)
        g2 = rot_about(g1, -t1, p1)
        p2 = (0.0, SLED_HALF, P['sled_deck_top_z_mm'])         # the sled's end edge, top of the deck
        t2 = first_contact(lambda t: ov(rot_about(g2, -t, p2), sl), 0, 3, tol=0.002)
        g3 = rot_about(g2, -t2, p2)
        theta = t1 + t2
        steps = [('t', out), ('r', -t1, p1), ('r', -t2, p2)]
        # windows around each tooth and the land it bears on (the land on its outward, +Y, side)
        win = {ly: cube(-16, 16, hp + ly - 2.4, hp + ly + 2.4, 12.0, 17.5) for ly, _ in TEETH}
        touch = {}
        for ly, _ in TEETH:
            touch[ly] = first_contact(lambda d: float(((g3.translate([0, d, 0]) ^ win[ly]) ^ sl).volume()), 0, 2,
                                      tol=1e-5, eps=1e-5)
        d1 = touch[TEETH[0][0]]
        row = dict(setting_mm=hp, rock_deg=dict(stage1=round(t1, 3), stage2=round(t2, 3), total=round(theta, 3)),
                   push_to_first_contact_mm={str(ly): round(touch[ly], 4) for ly, _ in TEETH},
                   tooth2_touches_later_by_mm=round(touch[TEETH[1][0]] - d1, 4))
        teeth = []
        for ly, h in TEETH:
            mv = steps + [('t', d1)]
            tip = move_point((0.0, hp + ly + TOOTH_T / 2, RIB_TOP - h), mv)       # outward bottom edge
            root = move_point((0.0, hp + ly + TOOTH_T / 2, ROOF), mv)             # outward root corner (tension side)
            teeth.append(dict(tooth_local_y=ly, tip_z=round(float(tip[2]), 3), depth_in_rib_mm=round(RIB_TOP - float(tip[2]), 3),
                              root_corner_z=round(float(root[2]), 3),
                              face_lean_over_engaged_depth_mm=round((RIB_TOP - float(tip[2])) * math.tan(math.radians(theta)), 4)))
        row['teeth_after_rock'] = teeth
        root1 = teeth[0]['root_corner_z']
        bands = []
        for delta in (0.002, 0.01, 0.02, 0.05, 0.10):
            entry = dict(push_past_first_contact_mm=delta)
            for ly, _ in TEETH:
                s = solid_stats((g3.translate([0, d1 + delta, 0]) ^ win[ly]) ^ sl)
                entry[f'tooth_{ly:g}'] = s
            s1 = entry[f'tooth_{TEETH[0][0]:g}']
            # At setting 65 tooth 1 sits in the last notch and bears on the 7.75 mm solid end of the rib, not on
            # a 2.5 mm land: there land_root_arm_mm is only a contact height and the land_root stress does not apply.
            if s1:
                arm_t = root1 - s1['centroid_z']
                arm_l = s1['centroid_z'] - FLOOR
                entry['tooth1_root_arm_mm'] = round(arm_t, 3)
                entry['land_root_arm_mm'] = round(arm_l, 3)
                entry['MPa_per_1000N_on_tooth1'] = dict(tooth_root=round(1000 * arm_t / S_TOOTH, 1),
                                                         land_root=round(1000 * arm_l / S_LAND, 1))
            bands.append(entry)
        row['interference_bands'] = bands
        # the reviews' assumption for comparison: seated grip, uniform bearing over Z 13 to 15
        row['reviews_assumed'] = dict(tooth_root_arm_mm=ROOF - (FLOOR + RIB_TOP) / 2, land_root_arm_mm=(RIB_TOP - FLOOR) / 2)
        rows.append(row)
    result = dict(what='Grip B in the loaded, rocked pose of mechanics/grip.py, pushed outward onto the notch wall. '
                       'Interference bands: the solid shared by tooth and land when the rigid grip is pushed a further '
                       'delta past first contact; its centroid Z is where a contact whose pressure grows with '
                       'penetration would put the resultant.',
                  section_modulus_mm3=dict(tooth_root=S_TOOTH, land_root=S_LAND), settings=rows)
    (WORK / 'rocked_contact.json').write_text(json.dumps(result, indent=1), encoding='utf-8')
    print(json.dumps(result, indent=1))


# ---------------------------------------------------------------- slicer (adapted from slice_v18/slice_v18.py)
EXE = Path(r'C:\Program Files\Bambu Studio\bambu-studio.exe')
PROFILES = EXE.parent / 'resources' / 'profiles' / 'BBL'
CORE = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
BAMBU = 'http://schemas.bambulab.com/package/2021'
REL = 'http://schemas.openxmlformats.org/package/2006/relationships'
BED = 256.0
FILAMENT_AREA = np.pi * (1.75 / 2) ** 2
LAYER = 0.2
SUPPORT_ON = dict(enable_support='1', support_type='normal(auto)', support_on_build_plate_only='0')


class Finished:
    def __init__(self, returncode, note=''):
        self.returncode, self.stdout, self.stderr = returncode, note, ''


def native(argv, timeout=900, done_file=None):
    # cwd: the CLI drops a result.json into its working folder when it exports a 3mf, so keep that in the scratch folder.
    process = subprocess.Popen([str(EXE), *map(str, argv)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               stdin=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW, cwd=str(WORK))
    start = time.monotonic()
    seen = None
    while time.monotonic() - start < timeout:
        code = process.poll()
        if code is not None:
            return Finished(code)
        if done_file is not None and Path(done_file).exists():
            seen = seen or time.monotonic()
            if time.monotonic() - seen > 20:
                process.kill()
                return Finished(0, 'output complete; the process did not exit within 20 s and was abandoned')
        time.sleep(0.5)
    process.kill()
    return Finished(-1, 'timeout')


def flatten_profile(name):
    choices = list(PROFILES.rglob(name + '.json'))
    assert len(choices) == 1, (name, choices)
    current = json.loads(choices[0].read_text(encoding='utf-8'))
    result = flatten_profile(current['inherits']) if current.get('inherits') else {}
    result.update(current)
    result.pop('inherits', None)
    for include in result.pop('include', None) or []:
        template = flatten_profile(include)
        for key, value in template.items():
            if key not in ('name', 'type', 'from', 'instantiation', 'setting_id'):
                result[key] = value
    return result


def make_settings(folder, stl, machine, process, filament, overrides):
    folder.mkdir(parents=True, exist_ok=True)
    paths = {}
    for kind, name in (('machine', machine), ('process', process), ('filament', filament)):
        settings = flatten_profile(name)
        if kind in ('machine', 'process'):
            settings['curr_bed_type'] = 'Textured PEI Plate'
        if kind == 'process':
            settings['enable_arc_fitting'] = '0'      # straight moves only, so the G-code can be clipped exactly
            settings.update(overrides)
        paths[kind] = folder / f'flattened_{kind}.json'
        paths[kind].write_text(json.dumps(settings, indent=2), encoding='utf-8')
    probe = folder / 'native_profile_template.3mf'
    probe.unlink(missing_ok=True)
    result = native(['--load-settings', f"{paths['machine']};{paths['process']}", '--load-filaments', paths['filament'],
                     stl, '--export-3mf', probe], done_file=probe)
    assert result.returncode == 0 and probe.exists(), (result.returncode, result.stdout)
    with zipfile.ZipFile(probe) as z:
        settings = json.loads(z.read('Metadata/project_settings.config'))
    assert settings['filament_type'] == ['PETG'] and float(settings['layer_height']) == 0.2
    assert settings['nozzle_diameter'] == ['0.4']
    for key, value in overrides.items():
        assert settings[key] == value, (key, settings[key])
    settings['curr_bed_type'] = 'Textured PEI Plate'
    return settings


def make_seed(folder, name, stl, settings):
    ET.register_namespace('', CORE)
    ET.register_namespace('BambuStudio', BAMBU)
    mesh = trimesh.load_mesh(stl)
    assert mesh.is_watertight and len(mesh.split()) == 1
    lo, hi = mesh.bounds
    offset = np.array([BED / 2 - (lo[0] + hi[0]) / 2, BED / 2 - (lo[1] + hi[1]) / 2, -lo[2]])
    model = ET.Element(f'{{{CORE}}}model', {'unit': 'millimeter', 'xml:lang': 'en-US'})
    for key, value in [('Application', 'BambuStudio-02.08.02.61'), ('BambuStudio:3mfVersion', '1'),
                       ('Title', f'Crimp Battle v18 panel check - {name}')]:
        ET.SubElement(model, f'{{{CORE}}}metadata', {'name': key}).text = value
    resources = ET.SubElement(model, f'{{{CORE}}}resources')
    build = ET.SubElement(model, f'{{{CORE}}}build')
    node = ET.SubElement(resources, f'{{{CORE}}}object', {'id': '1', 'type': 'model', 'name': name})
    mesh_node = ET.SubElement(node, f'{{{CORE}}}mesh')
    vertices = ET.SubElement(mesh_node, f'{{{CORE}}}vertices')
    for point in mesh.vertices:
        ET.SubElement(vertices, f'{{{CORE}}}vertex', dict(zip('xyz', (f'{v:.9g}' for v in point))))
    triangles = ET.SubElement(mesh_node, f'{{{CORE}}}triangles')
    for face in mesh.faces:
        ET.SubElement(triangles, f'{{{CORE}}}triangle', dict(zip(('v1', 'v2', 'v3'), map(str, face))))
    transform = '1 0 0 0 1 0 0 0 1 ' + ' '.join(f'{v:.9g}' for v in offset)
    ET.SubElement(build, f'{{{CORE}}}item', {'objectid': '1', 'transform': transform, 'printable': '1'})
    config = ET.Element('config')
    obj = ET.SubElement(config, 'object', {'id': '1'})
    ET.SubElement(obj, 'metadata', {'key': 'name', 'value': name})
    ET.SubElement(obj, 'metadata', {'key': 'extruder', 'value': '1'})
    part = ET.SubElement(obj, 'part', {'id': '1', 'subtype': 'normal_part'})
    ET.SubElement(part, 'metadata', {'key': 'name', 'value': name})
    ET.SubElement(part, 'mesh_stat', {'face_count': str(len(mesh.faces)), 'edges_fixed': '0', 'degenerate_facets': '0',
                                      'facets_removed': '0', 'facets_reversed': '0', 'backwards_edges': '0'})
    plate = ET.SubElement(config, 'plate')
    for key, value in [('plater_id', '1'), ('plater_name', name), ('locked', 'false')]:
        ET.SubElement(plate, 'metadata', {'key': key, 'value': value})
    instance = ET.SubElement(plate, 'model_instance')
    for key, value in [('object_id', '1'), ('instance_id', '0'), ('identify_id', '1')]:
        ET.SubElement(instance, 'metadata', {'key': key, 'value': value})
    ET.SubElement(config, 'assemble')
    types = ET.Element('Types', xmlns='http://schemas.openxmlformats.org/package/2006/content-types')
    for ext, content in [('rels', 'application/vnd.openxmlformats-package.relationships+xml'),
                         ('model', 'application/vnd.ms-package.3dmanufacturing-3dmodel+xml')]:
        ET.SubElement(types, 'Default', {'Extension': ext, 'ContentType': content})
    rels = ET.Element('Relationships', xmlns=REL)
    ET.SubElement(rels, 'Relationship', {'Target': '/3D/3dmodel.model', 'Id': 'rel-1',
                                         'Type': 'http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel'})
    seed = folder / f'{name}_seed.3mf'
    xml = lambda root: ET.tostring(root, encoding='utf-8', xml_declaration=True)
    with zipfile.ZipFile(seed, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', xml(types))
        z.writestr('_rels/.rels', xml(rels))
        z.writestr('3D/3dmodel.model', xml(model))
        z.writestr('Metadata/model_settings.config', xml(config))
        z.writestr('Metadata/project_settings.config', json.dumps(settings, indent=2))
    return seed, mesh, offset


def parse_gcode(path):
    """Every extruding straight move as [x0,y0,z,x1,y1,e_mm, feature index, in_print], plus the header comments."""
    header = {}
    features = []
    rows = []
    x = y = z = 0.0
    feature = 'Custom'
    relative_e = True
    e_abs = 0.0
    in_print = False
    with open(path, encoding='utf-8', errors='replace') as fh:
        for line in fh:
            if line.startswith(';'):
                if line.startswith('; FEATURE:'):
                    feature = line[10:].strip()
                elif line.startswith('; CHANGE_LAYER'):
                    in_print = True
                elif not in_print and ' = ' in line:
                    key, _, value = line[1:].partition(' = ')
                    header.setdefault(key.strip(), value.strip())
                continue
            command = line.split(';', 1)[0].strip()
            if not command:
                continue
            if command == 'M83':
                relative_e = True
            elif command == 'M82':
                relative_e = False
            head = command.split(' ', 1)[0]
            if head not in ('G0', 'G1', 'G2', 'G3', 'G92'):
                continue
            values = {k: float(v) for k, v in re.findall(r'\b([XYZE])(-?\d*\.?\d+)', command)}
            if head == 'G92':
                e_abs = values.get('E', e_abs)
                continue
            nx, ny, nz = values.get('X', x), values.get('Y', y), values.get('Z', z)
            de = 0.0
            if 'E' in values:
                de = values['E'] if relative_e else values['E'] - e_abs
                if not relative_e:
                    e_abs = values['E']
            if de > 0 and (abs(nx - x) + abs(ny - y)) > 1e-4:
                if feature not in features:
                    features.append(feature)
                rows.append((x, y, nz, nx, ny, de, features.index(feature), 1.0 if in_print else 0.0))
            x, y, z = nx, ny, nz
    return header, features, np.array(rows, dtype=float).reshape(-1, 8)


def clip_fraction(x0, y0, x1, y1, box):
    """Fraction of the segment inside the rectangle box = (xa, xb, ya, yb). Liang-Barsky."""
    xa, xb, ya, yb = box
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x0 - xa), (dx, xb - x0), (-dy, y0 - ya), (dy, yb - y0)):
        if abs(p) < 1e-12:
            if q < 0:
                return 0.0
        else:
            r = q / p
            if p < 0:
                t0 = max(t0, r)
            else:
                t1 = min(t1, r)
    return max(0.0, t1 - t0)


def window_layers(seg, features, box, z_lo, z_hi):
    area = (box[1] - box[0]) * (box[3] - box[2])
    out = []
    zs = sorted({round(float(z), 3) for z in seg[:, 2] if z_lo - 1e-6 <= z <= z_hi + 1e-6})
    for z in zs:
        layer = seg[(np.abs(seg[:, 2] - z) < 1e-4) & (seg[:, 7] > 0)]
        by = {}
        for x0, y0, _, x1, y1, e, fi, _ in layer:
            f = clip_fraction(x0, y0, x1, y1, box)
            if f <= 0:
                continue
            length = math.hypot(x1 - x0, y1 - y0)
            name = features[int(fi)]
            d = by.setdefault(name, dict(volume=0.0, length=0.0, along_x=0.0, full_volume=0.0, full_length=0.0))
            d['volume'] += e * FILAMENT_AREA * f
            d['length'] += length * f
            d['along_x'] += abs(x1 - x0) * f
            d['full_volume'] += e * FILAMENT_AREA
            d['full_length'] += length
        total = sum(d['volume'] for d in by.values())
        out.append(dict(print_z_mm=z, fill_fraction=round(total / (area * LAYER), 2),
                        features={k: dict(share_of_fill=round(d['volume'] / total, 2) if total else 0,
                                          bead_section_mm2=round(d['full_volume'] / d['full_length'], 4),
                                          share_of_length_along_x=round(d['along_x'] / max(d['length'], 1e-9), 2))
                                  for k, d in sorted(by.items(), key=lambda kv: -kv[1]['volume'])}))
    return out


def slice_grip():
    name = 'adjustable_crimp_b'
    stl = V18 / 'print' / f'{name}.stl'
    folder = WORK / 'slice_grip_flat_sup'
    settings = make_settings(folder, stl, 'Bambu Lab A1 0.4 nozzle', '0.20mm Standard @BBL A1', 'Generic PETG @BBL A1', SUPPORT_ON)
    seed, mesh, offset = make_seed(folder, name, stl, settings)
    out = folder / 'out'
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob('*'):
        old.unlink()
    result = native([seed, '--arrange', '0', '--slice', '0', '--debug', '2', '--outputdir', out], done_file=out / 'result.json')
    native_result = json.loads((out / 'result.json').read_text(encoding='utf-8'))
    gcode = out / 'plate_1.gcode'
    assert native_result['return_code'] == 0 and gcode.exists(), native_result.get('error_string')
    header, features, seg = parse_gcode(gcode)
    assembly = trimesh.load_mesh(V18 / 'assembly' / f'{name}.stl')
    # print STL = assembly STL with its XY bounding box centred and its lowest point at Z = 0; bed = print + offset
    shift = np.array([(assembly.bounds[0][0] + assembly.bounds[1][0]) / 2,
                      (assembly.bounds[0][1] + assembly.bounds[1][1]) / 2, assembly.bounds[0][2]])
    to_bed = lambda x, y: (x - shift[0] + offset[0], y - shift[1] + offset[1])
    hx = P['index_tooth_half_x_mm']
    windows = {}
    for (ly, h), label in zip(TEETH, ('tooth_1_footprint', 'tooth_2_footprint')):
        yc = DEFAULT_B + ly
        (xa, ya), (xb, yb) = to_bed(-hx, yc - TOOTH_T / 2), to_bed(hx, yc + TOOTH_T / 2)
        windows[label] = (xa, xb, ya, yb)
    yc = DEFAULT_B + (TEETH[0][0] + TEETH[1][0]) / 2
    (xa, ya), (xb, yb) = to_bed(-hx, yc - 2.0), to_bed(hx, yc + 2.0)
    windows['channel_roof_between_the_teeth'] = (xa, xb, ya, yb)
    roof_print_z = ROOF - shift[2]
    report = dict(what='Grip B flat on the bed, supports on (normal auto), Bambu Lab A1, 0.20 mm Standard, Generic PETG. '
                       'Extrusions clipped to each window, layer by layer. print_z is the top of the layer. '
                       f'The channel roof (the tooth root plane) is at print Z {roof_print_z:.1f}; the first roof layer '
                       f'is print Z {roof_print_z + LAYER:.1f}.',
                  slicer=dict(return_code=native_result['return_code'], note=result.stdout,
                              warning=native_result['sliced_plates'][0].get('warning_message', '')),
                  settings={k: header.get(k) for k in (
                      'printer_model', 'print_settings_id', 'filament_settings_id', 'layer_height', 'wall_loops',
                      'top_shell_layers', 'bottom_shell_layers', 'sparse_infill_density', 'thick_bridges', 'bridge_flow',
                      'bridge_speed', 'bridge_no_support', 'overhang_fan_speed', 'overhang_fan_threshold',
                      'fan_min_speed', 'fan_max_speed', 'fan_cooling_layer_time', 'slow_down_layer_time',
                      'nozzle_temperature', 'support_top_z_distance', 'support_type', 'enable_support',
                      'line_width', 'inner_wall_line_width', 'outer_wall_line_width', 'internal_solid_infill_line_width')},
                  windows_bed_mm={k: [round(float(v), 2) for v in w] for k, w in windows.items()},
                  layers={k: window_layers(seg, features, w, roof_print_z - 3.4, roof_print_z + 1.0) for k, w in windows.items()})
    (WORK / 'grip_slice_root.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
    print(json.dumps(report['slicer'], indent=1))
    print(json.dumps(report['settings'], indent=1))
    for k, layers in report['layers'].items():
        print('\n' + k, report['windows_bed_mm'][k])
        for row in layers:
            parts = ', '.join(f"{n} {d['share_of_fill']:.2f} (bead {d['bead_section_mm2']:.3f} mm2, along X {d['share_of_length_along_x']:.2f})"
                              for n, d in row['features'].items())
            print(f"  z {row['print_z_mm']:5.2f}  fill {row['fill_fraction']:4.2f}  {parts}")


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else ''
    if what == 'rocked':
        rocked()
    elif what == 'slice':
        slice_grip()
    else:
        raise SystemExit('usage: python verify_C1.py rocked | slice')
