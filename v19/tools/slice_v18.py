"""Slice the five v18 print STLs with the Bambu Studio command line, one part per plate.

Review tool only: it reads v18/print/*.stl and writes next to itself. Nothing is sent to a printer.
Adapted from v17/bambu/build_bambu_package.py and check_slice_supports.py.

    python slice_v18.py                 # every run in RUNS
    python slice_v18.py a1_std_nosup    # one run

Outputs
    runs/<run>/<part>/result.json       the slicer's own result (warnings, times, filament)
    runs/<run>/<part>/summary.json      parsed from the G-code: footprint, margin, supports by region
    slice_summary.json                  every summary in one file
    work/                               seed projects and G-code (large, not committed)
"""
from pathlib import Path
import json
import re
import subprocess
import sys
import time
import zipfile
import xml.etree.ElementTree as ET
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
WORK = HERE / 'work'
EXE = Path(r'C:\Program Files\Bambu Studio\bambu-studio.exe')
PROFILES = EXE.parent / 'resources' / 'profiles' / 'BBL'
CORE = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
BAMBU = 'http://schemas.bambulab.com/package/2021'
REL = 'http://schemas.openxmlformats.org/package/2006/relationships'
BED = 256.0
PARTS = ['compact_frame_a', 'compact_frame_b', 'low_captured_sled', 'adjustable_crimp_a', 'adjustable_crimp_b']
FILAMENT_AREA = np.pi * (1.75 / 2) ** 2
LAYER = 0.2

SUPPORT_ON = dict(enable_support='1', support_type='normal(auto)', support_on_build_plate_only='0')
RUNS = {
    # name: machine, process, filament, process overrides, parts
    'a1_std_nosup': ('Bambu Lab A1 0.4 nozzle', '0.20mm Standard @BBL A1', 'Generic PETG @BBL A1', {}, PARTS),
    'a1_std_sup': ('Bambu Lab A1 0.4 nozzle', '0.20mm Standard @BBL A1', 'Generic PETG @BBL A1', SUPPORT_ON, PARTS),
    'a1_strength_nosup': ('Bambu Lab A1 0.4 nozzle', '0.20mm Strength @BBL A1', 'Generic PETG @BBL A1', {}, PARTS),
    'p1s_std_nosup': ('Bambu Lab P1S 0.4 nozzle', '0.20mm Standard @BBL X1C', 'Generic PETG', {}, PARTS),
    # The strength review's alternative: the grip on its side, device X vertical, one side face on the bed.
    # v18's crimp bar is 78 mm wide on an 80 mm base, so here the bar end hangs 1 mm above the bed.
    # Support regions for these two runs are in print coordinates, not assembly coordinates.
    'a1_std_nosup_grip_on_side': ('Bambu Lab A1 0.4 nozzle', '0.20mm Standard @BBL A1', 'Generic PETG @BBL A1', {}, ['adjustable_crimp_a']),
    'a1_std_sup_grip_on_side': ('Bambu Lab A1 0.4 nozzle', '0.20mm Standard @BBL A1', 'Generic PETG @BBL A1', SUPPORT_ON, ['adjustable_crimp_a']),
}


def find_v18():
    for parent in HERE.parents:
        if (parent / 'v18' / 'model.json').exists():
            return parent / 'v18'
    raise SystemExit('v18/model.json not found above this script')


V18 = find_v18()


class Finished:
    def __init__(self, returncode, note=''):
        self.returncode, self.stdout, self.stderr = returncode, note, ''


def native(argv, timeout=1200, done_file=None):
    """Run the Bambu Studio CLI. It prints nothing here, and it sometimes hangs on exit after writing its
    output (seen once on the sled, 2026-12-03), so stop waiting shortly after done_file is complete."""
    process = subprocess.Popen([str(EXE), *map(str, argv)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               stdin=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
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
    # Bambu Studio 2.x keeps the machine start, end and layer-change G-code in separate template files.
    # Without them the slice silently falls back to a generic start G-code (v17's script had this gap).
    for include in result.pop('include', None) or []:
        template = flatten_profile(include)
        for key, value in template.items():
            if key not in ('name', 'type', 'from', 'instantiation', 'setting_id'):
                result[key] = value
    return result


def make_settings(run, machine, process, filament, overrides):
    folder = WORK / run
    folder.mkdir(parents=True, exist_ok=True)
    paths = {}
    for kind, name in (('machine', machine), ('process', process), ('filament', filament)):
        settings = flatten_profile(name)
        if kind in ('machine', 'process'):
            settings['curr_bed_type'] = 'Textured PEI Plate'
        if kind == 'process':
            # Straight moves only, so the G-code bounds below are exact. No effect on the print.
            settings['enable_arc_fitting'] = '0'
            settings.update(overrides)
        paths[kind] = folder / f'flattened_{kind}.json'
        paths[kind].write_text(json.dumps(settings, indent=2), encoding='utf-8')
    probe = folder / 'native_profile_template.3mf'
    probe.unlink(missing_ok=True)
    result = native(['--load-settings', f"{paths['machine']};{paths['process']}", '--load-filaments', paths['filament'],
                     V18 / 'print' / 'adjustable_crimp_a.stl', '--export-3mf', probe], done_file=probe)
    assert result.returncode == 0 and probe.exists(), (run, result.returncode, result.stdout[-800:], result.stderr[-800:])
    with zipfile.ZipFile(probe) as z:
        settings = json.loads(z.read('Metadata/project_settings.config'))
    assert settings['printable_area'] == ['0x0', '256x0', '256x256', '0x256'], settings['printable_area']
    assert settings['filament_type'] == ['PETG'] and float(settings['layer_height']) == 0.2
    assert settings['nozzle_diameter'] == ['0.4']
    assert 'Draw the first line' not in settings['machine_start_gcode'] and len(settings['machine_start_gcode']) > 2000, \
        'generic start G-code: the machine template was not merged'
    for key, value in overrides.items():
        assert settings[key] == value, (key, settings[key])
    settings['curr_bed_type'] = 'Textured PEI Plate'
    return settings


def make_seed(run, name, settings):
    """A one-object, one-plate project with the part centred on the 256 mm bed, as exported (no rotation)."""
    ET.register_namespace('', CORE)
    ET.register_namespace('BambuStudio', BAMBU)
    mesh = trimesh.load_mesh(V18 / 'print' / f'{name}.stl')
    assert mesh.is_watertight and len(mesh.split()) == 1
    if run.endswith('_on_side'):
        # Device X up: rotate 90 degrees about Y, then put the long (pull) axis along bed Y.
        mesh.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    lo, hi = mesh.bounds
    offset = np.array([BED / 2 - (lo[0] + hi[0]) / 2, BED / 2 - (lo[1] + hi[1]) / 2, -lo[2]])
    model = ET.Element(f'{{{CORE}}}model', {'unit': 'millimeter', 'xml:lang': 'en-US'})
    for key, value in [('Application', 'BambuStudio-02.08.02.61'), ('BambuStudio:3mfVersion', '1'),
                       ('Title', f'Crimp Battle v18 review slice - {name}')]:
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
    seed = WORK / run / f'{name}_seed.3mf'
    xml = lambda root: ET.tostring(root, encoding='utf-8', xml_declaration=True)
    with zipfile.ZipFile(seed, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', xml(types))
        z.writestr('_rels/.rels', xml(rels))
        z.writestr('3D/3dmodel.model', xml(model))
        z.writestr('Metadata/model_settings.config', xml(config))
        z.writestr('Metadata/project_settings.config', json.dumps(settings, indent=2))
    return seed, mesh, offset


def parse_gcode(path):
    """Every extruding straight move as [x0,y0,z,x1,y1,e_mm, feature index], plus the header comments."""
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
                elif not in_print:
                    if ' = ' in line:
                        key, _, value = line[1:].partition(' = ')
                        header.setdefault('cfg ' + key.strip(), value.strip())
                    else:
                        for key, value in re.findall(r'(model printing time|total estimated time|total layer number|total filament weight \[g\] ?): *([^;\n]+)', line):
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


def cluster_cells(cells):
    """Connected groups of occupied XY grid cells (8-neighbour)."""
    cells = set(cells)
    groups = []
    while cells:
        stack = [cells.pop()]
        group = []
        while stack:
            c = stack.pop()
            group.append(c)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (c[0] + dx, c[1] + dy)
                    if n in cells:
                        cells.remove(n)
                        stack.append(n)
        groups.append(group)
    return groups


def summarise(run, name, mesh, offset, result, gcode, assembly_shift):
    header, features, seg = parse_gcode(gcode)
    # G-code coordinates are bed coordinates minus the extruder offset (0x2 on the X1/P1 machines, 0x0 on the A1).
    ex = [float(v) for v in (header.get('cfg extruder_offset') or '0x0').split(',')[0].split('x')]
    seg[:, [0, 3]] += ex[0]
    seg[:, [1, 4]] += ex[1]
    plate = result['sliced_plates'][0]
    vol = lambda mask: float(seg[mask, 5].sum() * FILAMENT_AREA)
    by_feature = {f: round(vol(seg[:, 6] == i) / 1000, 3) for i, f in enumerate(features)}
    printing = seg[:, 7] > 0
    is_support = np.array([features[int(i)].startswith('Support') for i in seg[:, 6]]) if len(seg) else np.zeros(0, bool)
    is_custom = np.array([features[int(i)] in ('Custom',) for i in seg[:, 6]]) if len(seg) else np.zeros(0, bool)
    part_like = printing & ~is_custom
    pts = np.vstack([seg[part_like][:, [0, 1]], seg[part_like][:, [3, 4]]])
    # Extrusion centrelines; the bead is about half a line width wider on each side.
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    margins = dict(left=float(lo[0]), right=float(BED - hi[0]), front=float(lo[1]), back=float(BED - hi[1]))
    # Start-up moves that extrude on the bed itself, before the first layer (the purge line).
    outside = seg[~printing]
    on_bed = (outside[:, [0, 1, 3, 4]].min(axis=1) >= 0) & (outside[:, [0, 1, 3, 4]].max(axis=1) <= BED) & (outside[:, 2] < 1.5)
    startup = None
    mesh_lo, mesh_hi = mesh.bounds[0] + offset, mesh.bounds[1] + offset
    if on_bed.any():
        o = outside[on_bed]
        op = np.vstack([o[:, [0, 1]], o[:, [3, 4]]])
        gap = np.maximum(np.maximum(mesh_lo[:2] - op.max(axis=0), op.min(axis=0) - mesh_hi[:2]), 0)
        startup = dict(xy_min=op.min(axis=0).round(2).tolist(), xy_max=op.max(axis=0).round(2).tolist(),
                       volume_cm3=round(float(o[:, 5].sum() * FILAMENT_AREA) / 1000, 3),
                       gap_to_part_bounding_box_mm=round(float(np.hypot(*gap)), 2))
    regions = []
    sup = seg[is_support & printing]
    if len(sup):
        cell = 1.0
        # Sample along every support move, so long straight moves fill every cell they cross.
        length = np.hypot(sup[:, 3] - sup[:, 0], sup[:, 4] - sup[:, 1])
        steps = np.maximum(2, np.ceil(length / 0.5).astype(int) + 1)
        which = np.repeat(np.arange(len(sup)), steps)
        frac = np.concatenate([np.linspace(0, 1, n) for n in steps])
        px = sup[which, 0] + frac * (sup[which, 3] - sup[which, 0])
        py = sup[which, 1] + frac * (sup[which, 4] - sup[which, 1])
        pz = sup[which, 2]
        pv = sup[which, 5] * FILAMENT_AREA / steps[which]
        cells = {}
        for cx, cy, z, v, x, y in zip(np.floor(px / cell).astype(int), np.floor(py / cell).astype(int), pz, pv, px, py):
            c = cells.setdefault((int(cx), int(cy)), [z, z, 0.0, x, x, y, y])
            c[0], c[1], c[2] = min(c[0], z), max(c[1], z), c[2] + v
            c[3], c[4], c[5], c[6] = min(c[3], x), max(c[4], x), min(c[5], y), max(c[6], y)
        # A column lands on the bed if it starts in the first layer, otherwise on the part at that height.
        # Group columns by where they land, so a support that spans the bed and the part is split.
        for landing in ('bed', 'part'):
            chosen = {k: v for k, v in cells.items() if (v[0] <= 0.31) == (landing == 'bed')}
            for group in cluster_cells(chosen.keys()):
                g = np.array([chosen[k] for k in group])
                lo_xy = np.array([g[:, 3].min(), g[:, 5].min()]) - offset[:2] + assembly_shift[:2]
                hi_xy = np.array([g[:, 4].max(), g[:, 6].max()]) - offset[:2] + assembly_shift[:2]
                regions.append(dict(
                    lands_on=landing,
                    assembly_x_mm=[round(float(lo_xy[0]), 1), round(float(hi_xy[0]), 1)],
                    assembly_y_mm=[round(float(lo_xy[1]), 1), round(float(hi_xy[1]), 1)],
                    first_support_layer_print_z_mm=[round(float(g[:, 0].min()), 2), round(float(g[:, 0].max()), 2)],
                    lands_at_assembly_z_mm=None if landing == 'bed' else round(float(np.median(g[:, 0])) - LAYER + float(assembly_shift[2]), 2),
                    top_print_z_mm=round(float(g[:, 1].max()), 2),
                    supports_surface_at_assembly_z_mm=round(float(g[:, 1].max()) + float(assembly_shift[2]), 2),
                    volume_cm3=round(float(g[:, 2].sum()) / 1000, 3)))
        regions = [r for r in regions if r['volume_cm3'] >= 0.002]
        regions.sort(key=lambda r: -r['volume_cm3'])
    support_cm3 = round(sum(v for f, v in by_feature.items() if f.startswith('Support')), 3)
    is_brim = np.array([features[int(i)] in ('Brim', 'Skirt') for i in seg[:, 6]]) if len(seg) else np.zeros(0, bool)
    body = part_like & ~is_brim & ~is_support
    body_pts = np.vstack([seg[body][:, [0, 1]], seg[body][:, [3, 4]]])
    summary = dict(
        run=run, part=name,
        slicer_return_code=result['return_code'], slicer_error_string=result['error_string'],
        warning_message=plate.get('warning_message', ''),
        mesh_footprint_mm=[round(float(v), 3) for v in mesh.extents[:2]], mesh_height_mm=round(float(mesh.extents[2]), 3),
        mesh_bed_bounds_mm=[mesh_lo[:2].round(3).tolist(), mesh_hi[:2].round(3).tolist()],
        mesh_margin_to_bed_edge_mm=dict(left=round(float(mesh_lo[0]), 3), right=round(float(BED - mesh_hi[0]), 3),
                                        front=round(float(mesh_lo[1]), 3), back=round(float(BED - mesh_hi[1]), 3)),
        printed_centreline_bounds_mm=[lo.round(3).tolist(), hi.round(3).tolist()],
        printed_centreline_margin_mm={k: round(v, 3) for k, v in margins.items()},
        part_only_centreline_bounds_mm=[body_pts.min(axis=0).round(3).tolist(), body_pts.max(axis=0).round(3).tolist()],
        slicer_added_brim_cm3=round(sum(v for f, v in by_feature.items() if f in ('Brim', 'Skirt')), 3),
        startup_purge_outside_part=startup,
        layers=int(header.get('total layer number', 0)),
        model_print_time=header.get('model printing time'), total_estimated_time=header.get('total estimated time'),
        slicer_prediction_s=round(plate['total_predication']), slicer_model_prediction_s=round(plate['main_predication']),
        filament_g=round(plate['filaments'][0]['total_used_g'], 2), filament_main_g=round(plate['filaments'][0]['main_used_g'], 2),
        feature_times_s={k: round(v, 1) for k, v in plate['feature_type_times'].items()},
        volume_by_feature_cm3=by_feature, support_volume_cm3=support_cm3,
        support_g=round(support_cm3 * 1.27, 2),
        support_regions=regions,
        support_landing=dict(regions_on_bed=sum(1 for r in regions if r['lands_on'] == 'bed'),
                             regions_on_part=sum(1 for r in regions if r['lands_on'] == 'part'),
                             volume_on_bed_cm3=round(sum(r['volume_cm3'] for r in regions if r['lands_on'] == 'bed'), 3),
                             volume_on_part_cm3=round(sum(r['volume_cm3'] for r in regions if r['lands_on'] == 'part'), 3)),
        settings={k: header.get('cfg ' + k) for k in ('printer_model', 'filament_settings_id', 'print_settings_id', 'layer_height',
                  'wall_loops', 'sparse_infill_density', 'elefant_foot_compensation', 'enable_support', 'support_type',
                  'support_threshold_angle', 'support_top_z_distance', 'support_object_xy_distance', 'brim_type', 'brim_width',
                  'bed_exclude_area', 'extruder_offset', 'nozzle_temperature', 'textured_plate_temp', 'curr_bed_type',
                  'filament_max_volumetric_speed')})
    return summary


def run_one(run):
    machine, process, filament, overrides, parts = RUNS[run]
    settings = make_settings(run, machine, process, filament, overrides)
    summaries = []
    for name in parts:
        seed, mesh, offset = make_seed(run, name, settings)
        out = WORK / run / name
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob('*'):
            old.unlink()
        start = time.monotonic()
        result = native([seed, '--arrange', '0', '--slice', '0', '--debug', '2', '--outputdir', out], done_file=out / 'result.json')
        elapsed = time.monotonic() - start
        keep = HERE / 'runs' / run / name
        keep.mkdir(parents=True, exist_ok=True)
        (keep / 'cli.log').write_text(f'exit {result.returncode} after {elapsed:.0f} s. {result.stdout}\n'
                                     'The Bambu Studio CLI writes nothing to stdout or stderr on this installation; see result.json.\n',
                                     encoding='utf-8')
        result_path = out / 'result.json'
        if not result_path.exists():
            summaries.append(dict(run=run, part=name, slicer_return_code=result.returncode, failed=True))
            print(run, name, 'NO RESULT', result.returncode, flush=True)
            continue
        native_result = json.loads(result_path.read_text(encoding='utf-8'))
        (keep / 'result.json').write_text(json.dumps(native_result, indent=1), encoding='utf-8')
        gcode = out / 'plate_1.gcode'
        if native_result['return_code'] != 0 or not gcode.exists():
            summaries.append(dict(run=run, part=name, slicer_return_code=native_result['return_code'],
                                  slicer_error_string=native_result.get('error_string'), failed=True))
            print(run, name, 'SLICE FAILED', native_result.get('error_string'), flush=True)
            continue
        assembly = trimesh.load_mesh(V18 / 'assembly' / f'{name}.stl')
        # print STL = assembly STL moved so its XY bounding box is centred and its lowest point is Z=0.
        shift = np.array([(assembly.bounds[0][0] + assembly.bounds[1][0]) / 2,
                          (assembly.bounds[0][1] + assembly.bounds[1][1]) / 2, assembly.bounds[0][2]])
        # Support regions go bed -> print STL coordinates (minus offset), then to assembly coordinates (plus shift).
        if run.endswith('_on_side'):
            shift = np.array([(mesh.bounds[0][0] + mesh.bounds[1][0]) / 2, (mesh.bounds[0][1] + mesh.bounds[1][1]) / 2, 0.0])
        summary = summarise(run, name, mesh, offset, native_result, gcode, shift)
        summary['slice_wall_seconds'] = round(elapsed)
        summary['cli_note'] = result.stdout
        (keep / 'summary.json').write_text(json.dumps(summary, indent=1), encoding='utf-8')
        summaries.append(summary)
        print(run, name, summary['total_estimated_time'], summary['filament_g'], 'g support', summary['support_volume_cm3'],
              'cm3 warning:', repr(summary['warning_message']), flush=True)
    return summaries


def main():
    runs = sys.argv[1:] or list(RUNS)
    path = HERE / 'slice_summary.json'
    everything = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    for run in runs:
        everything[run] = run_one(run)
        path.write_text(json.dumps(everything, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
