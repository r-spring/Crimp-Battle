"""verify_M1.py: measure skeptic, clusters K-11 (grip tooth roots) and K-12 (sled notch lands), Crimp Battle v18.

Written from scratch. Reads v18's exported STLs and model.json in place (read only) and writes one raw JSON.

    python verify_M1.py [v18 folder] [raw json path]

Defaults: the v18 folder named below; raw JSON in ..\\work\\verify_M1\\verify_M1_raw.json (scratch, not committed).

How each number is made
  sections        Manifold.slice at heights that lie on no face, split into connected regions.
  plane heights   the horizontal faces of the STL inside an XY window, grouped by Z, with their area.
  bearing bands   the grip is slid toward its palm by the measured fit plus EPS and intersected with the sled;
                  each sliver's volume / thickness is a band area, its Z range is the band, its centroid the
                  height of a uniform-pressure resultant.
  print pose      the print STL is compared vertex for vertex with the assembly STL moved by one translation.
  stresses        root bending of a short cantilever, sigma = 6 F a / (b t^2), t along the pull (Y), b across (X),
                  a = distance from the root plane to the load line. Only measured b, t, a go in.
"""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold, Mesh

V18 = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r'C:\Users\rober\Documents\3D Designs\Crimp Battle\v18')
RAW = (Path(sys.argv[2]) if len(sys.argv) > 2
       else Path(__file__).resolve().parents[1] / 'work' / 'verify_M1' / 'verify_M1_raw.json')
EPS = 0.0625      # slide past first contact, mm (exact in binary, so band areas are exact)
LAYER = 0.2       # layer height of the brief's print profile, mm
PULL = 1000.0     # service load per hold, N (brief)
E_PETG = 2000.0   # MPa, ASSUMED typical printed PETG modulus; used only for the tooth deflection line
NU_PETG = 0.38    # ASSUMED


def r4(v):
    return round(float(v), 4)


def load(path):
    """STL -> (trimesh, manifold solid), the same conversion build.py:331-335 uses."""
    t = trimesh.load_mesh(path, process=True)
    m = Manifold(Mesh(np.asarray(t.vertices, dtype=np.float32), np.asarray(t.faces, dtype=np.uint32)))
    assert str(m.status()) == 'Error.NoError', (str(path), str(m.status()))
    return t, m


def u_of(interval, sign):
    """A Y interval as distance from the seam toward that player's palm (u = sign * Y)."""
    a, b = sign * interval[0], sign * interval[1]
    return [r4(min(a, b)), r4(max(a, b))]


def regions(section, sign=1.0):
    """Connected regions of a 2D section, with bounds, size and whether each is a plain rectangle."""
    out = []
    for c in section.decompose():
        x0, y0, x1, y1 = c.bounds()
        out.append(dict(x=[r4(x0), r4(x1)], u=u_of([y0, y1], sign), dx=r4(x1 - x0), du=r4(y1 - y0),
                        area=r4(c.area()), rectangle=bool(abs(c.area() - (x1 - x0) * (y1 - y0)) < 1e-3)))
    return sorted(out, key=lambda r: (r['u'][0], r['x'][0]))


def flat_faces(t, win, sign):
    """Area of the horizontal faces looking along sign*Z whose corners all lie in win, keyed by height."""
    tri = t.triangles
    lo = np.array([win[0], win[2], win[4]]) - 1e-6
    hi = np.array([win[1], win[3], win[5]]) + 1e-6
    sel = np.all((tri >= lo) & (tri <= hi), axis=(1, 2)) & (sign * t.face_normals[:, 2] > 0.999)
    out = {}
    for z, a in zip(tri[sel][:, 0, 2], t.area_faces[sel]):
        out[f'{z:.4f}'] = out.get(f'{z:.4f}', 0.0) + float(a)
    return {k: r4(v) for k, v in sorted(out.items(), key=lambda kv: float(kv[0]))}


def bands(grip, sled, sign, slide):
    """Interference slivers after sliding the grip toward its palm by slide.

    Returns (bands, flat): bands have volume; flat are zero-volume leftovers of two faces that only touch
    (the tall tooth's tip lies in the plane of the notch floor), kept apart so they never enter the arithmetic.
    """
    out, flat = [], []
    for c in (grip.translate([0.0, sign * slide, 0.0]) ^ sled).decompose():
        x0, y0, z0, x1, y1, z1 = c.bounding_box()
        box = dict(x=[r4(x0), r4(x1)], u=u_of([y0, y1], sign), z=[r4(z0), r4(z1)])
        if c.volume() < 1e-6:
            flat.append(box)
            continue
        mesh = c.to_mesh()
        tm = trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts), process=False)
        thick = y1 - y0
        out.append(dict(box, thickness=r4(thick), volume=r4(c.volume()), area=r4(c.volume() / thick),
                        height=r4(z1 - z0), centroid_z=r4(tm.center_mass[2])))
    return sorted(out, key=lambda b: -b['u'][0]), flat


def print_pose(t_asm, t_prt):
    """Is the print STL the assembly STL moved by one translation? Largest vertex mismatch after that move."""
    a = np.asarray(t_asm.vertices, dtype=float)
    p = np.asarray(t_prt.vertices, dtype=float)
    shift = p.min(axis=0) - a.min(axis=0)
    d = np.linalg.norm((a + shift)[:, None, :] - p[None, :, :], axis=2)
    return dict(shift=[r4(v) for v in shift], vertices=[len(a), len(p)], faces=[len(t_asm.faces), len(t_prt.faces)],
                max_vertex_mismatch=float(max(d.min(axis=1).max(), d.min(axis=0).max())),
                print_z_range=[r4(p[:, 2].min()), r4(p[:, 2].max())])


def profile_x(m, x):
    """Outline of the cut at X = x as (y, z) polygons. rotate([0,90,0]) maps (x,y,z) to (z,y,-x)."""
    return [np.asarray(p)[:, ::-1] for p in m.rotate([0.0, 90.0, 0.0]).slice(-x).to_polygons()]


def corner_report(polys, win):
    """Edges of the outline that lie wholly in win=(y0,y1,z0,z1): any that is neither vertical nor horizontal
    would be a fillet or a chamfer."""
    y0, y1, z0, z1 = win
    edges = skew = 0
    ys, zs = set(), set()
    for p in polys:
        for a, b in zip(p, np.roll(p, -1, axis=0)):
            if all(y0 <= v[0] <= y1 and z0 <= v[1] <= z1 for v in (a, b)):
                edges += 1
                skew += int(abs(a[0] - b[0]) > 1e-5 and abs(a[1] - b[1]) > 1e-5)
                ys.update((r4(a[0]), r4(b[0])))
                zs.update((r4(a[1]), r4(b[1])))
    return dict(window_yz=list(win), edges=edges, edges_neither_vertical_nor_horizontal=skew,
                y_levels=sorted(ys), z_levels=sorted(zs))


def rib_side(sled_t, sled, sign):
    """The centre rib on one side of the seam: pieces at Z 14, notches, floor and top heights."""
    res = {}
    lo_u = 4.05                                   # just outboard of the centre bridge (ends at u = 4)
    win = CrossSection.square([30.5, 50.0]).translate([-15.25, lo_u if sign > 0 else -(lo_u + 50.0)])
    full = regions(sled.slice(14.0), sign)
    for z in (12.9, 13.5, 14.0):
        res[f'rib_pieces_z{z}'] = regions(sled.slice(z) ^ win, sign)
    pieces = res['rib_pieces_z14.0']
    for p in pieces:                              # isolated = the same region exists in the unclipped section
        p['isolated_in_full_section'] = any(f['x'] == p['x'] and f['u'] == p['u'] for f in full)
    res['notches_u'] = [dict(u=[a['u'][1], b['u'][0]], width=r4(b['u'][0] - a['u'][1]),
                             centre=r4((a['u'][1] + b['u'][0]) / 2)) for a, b in zip(pieces, pieces[1:])]
    y = (18.74, 46.26) if sign > 0 else (-46.26, -18.74)
    res['up_faces_by_z'] = flat_faces(sled_t, (-15.1, 15.1, y[0], y[1], 12.0, 16.0), +1)
    return res


def grip_side(letter, sign, sled, rib):
    t, g = load(V18 / 'assembly' / f'adjustable_crimp_{letter}.stl')
    lo, hi = t.bounds
    res = dict(bounds_min=[r4(v) for v in lo], bounds_max=[r4(v) for v in hi])
    bar = t.vertices[t.vertices[:, 2] > 19.0]
    res['crimp_bar_u'] = u_of([bar[:, 1].min(), bar[:, 1].max()], sign)
    res['hold_centre_measured'] = r4(sum(res['crimp_bar_u']) / 2)
    res['channel_down_faces_by_z'] = flat_faces(t, (-15.6, 15.6, lo[1], hi[1], 12.0, 17.0), -1)
    islands = {}
    for z in (12.5, 13.5, 14.5, 15.9):
        regs = regions(g.slice(z), sign)
        islands[z] = [r for r in regs if r['x'][0] > -15.45 and r['x'][1] < 15.45]
        res[f'islands_in_channel_z{z}'] = islands[z]
        if z == 15.9:
            res['regions_z15.9'] = len(regs)
            res['channel_walls_x_z15.9'] = [r4(max(r['x'][1] for r in regs if r['x'][1] < -15.2)),
                                            r4(min(r['x'][0] for r in regs if r['x'][0] > 15.2))]
    roots = islands[15.9]
    assert len(roots) == 2 and len(islands[13.5]) == 1, 'expected two tooth roots, one of them tall'
    tall_u = islands[13.5][0]['u']
    tooth1 = next(r for r in roots if r['u'] == tall_u)          # the tall tooth
    tooth2 = next(r for r in roots if r['u'] != tall_u)
    res['tooth1_root'], res['tooth2_root'] = tooth1, tooth2
    res['root_area_total'] = r4(tooth1['area'] + tooth2['area'])
    walls = res['channel_walls_x_z15.9']
    res['tooth_end_gap_to_channel_wall_x'] = [r4(tooth1['x'][0] - walls[0]), r4(walls[1] - tooth1['x'][1])]
    pieces = rib['rib_pieces_z14.0']
    fits = {}
    for name, tooth in (('tooth1', tooth1), ('tooth2', tooth2)):
        ahead = min((p for p in pieces if p['u'][0] >= tooth['u'][1] - 1e-6), key=lambda p: p['u'][0])
        behind = max((p for p in pieces if p['u'][1] <= tooth['u'][0] + 1e-6), key=lambda p: p['u'][1])
        fits[name] = dict(gap_to_palm_side_wall=r4(ahead['u'][0] - tooth['u'][1]),
                          gap_to_seam_side_wall=r4(tooth['u'][0] - behind['u'][1]), land_ahead_u=ahead['u'])
    res['fit'] = fits
    fit = fits['tooth1']['gap_to_palm_side_wall']
    res['overlap_volume_at_fit_minus_eps'] = r4((g.translate([0.0, sign * (fit - EPS), 0.0]) ^ sled).volume())
    res['bands_at_fit_plus_eps'], res['zero_volume_touching_faces'] = bands(g, sled, sign, fit + EPS)
    assert len(res['bands_at_fit_plus_eps']) == 2, 'expected exactly two bearing bands, one per tooth'
    t_p = trimesh.load_mesh(V18 / 'print' / f'adjustable_crimp_{letter}.stl', process=True)
    res['print_pose'] = print_pose(t, t_p)
    return res, g


def main():
    model = json.loads((V18 / 'model.json').read_text(encoding='utf-8'))
    settings = [float(v) for v in model['hold_positions_mm']]
    sled_t, sled = load(V18 / 'assembly' / 'low_captured_sled.stl')
    raw = dict(inputs=dict(v18=str(V18), eps_mm=EPS, layer_mm=LAYER, pull_N=PULL, hold_positions_mm=settings,
                           reach_mm=model['reach_mm'], hold_defaults=model['hold_defaults'],
                           print_orientation_text=sorted({p['print_orientation'] for p in model['parts']})),
               sled={}, grips={}, land_by_setting={}, corners={})
    solids = {}
    for letter, sign in (('a', -1.0), ('b', 1.0)):
        raw['sled'][letter] = rib_side(sled_t, sled, sign)
        raw['grips'][letter], solids[letter] = grip_side(letter, sign, sled, raw['sled'][letter])
        # which piece of rib each tooth bears on, at each of the four settings
        g = raw['grips'][letter]
        rows = []
        for hp in settings:
            shift = hp - g['hold_centre_measured']
            row = dict(setting=hp)
            for name in ('tooth1', 'tooth2'):
                face = g[f'{name}_root']['u'][1] + shift
                piece = min((p for p in raw['sled'][letter]['rib_pieces_z14.0'] if p['u'][0] >= face - 1e-6),
                            key=lambda p: p['u'][0])
                row[name] = dict(tooth_centre_u=r4(face - g[f'{name}_root']['du'] / 2), bears_on_u=piece['u'],
                                 thickness=piece['du'], gap=r4(piece['u'][0] - face))
            rows.append(row)
        raw['land_by_setting'][letter] = rows
    sled_p = trimesh.load_mesh(V18 / 'print' / 'low_captured_sled.stl', process=True)
    raw['sled']['print_pose'] = print_pose(sled_t, sled_p)

    # corners: outline of the cut at X = 1 (on no face) around the tall tooth, the short tooth and one land
    gb = raw['grips']['b']
    prof_g = profile_x(solids['b'], 1.0)
    for name in ('tooth1', 'tooth2'):
        u = gb[f'{name}_root']['u']
        raw['corners'][f'grip_b_{name}'] = corner_report(prof_g, (u[0] - 1.0, u[1] + 1.0, 12.9, 16.1))
    land = gb['fit']['tooth1']['land_ahead_u']
    raw['corners']['sled_land_ahead_of_tooth1'] = corner_report(profile_x(sled, 1.0),
                                                                (land[0] - 2.6, land[1] + 0.1, 12.9, 15.1))

    # ---------------------------------------------------------------- arithmetic on the measured values (grip B)
    down = {float(k): v for k, v in gb['channel_down_faces_by_z'].items()}
    up = {float(k): v for k, v in raw['sled']['b']['up_faces_by_z'].items()}
    roof = max(down, key=down.get)                       # the largest downward face in the channel is its roof
    tips = sorted(z for z in down if z < roof)           # the other downward faces are the tooth tips
    floor, rib_top = min(up), max(up)
    b1, b2 = gb['bands_at_fit_plus_eps'][0], gb['bands_at_fit_plus_eps'][1]     # sorted palm-most first = tooth 1
    assert b1['u'][0] > b2['u'][0] and abs(b1['thickness'] - EPS) < 1e-4
    t1, t2 = gb['tooth1_root'], gb['tooth2_root']
    lands = [p for p in raw['sled']['b']['rib_pieces_z14.0'] if p['du'] < 3.0]
    block = raw['sled']['b']['rib_pieces_z14.0'][-1]                           # the rib's outer end block
    b_t, t_t, b_l, t_l = t1['dx'], t1['du'], lands[0]['dx'], lands[0]['du']
    S_t, S_l = b_t * t_t ** 2 / 6.0, b_l * t_l ** 2 / 6.0
    S_block = block['dx'] * block['du'] ** 2 / 6.0
    arm = dict(tooth1=roof - b1['centroid_z'], land1=b1['centroid_z'] - floor,
               tooth2=roof - b2['centroid_z'], land2=b2['centroid_z'] - floor)
    share1 = b1['area'] / (b1['area'] + b2['area'])
    st = lambda F, a: F * a / S_t
    sl = lambda F, a: F * a / S_l
    cases = {}
    for label, F1 in (('share by bearing area', share1 * PULL), ('all on tooth 1', PULL), ('all on tooth 2', 0.0),
                      ('split that equalises the two roots', PULL * arm['tooth2'] / (arm['tooth1'] + arm['tooth2']))):
        F2 = PULL - F1
        cases[label] = dict(F1=r4(F1), F2=r4(F2), tooth1_root=r4(st(F1, arm['tooth1'])), tooth2_root=r4(st(F2, arm['tooth2'])),
                            land1_root=r4(sl(F1, arm['land1'])), land2_root=r4(sl(F2, arm['land2'])))
    z_star = (roof * S_l + floor * S_t) / (S_l + S_t)    # load line where tooth root and land root are equally stressed
    line = [dict(load_line_z=r4(z), tooth_arm=r4(roof - z), land_arm=r4(z - floor),
                 tooth_root_MPa_per_100N=r4(st(100.0, roof - z)), land_root_MPa_per_100N=r4(sl(100.0, z - floor)))
            for z in (floor, (floor + rib_top) / 2, z_star, rib_top)]
    strengths = (9.0, 17.0, 18.0, 23.0, 25.0, 34.0, 35.0)
    thresholds = [dict(strength_MPa=s,
                       tooth1_force_N=r4(s * S_t / arm['tooth1']), pull_at_area_share_N=r4(s * S_t / arm['tooth1'] / share1),
                       tooth2_alone_N=r4(s * S_t / arm['tooth2']),
                       land1_force_N=r4(s * S_l / arm['land1']), land1_pull_at_area_share_N=r4(s * S_l / arm['land1'] / share1),
                       land2_alone_N=r4(s * S_l / arm['land2'])) for s in strengths]
    by_pull = [dict(pull_N=p, tooth1_root_area_share=r4(st(share1 * p, arm['tooth1'])), tooth1_root_alone=r4(st(p, arm['tooth1'])),
                    land1_root_area_share=r4(sl(share1 * p, arm['land1'])), land1_root_alone=r4(sl(p, arm['land1'])),
                    land2_root_tooth2_alone=r4(sl(p, arm['land2']))) for p in (250.0, 400.0, 600.0, 1000.0, 2000.0)]
    G = E_PETG / (2 * (1 + NU_PETG))
    I_t, A_t, a1 = b_t * t_t ** 3 / 12.0, b_t * t_t, arm['tooth1']
    defl = dict(force_N=500.0, bending=r4(500.0 * a1 ** 3 / (3 * E_PETG * I_t)), shear=r4(1.2 * 500.0 * a1 / (G * A_t)))
    defl['total'] = r4(defl['bending'] + defl['shear'])
    rp_g, rp_s = gb['print_pose']['shift'][2], raw['sled']['print_pose']['shift'][2]
    raw['calc'] = dict(
        roof_z=roof, tooth_tip_z=tips, rib_top_z=rib_top, notch_floor_z=floor, gap_rib_top_to_roof=r4(roof - rib_top),
        roof_to_floor=r4(roof - floor), tooth_root_b_t=[b_t, t_t], land_root_b_t=[b_l, t_l], land_height=r4(rib_top - floor),
        S_tooth_mm3=r4(S_t), S_land_mm3=r4(S_l), arms_mm={k: r4(v) for k, v in arm.items()},
        band_area_mm2=[b1['area'], b2['area']], share_on_tooth1_by_bearing_area=r4(share1),
        cases_at_1000N=cases, stress_vs_load_line_tooth1_band=line,
        equal_stress_load_line_z=r4(z_star), pair_floor_MPa_at_equal_split=r4(st(PULL / 2, roof - z_star)),
        tooth_floor_MPa_equal_split_load_at_rib_top=r4(st(PULL / 2, roof - rib_top)),
        MPa_per_100N_on_the_tooth=dict(tooth1_root=r4(st(100.0, arm['tooth1'])), tooth2_root=r4(st(100.0, arm['tooth2'])),
                                       land1_root=r4(sl(100.0, arm['land1'])), land2_root=r4(sl(100.0, arm['land2']))),
        thresholds=thresholds, by_pull=by_pull,
        end_block=dict(thickness=block['du'], S_mm3=r4(S_block),
                       root_MPa_at_area_share=r4(share1 * PULL * arm['land1'] / S_block),
                       root_MPa_tooth1_alone=r4(PULL * arm['land1'] / S_block)),
        shear_MPa=dict(both_tooth_roots=r4(PULL / gb['root_area_total']), one_tooth_root=r4(PULL / t1['area']),
                       tooth1_root_at_area_share=r4(share1 * PULL / t1['area']),
                       land_at_area_share=r4(share1 * PULL / lands[0]['area']), land_alone=r4(PULL / lands[0]['area'])),
        bearing_MPa_both_bands=r4(PULL / (b1['area'] + b2['area'])),
        tooth1_deflection_mm_at_500N_ASSUMED_E=defl,
        print=dict(grip_root_plane_print_z=r4(roof + rp_g), grip_root_layers=r4((roof + rp_g) / LAYER),
                   grip_tip_print_z=[r4(z + rp_g) for z in tips],
                   sled_notch_floor_print_z=r4(floor + rp_s), sled_floor_layers=r4((floor + rp_s) / LAYER),
                   sled_rib_top_print_z=r4(rib_top + rp_s)))
    RAW.parent.mkdir(parents=True, exist_ok=True)
    RAW.write_text(json.dumps(raw, indent=1, default=float, allow_nan=False), encoding='utf-8')
    print(json.dumps(raw['calc'], indent=1, default=float))


if __name__ == '__main__':
    main()
