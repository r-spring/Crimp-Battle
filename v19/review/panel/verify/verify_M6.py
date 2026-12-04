"""verify_M6.py: measure skeptic M6 of the Crimp Battle v19 panel. Clusters K-35, K-39, K-41.

    python verify_M6.py K-35       measure one cluster (also K-39, K-41, and K-41b, a follow-up on what K-41
                                   found); each writes work/verify_M6/<name>.json
    python verify_M6.py assemble   format those result files into verify_M6.json and verify_M6.md

Reads v18's exported STL files, model.json and build.py in place and writes nothing there.
Written from scratch from the cluster files and v18's own files; no reviewer script or result was read.
Assembly coordinates, mm: X across, Y along the pull (player A at -Y, B at +Y), Z up from the table.
"Hold centre" is the Y distance of a grip's bar centre from the sled centre (v18 settings 50, 55, 60, 65).
"Local Y" is measured from the hold centre, positive toward that player's palm.
"""
import sys
import json
import math
import time
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold, Mesh
from shapely.geometry import Polygon, Point, LineString, box as rect
from shapely.ops import unary_union

HERE = Path(__file__).resolve()
SCRATCH = HERE.parents[1] / 'work' / 'verify_M6'
EPS_V = 0.01      # mm3. An overlap below this counts as clear (the threshold v18's own checks use).
RHO = 1.27        # g/cm3, the density the cluster states
G = 9.80665
PARTS = ['compact_frame_a', 'compact_frame_b', 'low_captured_sled', 'adjustable_crimp_a', 'adjustable_crimp_b']


def find_v18():
    for p in HERE.parents:
        if (p / 'v18' / 'assembly' / 'low_captured_sled.stl').is_file():
            return p / 'v18'
    raise SystemExit('v18 folder not found above ' + str(HERE))


V18 = find_v18()


def load(folder, name):
    return trimesh.load_mesh(V18 / folder / (name + '.stl'), process=True)


def solid(t):
    m = Manifold(Mesh(np.asarray(t.vertices, dtype=np.float32), np.asarray(t.faces, dtype=np.uint32)))
    assert str(m.status()) == 'Error.NoError', m.status()
    return m


def ov(a, b):
    return float((a ^ b).volume())


def groups(t, axis, sign, cos=0.999):
    """Faces whose outward normal is sign * axis, keyed by the coordinate of their plane."""
    idx = np.where(sign * t.face_normals[:, axis] > cos)[0]
    key = np.round(t.triangles[idx][:, :, axis].mean(axis=1), 4)
    return {float(k): idx[key == k] for k in np.unique(key)}


def region(t, idx, drop):
    """Union of the given faces projected along axis `drop` (a shapely geometry in the other two axes)."""
    keep = [a for a in range(3) if a != drop]
    polys = [Polygon(tri[:, keep]) for tri in t.triangles[idx]]
    return unary_union([p for p in polys if p.area > 1e-12])


def pieces(geom):
    if geom.is_empty:
        return []
    return list(geom.geoms) if hasattr(geom, 'geoms') else [geom]


def facing_plane(mov, sign, fix):
    """The outermost planar face of `mov` that looks along sign*Y, and the nearest planar face of `fix`
    that looks back at it and overlaps it in the XZ projection. Returns y_face, face, y_plane, plane."""
    gm = groups(mov, 1, sign)
    y_face = max(gm, key=lambda y: sign * y)
    face = region(mov, gm[y_face], 1)
    hits = []
    for y, idx in groups(fix, 1, -sign).items():
        if sign * (y - y_face) <= 0:
            continue
        reg = region(fix, idx, 1)
        if reg.intersection(face).area > 1e-6:
            hits.append((sign * (y - y_face), y, reg))
    hits.sort(key=lambda h: h[0])
    return y_face, face, hits[0][1], hits[0][2]


def save(name, data):
    SCRATCH.mkdir(parents=True, exist_ok=True)
    (SCRATCH / (name + '.json')).write_text(json.dumps(data, indent=1), encoding='utf-8')
    print('wrote', SCRATCH / (name + '.json'))


def rr(x, n=3):
    return None if x is None else round(float(x), n)


# ----------------------------------------------------------------------------------------- K-35
def k35():
    model = json.loads((V18 / 'model.json').read_text(encoding='utf-8'))
    settings = [float(v) for v in model['hold_positions_mm']]
    reach = [float(s['reach_mm']) for s in model['reach_settings']]
    win_model = [float(s['win_travel_mm']) for s in model['reach_settings']]
    default = {k: float(v) for k, v in model['hold_defaults'].items()}
    T = {n: load('assembly', n) for n in PARTS}
    S = {n: solid(T[n]) for n in PARTS}
    fixed = S['compact_frame_a'] + S['compact_frame_b']
    out = dict(settings=settings, reach=reach, model_win_travel=win_model, players={})
    for sign, L in ((1, 'b'), (-1, 'a')):
        o = 'a' if L == 'b' else 'b'
        f = T['compact_frame_' + L]
        g = T['adjustable_crimp_' + L]
        y_term, term, y_wall, wall = facing_plane(g, sign, f)
        patch = wall.intersection(term)
        ps = pieces(patch)
        upper = [p for p in ps if p.bounds[1] > 18.9]
        lower = [p for p in ps if p.bounds[1] <= 18.9]
        offset = sign * y_term - default[L]                       # terminal face ahead of the hold centre
        gaps = [sign * y_wall - (hp + offset) for hp in settings]  # sled centred
        # the stop by solids: every opposing setting, 0.001 mm before the stop; then 0.1 mm past it
        before, past_grip, past_all = [], [], []
        for hp, gap in zip(settings, gaps):
            own = S['adjustable_crimp_' + L].translate([0, sign * (hp - default[L]), 0])
            worst = 0.0
            for hq in settings:
                opp = S['adjustable_crimp_' + o].translate([0, -sign * (hq - default[o]), 0])
                mov = S['low_captured_sled'] + own + opp
                worst = max(worst, ov(mov.translate([0, sign * (gap - 0.001), 0]), fixed))
            before.append(worst)
            past_grip.append(ov(own.translate([0, sign * (gap + 0.1), 0]), S['compact_frame_' + L]) / 0.1)
            mov = S['low_captured_sled'] + own + S['adjustable_crimp_' + o]
            past_all.append(ov(mov.translate([0, sign * (gap + 0.1), 0]), fixed) / 0.1)
        # sled end against the backup stop
        y_end, _, y_stop, stop_reg = facing_plane(T['low_captured_sled'], sign, f)
        stop_centred = sign * (y_stop - y_end)
        # the pocket, at the middle of the gap of the exported setting
        y_mid = (y_term + y_wall) / 2

        def width(z):
            right = [x for x, idx in groups(f, 0, -1).items() if x > 0 and region(f, idx, 0).covers(Point(y_mid, z))]
            left = [x for x, idx in groups(f, 0, 1).items() if x < 0 and region(f, idx, 0).covers(Point(y_mid, z))]
            return (min(right) - max(left)) if right and left else None

        floors = [z for z, idx in groups(f, 2, 1).items() if region(f, idx, 2).covers(Point(0.0, y_mid))]
        zmax = float(f.vertices[:, 2].max())
        crest_y = float(np.mean(sign * f.vertices[f.vertices[:, 2] > zmax - 1e-5][:, 1]))
        crimp_top = float(g.vertices[:, 2].max())
        out['players'][L] = dict(
            terminal_face_y=y_term, terminal_face_local_y=offset, wall_plane_y=y_wall,
            wall_flat_bounds_x_z=[rr(v, 4) for v in wall.bounds], terminal_flat_bounds_x_z=[rr(v, 4) for v in term.bounds],
            terminal_flat_area=term.area, contact_area=patch.area,
            contact_upper=[dict(bounds_x_z=[rr(v, 4) for v in p.bounds], area=p.area) for p in upper],
            contact_lower_area=sum(p.area for p in lower), contact_lower_bounds_x_z=[[rr(v, 4) for v in p.bounds] for p in lower],
            gap_centred=gaps, model_minus_plane_gap=[w - gp for w, gp in zip(win_model, gaps)],
            overlap_0p001_before_stop_mm3=before, area_by_volume_grip_only=past_grip, area_by_volume_whole_assembly=past_all,
            sled_end_y=y_end, backup_stop_y=y_stop, backup_stop_bounds_x_z=[rr(v, 4) for v in stop_reg.bounds],
            sled_end_to_backup_stop_centred=stop_centred, sled_end_to_backup_stop_at_win=[stop_centred - gp for gp in gaps],
            pocket_width_between_lips_z13=width(13.0), pocket_width_below_lips_z7=width(7.0), pocket_side_walls_at_z20=width(20.0),
            floor_levels_under_pocket=sorted(floors), crest_z=zmax, crest_y=crest_y, crimp_top_z=crimp_top,
            bar_width=float(np.ptp(g.vertices[g.vertices[:, 2] > 19.0][:, 0])))
    b = out['players']['b']
    floor = max(z for z in b['floor_levels_under_pocket'] if z < 11)
    out['derived'] = dict(
        channel_floor_z=floor, pocket_depth=b['crimp_top_z'] - floor,
        crimp_top_below_wall_flat_top=b['wall_flat_bounds_x_z'][3] - b['crimp_top_z'],
        crimp_top_below_crest=b['crest_z'] - b['crimp_top_z'],
        flat_band_top_below_crimp_top=b['crimp_top_z'] - b['terminal_flat_bounds_x_z'][3],
        travel_inside_25mm=[min(gp, 25.0) for gp in b['gap_centred']],
        share_of_win_travel_inside_25mm=[min(gp, 25.0) / gp for gp in b['gap_centred']],
        nose25_win_travel=[gp - 25.0 for gp in b['gap_centred']], nose20_win_travel=[gp - 20.0 for gp in b['gap_centred']],
        nose25_sled_left_in_losers_half=[abs(b['sled_end_y']) - (gp - 25.0) for gp in b['gap_centred']])
    save('K-35', out)
    for L in ('b', 'a'):
        p = out['players'][L]
        print(L, 'wall', p['wall_plane_y'], 'terminal', p['terminal_face_y'], 'gaps', [rr(v, 4) for v in p['gap_centred']])
        print('  model-plane', [rr(v, 6) for v in p['model_minus_plane_gap']], 'before stop mm3', [rr(v, 5) for v in p['overlap_0p001_before_stop_mm3']])
        print('  contact', rr(p['contact_area'], 3), 'terminal flat', rr(p['terminal_flat_area'], 3), 'upper', p['contact_upper'], 'lower', rr(p['contact_lower_area'], 3))
        print('  by volume grip', [rr(v, 2) for v in p['area_by_volume_grip_only']], 'assembly', [rr(v, 2) for v in p['area_by_volume_whole_assembly']])
        print('  backup stop', p['backup_stop_y'], p['backup_stop_bounds_x_z'], 'at win', [rr(v, 4) for v in p['sled_end_to_backup_stop_at_win']])
        print('  widths', p['pocket_width_between_lips_z13'], p['pocket_width_below_lips_z7'], p['pocket_side_walls_at_z20'], 'floors', p['floor_levels_under_pocket'])
        print('  wall flat', p['wall_flat_bounds_x_z'], 'terminal flat', p['terminal_flat_bounds_x_z'], 'crest', p['crest_z'], p['crest_y'], 'crimp top', p['crimp_top_z'], 'bar width', p['bar_width'])
    print('derived', json.dumps(out['derived']))


# ----------------------------------------------------------------------------------------- K-39
def crossings_x(contours, x):
    ys = []
    for c in contours:
        c = np.asarray(c, dtype=float)
        d = np.roll(c, -1, axis=0)
        for (x0, y0), (x1, y1) in zip(c, d):
            if (x0 - x) * (x1 - x) < 0:
                ys.append(float(y0 + (y1 - y0) * (x - x0) / (x1 - x0)))
    return sorted(ys)


def k39():
    T = {n: load('assembly', n) for n in PARTS}
    TP = {n: load('print', n) for n in PARTS}
    vol = {n: float(TP[n].volume) for n in PARTS}
    mass = {n: vol[n] * RHO / 1000 for n in PARTS}
    total_g = sum(mass.values())
    W = total_g / 1000 * G
    cg = sum(T[n].volume * np.asarray(T[n].center_mass) for n in PARTS) / sum(T[n].volume for n in PARTS)
    out = dict(volume_mm3=vol, mass_g=mass, total_g=total_g, sum_of_rounded_g=sum(round(m, 1) for m in mass.values()),
               weight_N=W, centre_of_gravity=[float(v) for v in cg], halves={})
    for L, sign in (('a', -1), ('b', 1)):
        name = 'compact_frame_' + L
        tp = TP[name]
        tri = tp.triangles
        n = tp.face_normals
        ar = tp.area_faces
        zmin = tri[:, :, 2].min(axis=1)
        zmax = tri[:, :, 2].max(axis=1)
        flat = (zmax < 1e-6) & (n[:, 2] < -0.999)
        level_down = n[:, 2] < -0.999
        in_band = (zmax > 0.05) & (zmin < 4.9)                     # any part of the face inside Z 0.05 to 4.9
        horiz = level_down & in_band
        lean = (n[:, 2] < -1e-6) & ~level_down & in_band
        above = level_down & (zmin > 1e-6)
        h = dict(flat_area_z0=float(ar[flat].sum()), flat_faces=int(flat.sum()),
                 level_downward_faces_in_band=int(horiz.sum()), level_downward_area_in_band=float(ar[horiz].sum()),
                 lowest_level_downward_face_above_bed_z=float(zmin[above].min()) if above.any() else None,
                 sloped_downward_faces_in_band=int(lean.sum()), sloped_downward_area_in_band=float(ar[lean].sum()),
                 sloped_downward_plan_area=float((ar[lean] * -n[lean, 2]).sum()))
        if lean.any():
            v = tri[lean].reshape(-1, 3)
            h.update(sloped_z_range=[float(v[:, 2].min()), float(v[:, 2].max())], sloped_min_abs_x=float(np.abs(v[:, 0]).min()),
                     sloped_nz_range=[float(n[lean, 2].min()), float(n[lean, 2].max())])
        # the same face in assembly coordinates, as a plan polygon
        ta = T[name]
        tra = ta.triangles
        flat_a = (np.abs(tra[:, :, 2]).max(axis=1) < 1e-6) & (ta.face_normals[:, 2] < -0.999)
        poly = region(ta, np.where(flat_a)[0], 2)
        fv = tra[flat_a].reshape(-1, 3)
        y_end = sign * float((sign * fv[:, 1]).max())
        on_end = fv[np.abs(fv[:, 1] - y_end) < 1e-4]
        h.update(flat_area_assembly_polygon=float(poly.area), footprint_end_y=y_end,
                 footprint_end_line_x=[float(on_end[:, 0].min()), float(on_end[:, 0].max())])
        pockets = [('strip under the palm block', -50, 116, 50, 128), ('pad by the seam, +X', 16, 6, 46, 18),
                   ('pad by the seam, -X', -46, 6, -16, 18), ('strip under the thumb wall, +X', 61, 125, 111, 131),
                   ('strip under the thumb wall, -X', -111, 125, -61, 131)]
        rows = []
        for label, x0, y0, x1, y1 in pockets:
            ya, yb = sorted((sign * y0, sign * y1))
            R = rect(x0, ya, x1, yb)
            inside = float(R.intersection(poly).area)
            rim = float(poly.boundary.distance(R)) if poly.covers(R) else 0.0
            rows.append(dict(pocket=label, area=float(R.area), area_on_flat_face=inside, smallest_rim_to_edge_of_flat_face=rim))
        h['pad_pockets'] = rows
        h['pad_pocket_area'] = sum(r_['area'] for r_ in rows)
        h['pad_pocket_share_of_flat'] = h['pad_pocket_area'] / h['flat_area_z0']
        seg = LineString([(86.0, sign * 118.0), (86.0, sign * 136.0)]).intersection(poly)
        h['thumb_wall_flat_strip_at_x86'] = dict(width=float(seg.length), y=[float(seg.bounds[1]), float(seg.bounds[3])])
        cs = solid(ta).slice(0.1)
        ys = [y for y in crossings_x(cs.to_polygons(), 86.0) if 118 < sign * y < 136]
        h['section_z0p1'] = dict(area=float(cs.area()), thumb_wall_width_at_x86=float(max(ys) - min(ys)), y=[min(ys), max(ys)])
        # lever arm inputs
        g = T['adjustable_crimp_' + L]
        y_term, _, y_wall, _ = facing_plane(g, sign, ta)
        zmx = float(ta.vertices[:, 2].max())
        crest_y = float(np.mean(ta.vertices[ta.vertices[:, 2] > zmx - 1e-5][:, 1]))
        gf = groups(g, 1, -sign)                                   # faces looking at the opponent
        best = max(gf, key=lambda y: region(g, gf[y], 1).bounds[3])  # the one that reaches highest: the finger face
        fr = region(g, gf[best], 1)
        h.update(palm_wall_plane_y=y_wall, palm_crest_y=crest_y, palm_crest_z=zmx, frame_rear_y=sign * float((sign * ta.vertices[:, 1]).max()),
                 finger_face_y=best, finger_face_bounds_x_z=[rr(v, 4) for v in fr.bounds], terminal_face_y=y_term)
        out['halves'][L] = h
    # ---- statics, player B pulling (the device is mirror symmetric apart from the seam teeth)
    b = out['halves']['b']
    a = out['halves']['a']
    yb_end = b['footprint_end_y']
    ya_end = a['footprint_end_y']
    cgy = out['centre_of_gravity'][1]
    centre_exported = b['terminal_face_y'] - (b['terminal_face_y'] - b['finger_face_y']) / 2   # bar centre = hold centre
    far_offset = b['finger_face_y'] - centre_exported                                           # finger face from hold centre

    def lift(fy, palms):
        """Smallest upward force at Y = fy that takes one end of the footprint off the table.
        Rigid body, vertical forces only, table pushes up only. palms: (downward N, Y)."""
        own = (W * (cgy - ya_end) + sum(p * (y - ya_end) for p, y in palms)) / (fy - ya_end)    # pivot at A's end
        opp = (W * (yb_end - cgy) + sum(p * (yb_end - y) for p, y in palms)) / (yb_end - fy)    # pivot at B's end
        return (own, "puller's end rises") if own <= opp else (opp, "opponent's end rises")

    pulls = {'finger face, setting 50': 50 + far_offset, 'finger face, setting 65': 65 + far_offset,
             'bar centre, setting 50': 50.0, 'bar centre, setting 65': 65.0}
    palm_at = {'front wall plane': b['palm_wall_plane_y'], 'crest line': b['palm_crest_y'],
               'middle of the block': (b['palm_wall_plane_y'] + b['frame_rear_y']) / 2, 'rear edge': b['frame_rear_y']}
    table = []
    for case, pb, pa in (('no palm', 0, 0), ("puller's palm 100 N", 100, 0), ('both palms 100 N', 100, 100), ('both palms 190 N', 190, 190)):
        for pname, yp in palm_at.items():
            if pb == 0 and pname != 'crest line':
                continue
            palms = ([(pb, yp)] if pb else []) + ([(pa, -yp)] if pa else [])
            row = dict(case=case, palm_load_at=pname, palm_y=yp)
            for qname, fy in pulls.items():
                f, which = lift(fy, palms)
                row[qname] = dict(force_N=f, which=which, atan_deg_at_400N=math.degrees(math.atan(f / 400)),
                                  asin_deg_at_400N=math.degrees(math.asin(f / 400)) if f < 400 else None)
            table.append(row)
    out['lifting'] = dict(pull_points_y=pulls, palm_points_y=palm_at, table=table, whole_device_off_table_N=W)
    out['sliding'] = dict(no_palm=[0.2 * W, 0.4 * W], both_palms_100N=[0.2 * (W + 200), 0.4 * (W + 200)],
                          both_palms_100N_pads_cof_0p9_to_1p4=[0.9 * (W + 200), 1.4 * (W + 200)])
    save('K-39', out)
    print('volumes', {k: rr(v, 1) for k, v in vol.items()})
    print('mass g', {k: rr(v, 2) for k, v in mass.items()}, 'total', rr(total_g, 2), 'sum of rounded', rr(out['sum_of_rounded_g'], 1), 'W', rr(W, 3), 'cg', [rr(v, 3) for v in cg])
    for L in ('a', 'b'):
        h = out['halves'][L]
        print(L, json.dumps({k: (rr(v, 4) if isinstance(v, float) else v) for k, v in h.items() if k != 'pad_pockets'}))
        for r_ in h['pad_pockets']:
            print('   ', r_)
    for row in table:
        print(row['case'], '|', row['palm_load_at'], rr(row['palm_y'], 3), '|',
              ' | '.join('%s: %.2f N (%s, atan %.2f, asin %s)' % (q, row[q]['force_N'], row[q]['which'], row[q]['atan_deg_at_400N'],
                                                                 rr(row[q]['asin_deg_at_400N'], 2)) for q in pulls))
    print('sliding', json.dumps(out['sliding']))


# ----------------------------------------------------------------------------------------- K-41
def near(d, target, tol=1e-3):
    k = min(d, key=lambda z: abs(z - target))
    assert abs(k - target) < tol, (target, sorted(d))
    return k


def components(mask):
    """4-connected components of a boolean grid: label array and count."""
    lab = np.zeros(mask.shape, dtype=int)
    count = 0
    for i0, j0 in zip(*np.where(mask)):
        if lab[i0, j0]:
            continue
        count += 1
        stack = [(i0, j0)]
        lab[i0, j0] = count
        while stack:
            i, j = stack.pop()
            for a, c in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < mask.shape[0] and 0 <= c < mask.shape[1] and mask[a, c] and not lab[a, c]:
                    lab[a, c] = count
                    stack.append((a, c))
    return lab, count


def k41():
    t0 = time.perf_counter()
    T = {n: load('assembly', n) for n in PARTS}
    sl = T['low_captured_sled']
    g = T['adjustable_crimp_b']
    S_sl = solid(sl)
    S_g = solid(g)
    model = json.loads((V18 / 'model.json').read_text(encoding='utf-8'))
    hc0 = float(model['hold_defaults']['b'])               # hold centre of the exported grip
    out = {}
    # ---- sled: notches, rib, rails, in the +Y half
    up = groups(sl, 2, 1)
    lev = {z: region(sl, idx, 2) for z, idx in up.items()}
    out['sled_up_facing_levels'] = [dict(z=z, area=rr(lev[z].area, 3), pieces=len(pieces(lev[z]))) for z in sorted(lev)]

    def spans(z):
        return sorted([[rr(p.bounds[1], 4), rr(p.bounds[3], 4), rr(p.bounds[0], 4), rr(p.bounds[2], 4)]
                       for p in pieces(lev[near(lev, z)]) if p.centroid.y > 0])

    notch = spans(13.0)
    rib = spans(15.0)
    rail = spans(15.5)
    last_notch_end = max(s[1] for s in notch)
    v = sl.vertices
    beyond_rib = v[(np.abs(v[:, 0]) <= 15.5) & (v[:, 1] > last_notch_end + 1e-6)]
    beyond_rail = v[(np.abs(np.abs(v[:, 0]) - 29) <= 7.3) & (v[:, 1] > last_notch_end + 1e-6)]
    sn = sl.face_normals
    flank = (np.abs(sn[:, 1]) < 1e-3) & (sn[:, 2] < -0.5) & (np.abs(sn[:, 0]) > 0.3)
    fl = sl.triangles[flank].reshape(-1, 3)
    fl = fl[fl[:, 1] > 0]
    bridge = groups(sl, 1, 1)
    # the centre bridge's face toward +Y: the tall, broad one (the raised centre line also faces +Y but is 0.3 mm high)
    bridge_y = min((y for y in bridge if y > 0 and region(sl, bridge[y], 1).bounds[3] > 18 and region(sl, bridge[y], 1).area > 100), default=None)
    out['sled'] = dict(notches_y0_y1_x0_x1=notch, notch_centres=[rr((s[0] + s[1]) / 2, 4) for s in notch],
                       notch_widths=[rr(s[1] - s[0], 4) for s in notch], rib_top_lands_y0_y1_x0_x1=rib, rail_tops_y0_y1_x0_x1=rail,
                       rib_end_y=max(s[1] for s in rib), rail_end_y=max(s[1] for s in rail),
                       highest_point_on_rib_line_past_last_notch_z=float(beyond_rib[:, 2].max()),
                       highest_point_on_rail_lines_past_last_notch_z=float(beyond_rail[:, 2].max()),
                       rail_flank_y=[float(fl[:, 1].min()), float(fl[:, 1].max())], sled_end_y=float(v[:, 1].max()), bridge_face_y=bridge_y)
    # ---- grip (player B, exported at hold centre hc0)
    dn = groups(g, 2, -1)
    dlev = {z: region(g, idx, 2) for z, idx in dn.items()}
    out['grip_down_facing_levels'] = [dict(z=z, area=rr(dlev[z].area, 3), pieces=len(pieces(dlev[z])),
                                           local_y=[rr(dlev[z].bounds[1] - hc0, 4), rr(dlev[z].bounds[3] - hc0, 4)],
                                           x=[rr(dlev[z].bounds[0], 4), rr(dlev[z].bounds[2], 4)]) for z in sorted(dlev)]
    gn = g.face_normals
    lipf = (np.abs(gn[:, 1]) < 1e-3) & (gn[:, 2] > 0.5) & (np.abs(gn[:, 0]) > 0.3)
    lv = g.triangles[lipf].reshape(-1, 3)
    cm = np.asarray(g.center_mass)
    tail = float(g.vertices[:, 1].min()) - hc0
    front = float(g.vertices[:, 1].max()) - hc0
    lip = [float(lv[:, 1].min()) - hc0, float(lv[:, 1].max()) - hc0]
    out['grip'] = dict(tail_local_y=tail, terminal_local_y=front, lip_flank_local_y=lip, lip_length=lip[1] - lip[0],
                       lip_flank_z=[float(lv[:, 2].min()), float(lv[:, 2].max())],
                       lip_flank_abs_x=[float(np.abs(lv[:, 0]).min()), float(np.abs(lv[:, 0]).max())],
                       centre_of_mass_local_y=float(cm[1]) - hc0, centre_of_mass_z=float(cm[2]), bottom_z=float(g.vertices[:, 2].min()))
    rail0, rail1 = out['sled']['rail_flank_y']
    out['hook'] = dict(fully_on_rails_up_to_hold_centre=rail1 - lip[1], off_rails_at_hold_centre=rail1 - lip[0],
                       engaged_at_settings={str(int(hp)): min(hp + lip[1], rail1) - max(hp + lip[0], rail0) for hp in (50, 55, 60, 65, 75)})
    y_term, _, y_wall, _ = facing_plane(g, 1, T['compact_frame_b'])
    wall_hc = y_wall - front
    out['palm_wall_as_hold_centre_sled_centred'] = wall_hc
    out['tail_to_bridge_gap'] = {str(int(hp)): hp + tail - bridge_y for hp in (50, 55, 60, 65)}

    def at(hp, dz=0.0):
        return S_g.translate([0, hp - hc0, dz])

    # ---- flat scan: where can the grip lie flat at its nominal height?
    hps = np.round(np.arange(48.5, 105.0001, 0.05), 2)
    vflat = np.array([ov(at(float(hp)), S_sl) for hp in hps])
    clear = vflat < EPS_V
    runs = []
    i = 0
    while i < len(hps):
        if clear[i]:
            j = i
            while j + 1 < len(hps) and clear[j + 1]:
                j += 1
            lo, hi = float(hps[i]), float(hps[j])
            run = dict(lo=lo, hi=hi, width=rr(hi - lo, 2), bounded_outboard=bool(j + 1 < len(hps)))
            if j + 2 < len(hps):
                run['blocked_area_0p1_outboard_mm2'] = rr(ov(at(hi + 0.1), S_sl) / 0.1, 2)
            if i >= 2:
                run['blocked_area_0p1_inboard_mm2'] = rr(ov(at(lo - 0.1), S_sl) / 0.1, 2)
            runs.append(run)
            i = j + 1
        else:
            i += 1
    out['flat_scan'] = dict(step=0.05, range=[float(hps[0]), float(hps[-1])], clear_runs=runs)
    # ---- hook: lift before the lips catch, and how much lip is under the rails further out
    catch = None
    for dz in np.round(np.arange(1.0, 1.3001, 0.005), 3):
        if ov(at(hc0, float(dz)), S_sl) > EPS_V:
            catch = float(dz)
            break
    vfull = ov(at(hc0, 1.3), S_sl)
    out['hook'].update(lift_at_which_lips_catch=catch, lift_test_1p3mm_engaged_fraction={
        str(hp): rr(ov(at(hp, 1.3), S_sl) / vfull, 4) for hp in (65.0, 75.0, 88.0, 90.0, 96.0, 98.0, 98.9, 99.1, 100.0)})
    print('scan and hook done', rr(time.perf_counter() - t0, 1), 's')

    # ---- poses: tilt about X through (hold centre - 40, Z 15.5) plus a free lift dz; brute force
    th = np.round(np.arange(-3.0, 14.0001, 0.05), 2)
    dzs = np.round(np.arange(-1.2, 2.6001, 0.02), 2)

    def rise(local_y, z, t_deg, dz):
        a = math.radians(t_deg)
        return (local_y + 40.0) * math.sin(a) + (z - 15.5) * math.cos(a) + 15.5 + dz - z

    cgy, cgz = out['grip']['centre_of_mass_local_y'], out['grip']['centre_of_mass_z']
    bottom = out['grip']['bottom_z']
    top = float(g.vertices[:, 2].max())
    refs = dict(front_lower_edge=(front, bottom), crimp_top_centre=(0.0, top), finger_face_top=(-7.0, top),
                long_tooth_bottom=(-20.0, 13.0), short_tooth_bottom=(-30.0, 14.0), lip_front_end=(lip[1], bottom), tail_bottom=(tail, bottom))

    def describe(t_deg, dz):
        d = dict(tilt_deg=float(t_deg), lift_of_pivot_mm=float(dz))
        d.update({k: rr(rise(y, z, t_deg, dz), 3) for k, (y, z) in refs.items()})
        d['centre_of_mass_rise'] = rr(rise(cgy, cgz, t_deg, dz), 3)
        return d

    out['poses'] = {}
    for hp in (52.5, 70.0, 80.0):
        yp, zp = hp - 40.0, 15.5
        base = at(hp).translate([0, -yp, -zp])
        feas = np.zeros((len(th), len(dzs)), dtype=bool)
        for i, t in enumerate(th):
            rot = base.rotate([float(t), 0, 0])
            for j, dz in enumerate(dzs):
                feas[i, j] = ov(rot.translate([0, yp, zp + float(dz)]), S_sl) < EPS_V
        lab, ncomp = components(feas)
        ii, jj = np.where(feas)
        cgr = np.array([rise(cgy, cgz, th[i], dzs[j]) for i, j in zip(ii, jj)])
        frr = np.array([rise(front, bottom, th[i], dzs[j]) for i, j in zip(ii, jj)])
        k_rest = int(np.argmin(cgr))
        k_front = int(np.argmin(frr))
        j0 = int(np.where(np.abs(dzs) < 1e-9)[0][0])
        held = [float(th[i]) for i in range(len(th)) if feas[i, j0] and th[i] >= 0]
        imax = int(ii.max())
        jmax = jj[ii == imax]
        p = dict(hold_centre=hp, grid=dict(tilt=[float(th[0]), float(th[-1]), 0.05], lift=[float(dzs[0]), float(dzs[-1]), 0.02]),
                 clear_poses=int(feas.sum()), connected_sets=int(ncomp),
                 set_sizes=[int((lab == c).sum()) for c in range(1, ncomp + 1)],
                 rest_lowest_centre_of_mass=describe(th[ii[k_rest]], dzs[jj[k_rest]]),
                 rest_set=int(lab[ii[k_rest], jj[k_rest]]),
                 least_front_lift=describe(th[ii[k_front]], dzs[jj[k_front]]),
                 pivot_held_least_tilt=describe(min(held), 0.0) if held else None,
                 pivot_held_clear_tilt_range=[min(held), max(held)] if held else None,
                 largest_tilt=describe(th[imax], dzs[int(jmax.min())]),
                 largest_tilt_lift_range=[float(dzs[int(jmax.min())]), float(dzs[int(jmax.max())])],
                 clear_lift_range_by_tilt=[[float(th[i]), float(dzs[np.where(feas[i])[0].min()]), float(dzs[np.where(feas[i])[0].max()])]
                                           for i in range(len(th)) if feas[i].any()])
        out['poses'][str(hp)] = p
        print('pose grid', hp, 'done', rr(time.perf_counter() - t0, 1), 's; clear poses', p['clear_poses'], 'sets', p['set_sizes'])
    # ---- marks: every level, up-facing face of every part
    marks = {}
    for nme in PARTS:
        t = T[nme]
        rows = []
        for z, idx in sorted(groups(t, 2, 1).items()):
            reg = region(t, idx, 2)
            ps = pieces(reg)
            rows.append(dict(z=z, area=rr(reg.area, 3), pieces=len(ps), holes=sum(len(p.interiors) for p in ps),
                             smallest_piece_area=rr(min(p.area for p in ps), 3),
                             smallest_piece_bounds_x_y=[rr(b_, 3) for b_ in min(ps, key=lambda p: p.area).bounds],
                             outline_vertices=sum(len(p.exterior.coords) - 1 for p in ps)))
        marks[nme] = dict(faces=int(len(t.faces)), up_facing_levels=rows)
    out['marks'] = marks
    lines = (V18 / 'cad' / 'build.py').read_text(encoding='utf-8').splitlines()
    out['build_py_text'] = dict(line_2=lines[1].strip(), line_38=lines[37].strip()[:160], line_40=lines[39].strip()[:120],
                                line_49=lines[48].strip()[:120], line_547=lines[546].strip()[:200],
                                model_json_reach_revision_status=model['parameters'].get('reach_revision_status'))
    save('K-41', out)
    print(json.dumps({k: out[k] for k in ('sled', 'grip', 'hook', 'palm_wall_as_hold_centre_sled_centred', 'tail_to_bridge_gap', 'flat_scan')}, indent=1))
    print('sled levels', out['sled_up_facing_levels'])
    print('grip down levels', out['grip_down_facing_levels'])
    for hp, p in out['poses'].items():
        print('--- pose', hp, {k: p[k] for k in ('clear_poses', 'connected_sets', 'set_sizes', 'rest_set', 'pivot_held_clear_tilt_range', 'largest_tilt_lift_range')})
        for k in ('rest_lowest_centre_of_mass', 'least_front_lift', 'pivot_held_least_tilt', 'largest_tilt'):
            print('   ', k, p[k])
    for nme, m in marks.items():
        print(nme, m['faces'], 'faces')
        for r_ in m['up_facing_levels']:
            print('   ', r_)
    print(out['build_py_text'])
    print('total', rr(time.perf_counter() - t0, 1), 's')


def k41b():
    """Follow-up on the fifth seat that K-41 found. At hold centre 75 the grip's centre of mass is past the
    sled end, so it cannot rest flat. Does the seat still block the pull in the attitude the grip takes
    (nose down, hook lips caught)? A designed seat (65) is put through the same steps for comparison."""
    t0 = time.perf_counter()
    sl = load('assembly', 'low_captured_sled')
    g = load('assembly', 'adjustable_crimp_b')
    S_sl, S_g = solid(sl), solid(g)
    hc0 = float(json.loads((V18 / 'model.json').read_text(encoding='utf-8'))['hold_defaults']['b'])
    cm = np.asarray(g.center_mass)
    cgy, cgz = float(cm[1]) - hc0, float(cm[2])
    bottom, top = float(g.vertices[:, 2].min()), float(g.vertices[:, 2].max())
    front = float(g.vertices[:, 1].max()) - hc0
    tail = float(g.vertices[:, 1].min()) - hc0
    th = np.round(np.arange(-8.0, 4.0001, 0.05), 2)
    dzs = np.round(np.arange(-1.2, 2.6001, 0.02), 2)
    out = dict(sled_end_y=float(sl.vertices[:, 1].max()), grip_centre_of_mass_local_y=cgy, seats={})
    for hp in (65.0, 75.1):
        yp, zp = hp - 40.0, 15.5
        base = S_g.translate([0, hp - hc0 - yp, -zp])
        feas = np.zeros((len(th), len(dzs)), dtype=bool)
        for i, t in enumerate(th):
            rot = base.rotate([float(t), 0, 0])
            for j, dz in enumerate(dzs):
                feas[i, j] = ov(rot.translate([0, yp, zp + float(dz)]), S_sl) < EPS_V
        ii, jj = np.where(feas)
        cgr = np.array([rise_at(cgy, cgz, th[i], dzs[j]) for i, j in zip(ii, jj)])
        k = int(np.argmin(cgr))
        t, dz = float(th[ii[k]]), float(dzs[jj[k]])
        posed = base.rotate([t, 0, 0]).translate([0, yp, zp + dz])

        def slide(direction):
            """Slide the grip along Y in its rest attitude until it is blocked; then the overlap 0.1 mm further on."""
            last = 0.0
            for s in np.round(np.arange(0.01, 1.5001, 0.01), 2):
                if ov(posed.translate([0, direction * float(s), 0]), S_sl) > EPS_V:
                    lo, hi = last, float(s)
                    for _ in range(12):                                   # bisect the first contact
                        mid = (lo + hi) / 2
                        if ov(posed.translate([0, direction * mid, 0]), S_sl) > EPS_V:
                            hi = mid
                        else:
                            lo = mid
                    inter = posed.translate([0, direction * (lo + 0.1), 0]) ^ S_sl
                    bb = [rr(v_, 3) for v_ in inter.bounding_box()]
                    return dict(free_travel=rr(lo, 3), blocked_area_0p1_past_mm2=rr(inter.volume() / 0.1, 2), overlap_box_xyz_min_max=bb)
                last = float(s)
            return dict(free_travel=None)

        out['seats'][str(hp)] = dict(
            hold_centre=hp, centre_of_mass_y=hp + cgy, centre_of_mass_past_sled_end=hp + cgy - out['sled_end_y'],
            clear_poses=int(feas.sum()), rest_tilt_deg=t, rest_lift_of_pivot=dz,
            rest_rises=dict(front_lower_edge=rr(rise_at(front, bottom, t, dz), 3), crimp_top_centre=rr(rise_at(0.0, top, t, dz), 3),
                            tail_bottom=rr(rise_at(tail, bottom, t, dz), 3), short_tooth_outboard_bottom_corner=rr(rise_at(-29.0, 14.0, t, dz), 3),
                            long_tooth_outboard_bottom_corner=rr(rise_at(-19.0, 13.0, t, dz), 3), centre_of_mass=rr(rise_at(cgy, cgz, t, dz), 3)),
            flat_pose_clear=bool(feas[int(np.where(np.abs(th) < 1e-9)[0][0]), int(np.where(np.abs(dzs) < 1e-9)[0][0])]),
            outboard_in_rest_pose=slide(1), inboard_in_rest_pose=slide(-1))
        print('seat', hp, json.dumps(out['seats'][str(hp)]), rr(time.perf_counter() - t0, 1), 's')
    save('K-41b', out)


# ----------------------------------------------------------------------------------------- write-up
# `assemble` measures nothing. It formats the three result files; the claim, verdict and reason text
# below was written after reading those results.
def f(x, n=3):
    return f'{float(x):.{n}f}'


def fl(vals, n=3):
    return ' / '.join(f(v, n) for v in vals)


def rise_at(local_y, z, t_deg, dz=0.0):
    a = math.radians(t_deg)
    return (local_y + 40.0) * math.sin(a) + (z - 15.5) * math.cos(a) + 15.5 + dz - z


def rows_k35(R):
    b, a, d = R['players']['b'], R['players']['a'], R['derived']
    for key in ('gap_centred', 'sled_end_to_backup_stop_at_win', 'area_by_volume_grip_only'):
        assert max(abs(x - y) for x, y in zip(a[key], b[key])) < 1e-6, key      # both ends measure the same
    assert max(abs(v) for v in a['model_minus_plane_gap'] + b['model_minus_plane_gap']) < 1e-4
    up = b['contact_upper'][0]
    ux0, uz0, ux1, uz1 = up['bounds_x_z']
    lx0, lz0, lx1, lz1 = b['contact_lower_bounds_x_z'][0]
    before = max(a['overlap_0p001_before_stop_mm3'] + b['overlap_0p001_before_stop_mm3'])
    gaps = b['gap_centred']
    share = ' / '.join(f'{100 * s:.0f}' for s in d['share_of_win_travel_inside_25mm'])
    left = d['nose25_sled_left_in_losers_half']
    return [
        ('palm inner wall plane, both ends (`palm_front_y_mm`, build.py:68)', 'Y 111.787', f"Y {f(a['wall_plane_y'])} and +{f(b['wall_plane_y'])}", 'mm'),
        ('gap, grip terminal face to palm wall, sled centred, reach 90 / 85 / 80 / 75 (`win_travel`, build.py:75)',
         '54.787 / 49.787 / 44.787 / 39.787', fl(gaps), 'mm'),
        ('the same gap at the win stop (typed as `palm_clearance=0.0` at build.py:562)', '0.0002', '0.000', 'mm'),
        ('overlap of sled and both grips with the frame 0.001 mm short of the stop, all 16 pairs of settings, both players',
         '0.000 (M-11)', f(before), 'mm3'),
        ('travel spent with the gap between 25 and 0, every setting', '25.0',
         f"calculated, {share} percent of the win travel: {f(d['travel_inside_25mm'][0], 1)}", 'mm'),
        ('flat face that meets flat wall at the stop (the two outlines intersected)', '879.52', f(b['contact_area'], 2), 'mm2'),
        ("its upper part, the bar's flat strip (bar profile typed at build.py:199 and build.py:200)", '78 x 7.8 mm at Z 19.0 to 26.8',
         f"{f(ux1 - ux0, 1)} x {f(uz1 - uz0, 1)} mm at Z {f(uz0, 1)} to {f(uz1, 1)}, {f(up['area'], 2)} mm2", '-'),
        (f"its lower part, the grip base face (Z {f(lz0, 1)} to {f(lz1, 1)})", '271.1', f(b['contact_lower_area'], 2), 'mm2'),
        ('contact by the volume method: overlap 0.1 mm past the stop, divided by 0.1', '930 (M-11)',
         f"at every setting: {f(b['area_by_volume_grip_only'][0], 2)}", 'mm2'),
        ('pocket width between the guide lips (`channel_upper_width_mm`, build.py:16)', '82.545', f(b['pocket_width_between_lips_z13']), 'mm'),
        ('pocket width below the lips (`channel_lower_width_mm`, build.py:16)', '92.738', f(b['pocket_width_below_lips_z7']), 'mm'),
        ('pocket side walls above the guide tops (Z 16)', 'open at the top',
         'none: above Z 16 the pocket is open at both sides as well as at the top', '-'),
        ('pocket depth, crimp top to channel floor (`crimp_top_z_mm`, build.py:22; `floor_thickness_mm`, build.py:16)', '23.8 (Z 28.8 to Z 5)',
         f"Z {f(b['crimp_top_z'], 1)} to Z {f(d['channel_floor_z'], 1)}: {f(d['pocket_depth'], 1)}", 'mm'),
        ("crimp top below the top of the wall's flat", '3.0',
         f"wall flat ends at Z {f(b['wall_flat_bounds_x_z'][3], 1)}: {f(d['crimp_top_below_wall_flat_top'], 1)}", 'mm'),
        ('crimp top below the palm crest (`crimp_to_palm_height_difference_mm`, build.py:64)', '5.0',
         f"crest at Z {f(b['crest_z'], 1)}, Y {f(b['crest_y'])}: {f(d['crimp_top_below_crest'], 1)}", 'mm'),
        ('sled end to backup stop at the win, reach 90 / 85 / 80 / 75 (`backup_stop_clearance_mm`, build.py:17, plus the 5 mm setting pitch)',
         '0.5 / 5.5 / 10.5 / 15.5', fl(b['sled_end_to_backup_stop_at_win'], 1), 'mm'),
        ('bar width (`crimp_width_mm`, build.py:22)', '78', f(b['bar_width'], 1), 'mm'),
        ('what can enter the pocket at the start (brief lines 77, 78, 82)',
         'finger 16.5 to 20.4 mm broad, pad 14 to 18 mm thick, thumb joint 22 to 26 mm broad',
         f"calculated: each is smaller than the smallest start gap ({f(min(gaps))} mm), the width between the lips and the depth, so each fits; "
         'each is thicker than 4 mm, so each is caught before the stop', '-'),
        ('a finger hooked over the bar',
         '0.0 mm3 of hand proxy between the faces; lowest skin 4.2 to 16.4 mm above the crimp top',
         f"geometry only, proxy not rerun: it crosses the gap at or above the bar top (Z {f(b['crimp_top_z'], 1)}), "
         f"{f(d['flat_band_top_below_crimp_top'], 1)} mm above the top of the flat band (Z {f(b['terminal_flat_bounds_x_z'][3], 1)}), so it is over the closing faces, not between them. "
         f"The wall stands {f(d['crimp_top_below_crest'], 1)} mm above the crimp top, so skin lower than that over the gap meets the wall's top round as the gap closes", '-'),
        ('win travel with a 25 mm stop nose, reach 90 / 85 / 80 / 75', '29.8 / 24.8 / 19.8 / 14.8', 'calculated: ' + fl(d['nose25_win_travel']), 'mm'),
        ('win travel with a 20 mm stop nose', '34.8 / 29.8 / 24.8 / 19.8', 'calculated: ' + fl(d['nose20_win_travel']), 'mm'),
        ("sled left in the loser's half at a win, 25 mm nose", '25.2 to 40.2', f"calculated: {f(min(left), 1)} to {f(max(left), 1)}", 'mm'),
        ('flat stop left with a nose at deck height', 'about 580 mm2',
         f"calculated from the measured base face ({f(lx1 - lx0, 1)} x {f(lz1 - lz0, 1)} mm): {f((lx1 - lx0) * (lz1 - lz0), 1)} mm2 if the nose end is solid, "
         f"{f(b['contact_lower_area'], 2)} mm2 if it keeps the present slots; the bar's {f(up['area'], 2)} mm2 strip then stops 25 or 20 mm short of the wall", '-'),
    ]


def rows_k39(R):
    ha, hb = R['halves']['a'], R['halves']['b']
    m, v = R['mass_g'], R['volume_mm3']
    tab = {(r_['case'], r_['palm_load_at']): r_ for r_ in R['lifting']['table']}

    def rng(case, where, key='force_N', n=2):
        r_ = tab[(case, where)]
        vals = sorted([r_['finger face, setting 50'][key], r_['finger face, setting 65'][key]])
        return f'{vals[0]:.{n}f} to {vals[1]:.{n}f}'

    one = "puller's palm 100 N"
    sl_ = R['sliding']
    pa = {p['pocket']: p for p in ha['pad_pockets']}
    pb = {p['pocket']: p for p in hb['pad_pockets']}
    assert all(abs(p['area'] - p['area_on_flat_face']) < 1e-6 for p in ha['pad_pockets'] + hb['pad_pockets'])
    strip = hb['thumb_wall_flat_strip_at_x86']
    sec = hb['section_z0p1']
    return [
        ('flat area at Z = 0, half A', '17,483.9', f"{ha['flat_area_z0']:,.1f}", 'mm2'),
        ('flat area at Z = 0, half B', '17,162.0', f"{hb['flat_area_z0']:,.1f}", 'mm2'),
        ('level downward faces between Z 0.05 and 4.9 (a recess ceiling)', 'none',
         f"{ha['level_downward_faces_in_band'] + hb['level_downward_faces_in_band']} in the two halves; the lowest level downward face above the bed is at Z "
         f"{f(ha['lowest_level_downward_face_above_bed_z'], 1)}", '-'),
        ('sloped downward faces in that band', 'none, as worded',
         f"{ha['sloped_downward_faces_in_band']} (A) and {hb['sloped_downward_faces_in_band']} (B) facets, {ha['sloped_downward_area_in_band']:,.1f} mm2 each half, "
         f"Z {f(ha['sloped_z_range'][0], 2)} to {f(ha['sloped_z_range'][1], 1)}, all at absolute X of {f(ha['sloped_min_abs_x'], 0)} or more: "
         'the rounded lower edges of the thumb walls, braces and roots (`rounded_block` typed at build.py:127, build.py:129 and build.py:131 '
         'with radii 1.5, 2 and 2). They are edge rounds, not recesses', '-'),
        ('mass at 1.27 g/cm3: half A / half B / sled / grip / grip', '264.6 / 256.8 / 100.5 / 34.0 / 34.0',
         fl([m[n] for n in PARTS], 2), 'g'),
        ('volume: half A / half B / sled / grip / grip', 'not stated', ' / '.join(f'{v[n]:,.1f}' for n in PARTS), 'mm3'),
        ('whole device', '689.9 g, 6.77 N', f"{f(R['total_g'], 2)} g ({f(R['sum_of_rounded_g'], 1)} g as the sum of the rounded parts), {f(R['weight_N'], 3)} N", '-'),
        ('centre of gravity, sled centred, grips at 55', 'not stated (taken at the centre)',
         f"Y {f(R['centre_of_gravity'][1])}, Z {f(R['centre_of_gravity'][2], 2)}", 'mm'),
        ('ends of the footprint, the outermost flat contact (`frame_length_mm`, build.py:15; floor typed at build.py:106)', 'Y +/-133',
         f"Y {f(ha['footprint_end_y'], 1)} and +{f(hb['footprint_end_y'], 1)}", 'mm'),
        ('palm block (`palm_front_y_mm`, build.py:68; `palm_rear_y_mm`, build.py:26)', 'Y 111.787 to 133',
         f"front wall plane Y {f(hb['palm_wall_plane_y'])}, crest line Y {f(hb['palm_crest_y'])} (Z {f(hb['palm_crest_z'], 1)}), rear Y {f(hb['frame_rear_y'], 1)}", 'mm'),
        ('crimp finger face (where the pull is applied)', 'flat from Z 19.0 to 26.8',
         f"flat from Z {f(hb['finger_face_bounds_x_z'][1], 1)} to {f(hb['finger_face_bounds_x_z'][3], 1)}, at hold centre minus "
         f"{f(hb['terminal_face_y'] - hb['finger_face_y'] - (hb['terminal_face_y'] - hb['finger_face_y']) / 2, 1)}: Y 43 to 58 over the four settings", 'mm'),
        ('slides with no palm on it (friction 0.2 to 0.4)', '1.4 to 2.7', f"calculated: {f(sl_['no_palm'][0], 2)} to {f(sl_['no_palm'][1], 2)}", 'N'),
        ('slides with both palms pressing 100 N each', '41 to 83',
         f"calculated: {f(sl_['both_palms_100N'][0], 2)} to {f(sl_['both_palms_100N'][1], 2)}", 'N'),
        ("upward pull that lifts the puller's own end, no palm", '4.7 to 5.1', 'calculated: ' + rng('no palm', 'crest line'), 'N'),
        ('upward pull that carries the whole device', '6.8', f"calculated: {f(R['lifting']['whole_device_off_table_N'], 3)}", 'N'),
        ("only the puller's palm, 100 N: upward pull that raises the opponent's end", '31 to 38',
         f"calculated: {rng(one, 'crest line')} N with the palm load on the crest line; {rng(one, 'middle of the block')} N at the middle of the block; "
         f"{rng(one, 'rear edge')} N at the rear edge; {rng(one, 'front wall plane')} N at the front wall plane", '-'),
        ('that pull as an angle above level, 400 N', '4.5 to 5.4',
         f"calculated: {rng(one, 'crest line', 'atan_deg_at_400N')} with the palm load on the crest line; at the middle of the block "
         f"{rng(one, 'middle of the block', 'atan_deg_at_400N')}", 'deg'),
        ("both palms 100 N: upward pull that lifts the puller's end", '144 to 156',
         f"calculated, the same wherever the two palm loads sit as long as they mirror each other: {rng('both palms 100 N', 'crest line')}", 'N'),
        ('that pull as an angle above level, 400 N', '20 to 21',
         f"calculated: {rng('both palms 100 N', 'crest line', 'asin_deg_at_400N')} if 400 N is the whole pull (asin); "
         f"if 400 N is its level part (atan) {rng('both palms 100 N', 'crest line', 'atan_deg_at_400N')}", 'deg'),
        ('both palms 190 N', '269 to 292', 'calculated: ' + rng('both palms 190 N', 'crest line'), 'N'),
        ('the five pad pockets of each half', '2,520 mm2, about 14 percent of the flat contact',
         f"{ha['pad_pocket_area']:,.1f} mm2: {100 * ha['pad_pocket_share_of_flat']:.1f} percent of half A, {100 * hb['pad_pocket_share_of_flat']:.1f} percent of half B; "
         'all five lie wholly on the flat face', '-'),
        ('rim left on each side of the 6 mm strip under a thumb wall', '2 mm (E-07); about 1.0 mm (consolidator)',
         f"on the exactly flat face ({f(strip['width'], 1)} wide, Y {f(strip['y'][0], 1)} to {f(strip['y'][1], 1)}) "
         f"{f(pb['strip under the thumb wall, +X']['smallest_rim_to_edge_of_flat_face'], 2)}; in the section at Z 0.1 ({f(sec['thumb_wall_width_at_x86'], 2)} wide) "
         f"{f((sec['thumb_wall_width_at_x86'] - 6) / 2, 2)}", 'mm'),
        ('smallest rim of the other pockets', '3 mm or more; 4 mm clear of the tooth sockets',
         f"palm strip {f(pb['strip under the palm block']['smallest_rim_to_edge_of_flat_face'], 1)}; seam pads "
         f"{f(pa['pad by the seam, +X']['smallest_rim_to_edge_of_flat_face'], 1)} in half A and, to the tooth socket in half B, "
         f"{f(pb['pad by the seam, +X']['smallest_rim_to_edge_of_flat_face'], 1)}", 'mm'),
        ('section area at Z 0.1, half A and half B (what a 0.2 mm first layer covers)', '17,768 and 17,446 (P-08, slicer)',
         f"{ha['section_z0p1']['area']:,.1f} and {hb['section_z0p1']['area']:,.1f}", 'mm2'),
        ("sliding force with both palms at 100 N on pads at the brief's friction of 0.9 to 1.4 (line 266)", 'not stated',
         f"calculated, no friction measured: {f(sl_['both_palms_100N_pads_cof_0p9_to_1p4'][0], 0)} to {f(sl_['both_palms_100N_pads_cof_0p9_to_1p4'][1], 0)}", 'N'),
    ]


def rows_k41(R, RB):
    s, gr, hk, P = R['sled'], R['grip'], R['hook'], R['poses']
    s65, s75 = RB['seats']['65.0'], RB['seats']['75.1']
    runs = R['flat_scan']['clear_runs']
    seats = [r_ for r_ in runs if r_['bounded_outboard']]
    free = runs[-1]
    assert len(seats) == 5 and not free['bounded_outboard']
    t13 = next(lv for lv in R['grip_down_facing_levels'] if abs(lv['z'] - 13.0) < 1e-3)['local_y']
    t14 = next(lv for lv in R['grip_down_facing_levels'] if abs(lv['z'] - 14.0) < 1e-3)['local_y']
    lip = gr['lip_flank_local_y']
    frac = hk['lift_test_1p3mm_engaged_fraction']
    wall = R['palm_wall_as_hold_centre_sled_centred']
    p52, p70, p80 = P['52.5'], P['70.0'], P['80.0']
    held52, held70 = p52['pivot_held_least_tilt'], p70['pivot_held_least_tilt']
    rest52, rest70, rest80 = p52['rest_lowest_centre_of_mass'], p70['rest_lowest_centre_of_mass'], p80['rest_lowest_centre_of_mass']
    assert rest52 == rest70
    lf = p52['least_front_lift']
    big = sorted([p52['largest_tilt'], p70['largest_tilt']], key=lambda q: q['tilt_deg'])
    guide = next(lv for lv in R['marks']['compact_frame_b']['up_facing_levels'] if abs(lv['z'] - 16.0) < 1e-3)
    line = next(lv for lv in R['marks']['low_captured_sled']['up_facing_levels'] if abs(lv['z'] - 19.1) < 1e-3)
    lb = line['smallest_piece_bounds_x_y']
    small = [(n, lv) for n, mk in R['marks'].items() for lv in mk['up_facing_levels'] if lv['smallest_piece_area'] < 50]
    # calculated, not measured: full droop of the fifth seat at its outboard limit (hold centre seats[4]['hi'])
    deck = next(lv['z'] for lv in R['sled_up_facing_levels'] if abs(lv['z'] - 11.0) < 1e-3)
    fulcrum = s['sled_end_y'] - seats[4]['hi']                        # sled end as a local Y of the grip
    slack = gr['bottom_z'] - deck                                     # base above the deck when seated
    slope = (hk['lift_at_which_lips_catch'] + slack) / (fulcrum - lip[0])
    droop = math.degrees(math.atan(slope))
    depth = 1.0 - ((fulcrum - (-29.0)) * slope - slack)               # 1 mm tooth, outboard bottom corner at local Y -29
    txt = R['build_py_text']
    assert '90/80/70/60' in txt['line_2'] and '10 mm fit settings' in txt['line_38'] and '90/85/80/75' in txt['line_547']
    assert '10 mm fit settings' in txt['model_json_reach_revision_status']
    return [
        ('notches in the sled rib, each half (Y; `index_positions_mm`, build.py:40)', '20 to 45 in 5 mm steps',
         f"each {f(s['notch_widths'][0], 1)} wide, floor Z 13.0, rib top Z 15.0; centres " + ' / '.join(f(c, 0) for c in s['notch_centres']), 'mm'),
        ('teeth on the grip (local Y; `index_teeth_local_y_mm` and `index_tooth_heights_mm`, build.py:49; `index_tooth_width_mm`, build.py:50)', '-20 and -30',
         f"bottoms at Z 13.0 and Z 14.0, each 30 wide: {f(t13[0], 0)} to {f(t13[1], 0)} and {f(t14[0], 0)} to {f(t14[1], 0)}", 'mm'),
        ('end of the rib and of the rails (typed as 54 at build.py:176 and build.py:175)', 'Y 54, no notch and no stop beyond the last notch',
         f"nothing stands above the rib top (Z {f(s['highest_point_on_rib_line_past_last_notch_z'], 1)}) or the rail tops "
         f"(Z {f(s['highest_point_on_rail_lines_past_last_notch_z'], 1)}) between Y 46.25 and the sled end at Y {f(s['sled_end_y'], 1)}; "
         f"rib ends at Y {f(s['rib_end_y'], 1)}, rails at Y {f(s['rail_end_y'], 1)}", 'mm'),
        ('positions where the grip lies flat and is blocked both ways (hold centre)', 'exactly four: 50 / 55 / 60 / 65',
         'five: ' + '; '.join(f"{f(r_['lo'], 2)} to {f(r_['hi'], 2)}" for r_ in seats), 'mm'),
        ('bearing that blocks the pull at each of those seats (overlap 0.1 mm outboard, divided by 0.1)', '90 at each setting (v18)',
         ' / '.join(f(r_['blocked_area_0p1_outboard_mm2'], 1) for r_ in seats), 'mm2'),
        ('the fifth seat, hold centre 75 (reach 65 mm)', 'not in the claim, which has nothing latched from 65 to 88',
         f"the 1 mm tooth sits in the last notch and the 2 mm tooth hangs 0 to {f(seats[4]['hi'] - seats[4]['lo'], 2)} mm past the rib end; "
         f"blocked inboard on {f(seats[4]['blocked_area_0p1_inboard_mm2'], 0)} mm2; tail hook {f(hk['engaged_at_settings']['75'], 1)} mm on the rails, the same as at the four settings. "
         'It follows from the last entry of `index_positions_mm`, 45 (build.py:40), the teeth at `index_teeth_local_y_mm` -30 and -20 with '
         '`index_tooth_width_mm` 2 (build.py:49, build.py:50) and the rib end typed as 54 at build.py:176: 45 + 30 = 75 and 54 + 21 = 75', '-'),
        ('the fifth seat with the grip resting under its own weight (measured at hold centre 75.1)', 'not stated',
         f"centre of mass {f(s75['centre_of_mass_past_sled_end'], 1)} mm past the sled end, so the grip rests {f(abs(s75['rest_tilt_deg']), 1)} degrees nose down, "
         f"front edge {f(abs(s75['rest_rises']['front_lower_edge']), 2)} mm low; at 75.1 it is the 2 mm tooth meeting the rib end "
         f"({f(s75['inboard_in_rest_pose']['free_travel'], 3)} mm of inboard travel left) that stops the droop. The 1 mm tooth is still "
         f"{f(1.0 - s75['rest_rises']['short_tooth_outboard_bottom_corner'], 2)} mm deep in its notch and blocks the pull on "
         f"{f(s75['outboard_in_rest_pose']['blocked_area_0p1_past_mm2'], 1)} mm2. Setting 65 treated the same way: {f(abs(s65['rest_tilt_deg']), 1)} degrees nose down, "
         f"blocked on {f(s65['outboard_in_rest_pose']['blocked_area_0p1_past_mm2'], 1)} mm2", '-'),
        ('the fifth seat at its outboard limit 75.25, where a pull holds the grip and the 2 mm tooth is clear of the rib end', 'not stated',
         f"not measured. Calculated: the nose can drop until the hook lips catch ({f(hk['lift_at_which_lips_catch'], 3)} mm at local Y {f(lip[0], 0)}), "
         f"pivoting on the sled end with the {f(slack, 1)} mm under the base taken up: about {f(droop, 1)} degrees, the 1 mm tooth about "
         f"{f(depth, 2)} mm deep, about {f(30 * depth, 0)} mm2", '-'),
        ('a tooth rides on the rib top (hold centre)', '65 to 84',
         f"with the 2 mm tooth {f(seats[3]['hi'], 2)} to {f(seats[4]['lo'], 2)}; with the 1 mm tooth {f(seats[4]['hi'], 2)} to {f(free['lo'], 2)}", 'mm'),
        ('grip lies flat with no tooth engaged (hold centre)', 'part of 65 to 88', f"outward from {f(free['lo'], 1)}", 'mm'),
        ('hook lips on the grip (local Y). `hook_local_y0_mm` is -46 (build.py:43) but the base starts at `hold_tail_inner_y_mm` -45 '
         '(build.py:21, built at build.py:190); the 12.0 at build.py:524 is computed from the parameters, not from the solid',
         '-46 to -34, 12.0 long (v18)', f"{f(lip[0], 1)} to {f(lip[1], 1)}, length {f(gr['lip_length'], 1)}", 'mm'),
        ('tail fully hooked up to hold centre', '88', f(hk['fully_on_rails_up_to_hold_centre'], 1), 'mm'),
        ('hook leaves the rails at hold centre', '100, with 4 mm on at 96 (M-12)',
         f"{f(hk['off_rails_at_hold_centre'], 1)}; lip still under the rails at 96 / 98 / 98.9 / 99.1: "
         + fl([frac[k] * gr['lip_length'] for k in ('96.0', '98.0', '98.9', '99.1')], 1), 'mm'),
        ('palm wall as a hold centre, sled centred', '104.8', f(wall), 'mm'),
        ('slide left for an unlatched grip past 65', '17 to 40',
         f"calculated: {f(wall - hk['fully_on_rails_up_to_hold_centre'], 1)} to {f(wall - 65, 1)} to the wall; "
         f"a grip left between {f(seats[3]['hi'], 2)} and {f(seats[4]['lo'], 2)} meets the fifth seat first, after at most {f(seats[4]['lo'] - seats[3]['hi'], 2)}", 'mm'),
        ('gap, grip tail to centre bridge, settings 50 / 55 / 60 / 65', '1.0 / 6.0 / 11.0 / 16.0',
         fl([R['tail_to_bridge_gap'][k] for k in ('50', '55', '60', '65')], 1), 'mm'),
        ('least tilt that clears both teeth with the tail held on the hook centre',
         '6.3 (M-12); 5.7 as the resting tilt (E-10); 6.71 as the release tilt (`release_deg`, build.py:401)', f(held52['tilt_deg'], 2), 'deg'),
        ('lift at that tilt: front lower edge / crimp top centre / finger face top', '5.2 at the terminal face, 4.4 at the crimp centre (M-12)',
         fl([held52['front_lower_edge'], held52['crimp_top_centre'], held52['finger_face_top']], 2), 'mm'),
        ("the same three lifts at v18's release tilt of 6.711 degrees", '5.5 at the front, 3.9 at the bar (E-10)',
         'calculated: ' + fl([rise_at(7.0, 11.2, 6.711), rise_at(0.0, 28.8, 6.711), rise_at(-7.0, 28.8, 6.711)], 2), 'mm'),
        ('least front lift that frees both teeth when the tail is free to move in the hook', '5.5 (E-10); 5.2 (M-12)',
         f"at {f(lf['tilt_deg'], 2)} degrees with the hook lips caught: {f(lf['front_lower_edge'], 2)}", 'mm'),
        ('resting attitude with the 2 mm tooth on the rib (between notches, and from 65.25 to 75)', '5.7 degrees, front edge 4.7 mm high',
         f"free: {f(rest52['tilt_deg'], 2)} degrees, front edge {f(rest52['front_lower_edge'], 2)} mm high; with the tail held on the hook centre "
         f"{f(held70['tilt_deg'], 1)} to {f(held52['tilt_deg'], 1)} degrees, {f(held70['front_lower_edge'], 2)} to {f(held52['front_lower_edge'], 2)} mm", '-'),
        ('resting attitude with only the 1 mm tooth on the rib (75.25 to 85, measured at 80)', '5.7 degrees, front edge 4.7 mm high, up to 84',
         f"free: {f(abs(rest80['tilt_deg']), 1)} degrees nose down, front edge {f(rest80['front_lower_edge'], 2)} mm high, tail {f(rest80['tail_bottom'], 2)} mm high", '-'),
        ('largest tilt before the hook jams, and the rise of the 2 mm tooth there', 'about 4 mm (E-10)',
         f"{f(big[0]['tilt_deg'], 1)} to {f(big[1]['tilt_deg'], 1)} degrees; {f(big[0]['long_tooth_bottom'], 1)} to {f(big[1]['long_tooth_bottom'], 1)} mm", '-'),
        ('lift before the hook lips catch', '1.2 (v18, in 0.1 mm steps, build.py:484)', f(hk['lift_at_which_lips_catch'], 3), 'mm'),
        ('setting marks on any part', 'none',
         f"none: the guide wall tops (Z 16) are {guide['pieces']} plain faces per half, {guide['area'] / guide['pieces']:,.2f} mm2 each, {guide['holes']} holes; "
         f"of all level up-facing faces only {len(small)} are under 50 mm2: the sled centre line, {f(lb[2] - lb[0], 1)} x {f(lb[3] - lb[1], 1)} mm at Z 19.1, "
         'and on each grip a 0.04 mm sliver where the bar meets the base', '-'),
        ('stale text', 'build.py:2 names 90/80/70/60 mm; build.py:38 says "10 mm fit settings"',
         'as claimed; model.json carries the same string in `reach_revision_status`; build.py:547 gives 90/85/80/75', '-'),
    ]


TEXT = {
    'K-35': dict(
        title='The pocket between each crimp and its palm wall closes flat to 0 mm at the win stop',
        claim="At each reach setting the gap between the grip's terminal face and the palm inner wall runs from 54.8 / 49.8 / 44.8 / 39.8 mm "
              "(sled centred) to 0 at the win stop, where 879.52 mm2 of flat grip face lies on flat wall. The pocket is 82.5 mm wide between the "
              "lips and 23.8 mm deep, the crimp top stops 3 mm below the top of the wall's flat, and only a hand that stays hooked over the bar is "
              "clear of the closing faces.",
        method="`verify_M6.py K-35` on v18's five assembly STLs, both players. The stop is found twice. Planes: the grip's outermost flat face "
               "looking at its own player, and the nearest frame face that looks back at it and overlaps it in the XZ view; gap = wall Y minus face Y "
               "(the face moves with the setting), and the flat contact is the intersection of the two outlines. Solids: sled and both grips moved "
               "0.001 mm short of that travel (all 16 pairs of settings) and 0.1 mm past it, intersected with both frame halves. Pocket width is read "
               "from the frame's inner side faces at the middle of the gap, depth from the level face under it. The win travel in model.json equals "
               "the measured gap to 0.0001 mm. Hand side: brief lines 77, 78 and 82 against those sizes; a hooked finger is taken to pass over the bar "
               "top and nothing more is modelled. Cells that say calculated are arithmetic on measured values.",
        verdict='confirmed',
        reason="Every stated dimension reproduces on the meshes to 0.001 mm at both ends: the grip face and the palm wall are flat and coplanar at "
               "the stop over 879.52 mm2 with nothing else touching first, and the gap closes from 39.8 to 54.8 mm down to 0. By geometry a finger "
               "hooked over the bar is above the closing faces, not between them.",
        not_checked="The 48-posture hand proxy and its four-finger spans were not rerun; no nose grip was modelled (its travel and stop area are "
                    "arithmetic); the 351 to 576 N and the energies are the brief's and the reviewer's figures, not measured."),
    'K-39': dict(
        title="Only the players' palms hold the device down: no feet, slides at 41 to 83 N with both palms pressing, tips when one palm comes off",
        claim="The underside is one flat face at Z = 0 (17,483.9 and 17,162.0 mm2) with no recess for a pad, and the device weighs at most 689.9 g. "
              "On an assumed friction of 0.2 to 0.4 it slides at 41 to 83 N with both palms pressing 100 N each, and an upward pull of 31 to 38 N at "
              "the crimp rocks it when only the puller's palm is on it.",
        method="`verify_M6.py K-39`. Flat area: the faces of each frame's print STL that lie at Z = 0 and face straight down, summed. Downward faces "
               "between Z 0.05 and 4.9 are counted two ways, level ones (a recess ceiling) and sloped ones. Mass = STL volume x 1.27 g/cm3. Lever arms "
               "from the assembly STLs: the outermost Y of the Z = 0 faces, the palm wall plane, the crest line (highest vertices) and the bar's flat "
               "face that looks at the opponent. Statics, calculated: rigid device, vertical forces only, the table can only push up. An end leaves the "
               "table when the upward pull F at Y_F reaches F (Y_F - Y_p) = W (Y_cg - Y_p) + sum of P_i (Y_i - Y_p), with the pivot Y_p at the other end "
               "of the footprint; both ends are tried and the smaller F governs. F is taken on the finger face at settings 50 and 65. Sliding force = "
               "friction x (W + palm loads). Pad pockets: E-07's five rectangles intersected with the measured Z = 0 outline; the first layer is taken "
               "as the section at Z 0.1.",
        verdict='confirmed',
        reason="Flat areas, masses and lever arms reproduce, and statics redone from them give the same sliding and lifting forces. The one-palm "
               "31 to 38 N holds only with the palm load on the crest line, its most favourable place; it is 22 to 26 N with the load at the middle "
               "of the block, so the device tips at least as easily as claimed.",
        not_checked="No friction, palm force or pad was measured; horizontal forces, the play of grip and sled and anything dynamic are outside this "
                    "vertical-force statics; the clamp tab was not looked at."),
    'K-41': dict(
        title='Nothing shows which reach setting a grip is on; a grip between notches or past the last one is not latched',
        claim="Two teeth and six notches give exactly four latched positions (hold centre 50 / 55 / 60 / 65). Past 65 the rib and rails run on to "
              "Y 54 with no notch and no stop, so a grip can sit unlatched anywhere from 65 to 88, tilted 5.7 degrees with its front 4.7 mm high while "
              "a tooth rides the rib, and slides 17 to 40 mm to the palm wall on the first pull. No part carries a setting mark and the file header "
              "still names 90 / 80 / 70 / 60.",
        method="`verify_M6.py K-41` on the sled and player B's grip from the assembly STLs (A is the mirror image). Notches, lands and rails from the "
               "sled's level up-facing faces; teeth and hook lips from the grip's faces. Flat scan: the grip at its seated height moved along the rails "
               "from hold centre 48.5 to 105 in 0.05 mm steps; a position is clear when its overlap with the sled is under 0.01 mm3; a seat is a clear "
               "run blocked at both ends, and its bearing is the overlap 0.1 mm past the end divided by 0.1. Poses: at hold centres 52.5 (both teeth on "
               "rib lands), 70 (2 mm tooth on the rib) and 80 (1 mm tooth on the rib) every combination of tilt (-3 to 14 degrees in 0.05 steps, about "
               "the X axis through local Y -40, Z 15.5) and lift (-1.2 to 2.6 mm in 0.02 steps) is tested for overlap with the sled. Rest = the clear "
               "pose with the lowest centre of mass (gravity only, no friction). Tail held = lift fixed at 0, the pivot that build.py:400 to "
               "build.py:407 and both reviews assume. Lifts are read at the front lower edge (local Y +7), the crimp top centre (0) and the finger face top (-7). Because the flat "
               "scan turned up a seat the claim does not have, `verify_M6.py K-41b` repeats the pose search there (hold centre 75.1, tilt -8 to 4 "
               "degrees) and at setting 65, takes the rest attitude and slides the grip outboard in it until it is blocked. Marks: every level "
               "up-facing face of all five parts by height, pieces and holes, and build.py read for any other feature.",
        verdict='partly',
        reason="Notches, teeth, rib end, tail gaps, the stale text and the absence of any setting mark are as claimed. But the meshes hold a fifth "
               "seat at hold centre 75.00 to 75.25 (reach 65 mm) carried by the 1 mm tooth alone on 30 mm2 (23 mm2 once the grip droops), so "
               "'nothing latched from 65 to 88' and 'never seats' are not exact; and a free unlatched grip rests at 3.75 degrees with its front "
               "3.8 mm up, or almost level and 0.7 mm up beyond 75, not at 5.7 degrees and 4.7 mm.",
        not_checked="Whether a sliding grip really drops into the fifth seat or the next notch under a pull, and whether a print keeps the 0.25 mm "
                    "window; the fifth seat fully drooped at its outboard limit (75.25) is calculated, not measured; friction, sideways play and "
                    "the frame were left out of the pose search; only player B's grip was measured."),
}


def assemble():
    res = {k: json.loads((SCRATCH / (k + '.json')).read_text(encoding='utf-8')) for k in list(TEXT) + ['K-41b']}
    rows = {'K-35': rows_k35(res['K-35']), 'K-39': rows_k39(res['K-39']), 'K-41': rows_k41(res['K-41'], res['K-41b'])}
    out, md = [], []
    for k, t in TEXT.items():
        def cell(text, unit):
            return text if unit == '-' else text + ' ' + unit
        out.append(dict(cluster=k, role='measure', verdict=t['verdict'],
                        numbers=[dict(quantity=q, claimed=cell(c, u), measured=cell(m, u)) for q, c, m, u in rows[k]],
                        reason=t['reason'], not_checked=t['not_checked']))
        md += [f"## {k} {t['title']}", '', f"**Claim as understood.** {t['claim']}", '', f"**Method.** {t['method']}", '',
               '| quantity | claimed | measured | unit |', '|---|---|---|---|']
        md += [f'| {q} | {c} | {m} | {u} |' for q, c, m, u in rows[k]]
        md += ['', f"**Verdict: {t['verdict']}.** {t['reason']}", '', f"**Not checked.** {t['not_checked']}", '']
    for row in sum(rows.values(), []):
        assert all('|' not in c for c in row), row
    (HERE.parent / 'verify_M6.json').write_text(json.dumps(out, indent=2), encoding='utf-8')
    (HERE.parent / 'verify_M6.md').write_text('\n'.join(md), encoding='utf-8')
    print('wrote', HERE.parent / 'verify_M6.json', 'and', HERE.parent / 'verify_M6.md')
    for o in out:
        print(o['cluster'], o['verdict'], len(o['numbers']), 'rows')


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else ''
    if what == 'K-35':
        k35()
    elif what == 'K-39':
        k39()
    elif what == 'K-41':
        k41()
    elif what == 'K-41b':
        k41b()
    elif what == 'assemble':
        assemble()
    else:
        raise SystemExit(__doc__)
