"""Printability measurements on v18's exported meshes. Read only: writes measure_v18.json next to itself.

    python measure_v18.py

Sections
    print_parts     per print STL: bed contact, layer-by-layer unsupported material (islands, cantilevers, bridges),
                    features narrower than one and two 0.42 mm lines, downward faces
    bed_fit         frame half footprint margin on a 256 mm bed against rotation about Z
    clearances      free travel of each mating pair in each direction, by moving one exported assembly mesh
                    until it overlaps the other
"""
from pathlib import Path
import json
import math
import numpy as np
import trimesh
from manifold3d import Manifold, Mesh, CrossSection

HERE = Path(__file__).resolve().parent
PARTS = ['compact_frame_a', 'compact_frame_b', 'low_captured_sled', 'adjustable_crimp_a', 'adjustable_crimp_b']
LAYER = 0.2
LINE = 0.42
BED = 256.0


def find_v18():
    for parent in HERE.parents:
        if (parent / 'v18' / 'model.json').exists():
            return parent / 'v18'
    raise SystemExit('v18/model.json not found above this script')


V18 = find_v18()


def load(folder, name):
    t = trimesh.load_mesh(V18 / folder / f'{name}.stl', process=True)
    m = Manifold(Mesh(np.asarray(t.vertices, dtype=np.float32), np.asarray(t.faces, dtype=np.uint32)))
    assert str(m.status()) == 'Error.NoError' and m.volume() > 0, (name, m.status())
    return t, m


def box3(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def reach(piece, support, limit=40.0):
    """Largest distance from any point of piece to the support region (0.05 mm resolution)."""
    if (piece - support.offset(limit)).area() > 1e-4:
        return limit
    lo, hi = 0.0, limit
    while hi - lo > 0.05:
        mid = (lo + hi) / 2
        if (piece - support.offset(mid)).area() > 1e-4:
            lo = mid
        else:
            hi = mid
    return round(hi, 2)


def print_part(name):
    t, m = load('print', name)
    assembly, _ = load('assembly', name)
    shift = np.array([(assembly.bounds[0][0] + assembly.bounds[1][0]) / 2, (assembly.bounds[0][1] + assembly.bounds[1][1]) / 2,
                      assembly.bounds[0][2]])
    to_assembly = lambda b: dict(x=[round(float(b[0] + shift[0]), 2), round(float(b[2] + shift[0]), 2)],
                                 y=[round(float(b[1] + shift[1]), 2), round(float(b[3] + shift[1]), 2)])
    out = dict(part=name, print_extents_mm=[round(float(v), 3) for v in t.extents], volume_cm3=round(float(t.volume) / 1000, 2),
               print_to_assembly_shift_mm=shift.round(3).tolist())
    # Bed contact: the true flat underside, and what the first 0.2 mm layer covers.
    tri = t.triangles
    on_bed = (np.abs(tri[:, :, 2]).max(axis=1) < 1e-4) & (t.face_normals[:, 2] < -0.999)
    first = m.slice(LAYER / 2)
    out['bed_contact'] = dict(flat_underside_area_mm2=round(float(t.area_faces[on_bed].sum()), 1),
                              first_layer_area_mm2=round(first.area(), 1), first_layer_islands=len(first.decompose()),
                              bounding_rectangle_area_mm2=round(float(t.extents[0] * t.extents[1]), 1))
    # Downward faces above the bed, by how far they lean from horizontal.
    nz = t.face_normals[:, 2]
    zc = tri[:, :, 2].mean(axis=1)
    above = zc > 0.02
    down = {}
    for label, sel in (('flat_ceiling_0_to_5_deg', nz < -0.9962), ('overhang_5_to_30_deg', (nz >= -0.9962) & (nz < -0.866)),
                       ('overhang_30_to_45_deg', (nz >= -0.866) & (nz < -0.7071))):
        mask = sel & above
        rows = {}
        for z, a in zip(np.round(tri[mask][:, :, 2].min(axis=1), 1) if mask.any() else [], t.area_faces[mask]):
            rows[float(z)] = rows.get(float(z), 0.0) + float(a)
        down[label] = dict(total_area_mm2=round(float(t.area_faces[mask].sum()), 1),
                           area_by_lowest_print_z_mm={f'{z:g}': round(a, 1) for z, a in sorted(rows.items()) if a > 0.5})
    out['downward_faces'] = down
    # Layer by layer: what has nothing, or too little, under it.
    layers = int(round(float(t.extents[2]) / LAYER))
    prev = None
    unsupported = []
    thin = []
    for k in range(layers):
        z = (k + 0.5) * LAYER
        cur = m.slice(z)
        if prev is not None:
            fresh = cur - prev.offset(0.02)
            for piece in fresh.decompose():
                if piece.area() < 0.05:
                    continue
                touching = (piece.offset(0.06) ^ prev).area() > 1e-4
                r = reach(piece, prev)
                if r < 0.6 and touching:
                    continue  # ordinary sloped wall: less than about one and a half line widths per layer
                unsupported.append(dict(print_z_mm=round(z - LAYER / 2, 2), assembly_z_mm=round(float(z - LAYER / 2 + shift[2]), 2),
                                        kind='island' if not touching else 'overhang_or_bridge', area_mm2=round(piece.area(), 2),
                                        max_distance_to_material_below_mm=r, **to_assembly(piece.bounds())))
        for width, label in ((LINE, 'under_one_line'), (2 * LINE, 'under_two_lines')):
            opened = cur.offset(-width / 2 + 0.005).offset(width / 2 - 0.005)
            for piece in (cur - opened.offset(0.01)).decompose():
                b = piece.bounds()
                length = max(b[2] - b[0], b[3] - b[1])
                if piece.area() < 0.02 or length < 1.0:
                    continue  # corner rounding of the opening, not a feature
                thin.append(dict(print_z_mm=round(z - LAYER / 2, 2), assembly_z_mm=round(float(z - LAYER / 2 + shift[2]), 2), kind=label,
                                 area_mm2=round(piece.area(), 3), length_mm=round(length, 2),
                                 mean_width_mm=round(piece.area() / length, 3), **to_assembly(b)))
        prev = cur

    def merge(rows, keys):
        """Collapse the same feature repeated on consecutive layers into one row with a Z range."""
        merged = []
        for row in rows:
            key = tuple(row[k] if not isinstance(row[k], list) else tuple(round(v, 0) for v in row[k]) for k in keys)
            for old in merged:
                if old['_key'] == key and abs(row['print_z_mm'] - old['print_z_to_mm'] - LAYER) < 1e-6:
                    old['print_z_to_mm'] = row['print_z_mm']
                    old['layers'] += 1
                    old['area_mm2'] = max(old['area_mm2'], row['area_mm2'])
                    break
            else:
                merged.append(dict(row, _key=key, print_z_to_mm=row['print_z_mm'], layers=1))
        for row in merged:
            del row['_key']
        return merged

    out['unsupported_by_layer'] = merge(unsupported, ('kind', 'x', 'y'))
    out['thin_features'] = merge(thin, ('kind', 'x', 'y'))
    return out


def bed_fit(name):
    t, _ = load('print', name)
    hull = trimesh.convex.hull_points(t.vertices[:, :2]) if hasattr(trimesh.convex, 'hull_points') else None
    pts = t.vertices[:, :2]
    rows = []
    for deg in range(0, 180, 5):
        a = math.radians(deg)
        r = pts @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
        w, h = np.ptp(r[:, 0]), np.ptp(r[:, 1])
        rows.append(dict(rotation_deg=deg, width_mm=round(float(w), 2), depth_mm=round(float(h), 2),
                         centred_margin_mm=round(float(min(BED - w, BED - h) / 2), 2)))
    best = max(rows, key=lambda r: r['centred_margin_mm'])
    return dict(part=name, as_exported=rows[0], best=best, all=rows)


def free_travel(moving, fixed, direction, limit=6.0):
    """How far moving can translate along direction before it overlaps fixed by more than 0.001 mm3."""
    d = np.asarray(direction, dtype=float)
    hit = lambda s: (moving.translate((d * s).tolist()) ^ fixed).volume() > 1e-3
    if hit(0.0):
        return 0.0
    # Step outwards first: a hook or a tooth can be passed completely, so the far end proves nothing.
    lo = 0.0
    hi = None
    for s in np.arange(0.05, limit + 1e-9, 0.05):
        if hit(float(s)):
            hi = float(s)
            break
        lo = float(s)
    if hi is None:
        return None
    while hi - lo > 0.005:
        mid = (lo + hi) / 2
        if hit(mid):
            hi = mid
        else:
            lo = mid
    return round(lo, 3)


def clearances():
    solids = {n: load('assembly', n)[1] for n in PARTS}
    a, b, sled = solids['compact_frame_a'], solids['compact_frame_b'], solids['low_captured_sled']
    grip_a, grip_b = solids['adjustable_crimp_a'], solids['adjustable_crimp_b']
    frame = a + b
    axes = {'+X': (1, 0, 0), '-X': (-1, 0, 0), '+Y': (0, 1, 0), '-Y': (0, -1, 0), '+Z': (0, 0, 1), '-Z': (0, 0, -1)}
    pairs = [('frame B against frame A (seam teeth)', b, a, ['+X', '-X', '+Y', '-Y']),
             ('sled against both frame halves (channel)', sled, frame, ['+X', '-X', '+Z', '-Z']),
             ('grip A against sled (rails, hook, teeth)', grip_a, sled, ['+X', '-X', '+Y', '-Y', '+Z', '-Z']),
             ('grip B against sled (rails, hook, teeth)', grip_b, sled, ['+X', '-X', '+Y', '-Y', '+Z', '-Z']),
             ('grip A against frame (channel lips)', grip_a, frame, ['+X', '-X']),
             # The same channel with the seam boss length (|Y| < 19) cut away, to separate the bosses from the channel's own fit.
             ('sled against the channel with the seam boss length removed', sled, frame - box3(-80, 80, -19, 19, -1, 40), ['+X', '-X'])]
    rows = []
    for label, moving, fixed, dirs in pairs:
        row = dict(pair=label, overlap_at_rest_mm3=round(float((moving ^ fixed).volume()), 4),
                   minimum_gap_mm=round(float(moving.min_gap(fixed, 3.0)), 4), free_travel_mm={})
        for key in dirs:
            row['free_travel_mm'][key] = free_travel(moving, fixed, axes[key])
        rows.append(row)
    # Vertical assembly: the sled is parked against the backup stop of half A while half B is lowered past its end.
    park = free_travel(sled, a, axes['-Y'], limit=60.0)
    parked = sled.translate([0, -park, 0])
    rows.append(dict(pair='sled parked against the backup stop of half A, half B then lowered past its end',
                     sled_travel_to_backup_stop_mm=park,
                     # Half B part-way down (3 mm up), so its floor is level with the sled: the gap the floor has to pass through.
                     sled_end_to_half_b_along_y_mm=free_travel(parked, b.translate([0, 0, 3.0]), axes['+Y']),
                     overlap_while_b_is_lowered_mm3=round(max(float((parked ^ b.translate([0, 0, float(h)])).volume()) for h in np.arange(0, 20.5, 0.5)), 4)))
    # Where the seam boss stands relative to the channel wall, read off a section through the channel.
    section = frame.slice(7.0)
    xs = np.concatenate([p[:, 0] for p in section.to_polygons()])
    ys = np.concatenate([p[:, 1] for p in section.to_polygons()])
    inner = (xs > 40) & (xs < 47)
    rows.append(dict(pair='channel wall at Z=7 (frame only)',
                     innermost_wall_x_mm=round(float(xs[inner].min()), 3),
                     innermost_wall_y_range_mm=[round(float(ys[inner & (xs < xs[inner].min() + 0.002)].min()), 2),
                                                round(float(ys[inner & (xs < xs[inner].min() + 0.002)].max()), 2)],
                     general_wall_x_mm=round(float(np.median(xs[inner & (np.abs(ys) > 30)])), 3)))
    return rows


def strips(section, axis, at, lo=-200.0, hi=200.0):
    """Material intervals of a 2D section along one line: axis='x' means the line Y=at, reported in X."""
    probe = CrossSection.square([hi - lo, 0.02]).translate([lo, at - 0.01]) if axis == 'x' else \
        CrossSection.square([0.02, hi - lo]).translate([at - 0.01, lo])
    rows = []
    for piece in (section ^ probe).decompose():
        b = piece.bounds()
        rows.append([round(float(b[0 if axis == 'x' else 1]), 3), round(float(b[2 if axis == 'x' else 3]), 3)])
    return sorted(rows)


def details():
    """Small features the findings quote, read off sections of the exported meshes (assembly coordinates)."""
    out = {}
    _, grip = load('assembly', 'adjustable_crimp_a')      # grip A at hold centre 55: local y = -(Y) - 55
    hook_y, plain_y = -(55 - 40.0), -(55 - 10.0)          # local y -40 (tail hook) and -10 (plain slot)
    rows = {}
    for z in (11.3, 11.5, 11.7, 11.9, 12.1, 12.3):
        s = grip.slice(z)
        rows[f'{z:g}'] = dict(print_z_mm=round(z - 11.2, 2), material_x_at_tail_hook=strips(s, 'x', hook_y),
                              material_x_at_plain_slot=strips(s, 'x', plain_y))
    out['grip_underside_sections_by_assembly_z'] = rows
    _, sled = load('assembly', 'low_captured_sled')
    rail = {}
    for z in (11.1, 12.0, 12.9, 13.1, 15.4):
        rail[f'{z:g}'] = [r for r in strips(sled.slice(z), 'x', 30.0) if 20 < (r[0] + r[1]) / 2 < 38]
    out['sled_rail_x_at_Y30_by_assembly_z'] = rail
    out['sled_rail_flank_angle_from_horizontal_deg'] = round(math.degrees(math.atan2(13.0 - 11.1, (rail['13.1'][0][1] - rail['11.1'][0][1]) or 1e-9)), 1)
    t, frame_a = load('assembly', 'compact_frame_a')
    wall = {}
    for z in (0.1, 0.3, 0.5, 0.9, 1.5, 7.0):
        s = frame_a.slice(z)
        wall[f'{z:g}'] = dict(thumb_wall_y_at_X90=strips(s, 'y', 90.0, -140, -100), thumb_wall_x_end_at_Y_minus128=strips(s, 'x', -128.0)[-1],
                              brace_y_at_X90=[r for r in strips(s, 'y', 90.0, -125, -60) if r[1] < -122.9 or r[0] > -122.9][:1])
    out['frame_a_thumb_wall_sections_by_z'] = wall
    # Seam tooth outline in plan and its corner angles, from half A at mid height.
    tooth = (frame_a.slice(10.0) ^ CrossSection.square([40, 10]).translate([40, 0.001]))
    corners = []
    for poly in tooth.to_polygons():
        n = len(poly)
        for i in range(n):
            a, b, c = poly[i - 1], poly[i], poly[(i + 1) % n]
            u, v = a - b, c - b
            ang = math.degrees(math.acos(float(np.clip(np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v)), -1, 1))))
            corners.append(dict(x=round(float(b[0]), 3), y=round(float(b[1]), 3), interior_angle_deg=round(ang, 1)))
    out['seam_tooth_a_outline_beyond_the_seam'] = corners
    _, frame_b = load('assembly', 'compact_frame_b')
    socket = (CrossSection.square([40, 10]).translate([40, 0.001]) - frame_b.slice(10.0))
    out['seam_socket_b_outline'] = [dict(x=round(float(p[0]), 3), y=round(float(p[1]), 3)) for poly in socket.to_polygons() for p in poly]
    return out


def main():
    out = dict(source='v18/print and v18/assembly STLs as exported', layer_mm=LAYER, line_width_mm=LINE,
               print_parts=[print_part(n) for n in PARTS],
               bed_fit=[bed_fit(n) for n in PARTS[:2]],
               clearances=clearances(), details=details())
    (HERE / 'measure_v18.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    for p in out['print_parts']:
        print(p['part'], p['print_extents_mm'], p['bed_contact'])
        for row in p['unsupported_by_layer']:
            print('   unsupported', row)
        for row in p['thin_features']:
            print('   thin', row)
        print('   down', json.dumps(p['downward_faces']))
    for r in out['bed_fit']:
        print(r['part'], 'as exported', r['as_exported'], 'best', r['best'])
    for r in out['clearances']:
        print(r)
    print(json.dumps(out['details'], indent=1))


if __name__ == '__main__':
    main()
