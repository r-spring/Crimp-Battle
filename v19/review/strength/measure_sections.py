"""S- strength review of Crimp Battle v18: section measurements on the exported meshes.

Reads v18/assembly/*.stl (read only) and writes sections.json next to this file.
Hand calculations, NOT FEA. Every load case and formula is printed in the JSON.
Run: python measure_sections.py [path-to-v18]
"""
from pathlib import Path
import json, math, sys
import numpy as np
import trimesh
from shapely.geometry import Polygon, GeometryCollection, box as sbox, LineString

HERE = Path(__file__).resolve().parent
V18 = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r'C:\Users\rober\Documents\3D Designs\Crimp Battle\v18')
F = 1000.0          # design's assumed pull per player, N
RHO = 1.27e-3       # PETG density g/mm3 (Bambu PETG HF / Basic TDS: 1.25-1.28 g/cm3)

def load(name):
    return trimesh.load_mesh(V18 / 'assembly' / f'{name}.stl', process=True)

def region(mesh, origin, normal, cols):
    cut = mesh.section(plane_origin=origin, plane_normal=normal)
    if cut is None:
        return GeometryCollection()
    reg = GeometryCollection()
    for loop in cut.discrete:
        reg = reg.symmetric_difference(Polygon(loop[:, cols]).buffer(0))
    return reg

def props(reg):
    """Area, centroid and second moment about a horizontal axis (2nd coordinate is 'up')."""
    polys = [reg] if reg.geom_type == 'Polygon' else [g for g in reg.geoms if g.geom_type == 'Polygon']
    A = Sz = Izz = 0.0
    for p in polys:
        from shapely.geometry.polygon import orient
        p = orient(p, 1.0)
        for ring in [p.exterior, *p.interiors]:
            pts = np.asarray(ring.coords)[:-1]
            x, z = pts[:, 0], pts[:, 1]
            nx, nz = np.roll(x, -1), np.roll(z, -1)
            c = x * nz - nx * z
            A += c.sum() / 2; Sz += ((z + nz) * c).sum() / 6; Izz += ((z * z + z * nz + nz * nz) * c).sum() / 12
    cz = Sz / A; I = Izz - A * cz * cz
    lo, hi = reg.bounds[1], reg.bounds[3]
    return dict(area_mm2=A, centroid_mm=cz, I_mm4=I, low_mm=lo, high_mm=hi)

def chord(reg, p0, p1):
    """Material lengths along a line: list of (start,end) intervals."""
    inter = reg.intersection(LineString([p0, p1]))
    segs = [inter] if inter.geom_type == 'LineString' else list(getattr(inter, 'geoms', []))
    out = []
    for s in segs:
        if s.length > 1e-6:
            c = np.asarray(s.coords); out.append([round(float(c[:, 0].min()), 3), round(float(c[:, 0].max()), 3)] if abs(p0[1]-p1[1]) < 1e-9 else [round(float(c[:, 1].min()), 3), round(float(c[:, 1].max()), 3)])
    return sorted(out)

R = {}
fa, fb, sl, gb = load('compact_frame_a'), load('compact_frame_b'), load('low_captured_sled'), load('adjustable_crimp_b')
R['masses_g'] = {n: round(m.volume * RHO, 1) for n, m in
                 dict(compact_frame_a=fa, compact_frame_b=fb, low_captured_sled=sl, adjustable_crimp_b=gb).items()}

# ---------------------------------------------------------------- grip (B at default hold 55)
HP = 55.0
def gy(local): return HP + local
grip = {}
for name, local in (('hook_centre', -40.0), ('between_teeth', -25.0), ('front_of_teeth', -12.0)):
    reg = region(gb, [0, gy(local), 0], [0, 1, 0], [0, 2])
    p = props(reg)
    p['legs_at_z12_x_intervals'] = chord(reg, (-45, 12.0), (45, 12.0))
    p['plate_at_x29_z_intervals'] = chord(reg, (29, 5), (29, 35))
    p['plate_at_x0_z_intervals'] = chord(reg, (0, 5), (0, 35))
    grip[name] = p
# Tooth roots: horizontal section just below the channel roof (z=15.9) inside the channel |x|<15.5
reg = region(gb, [0, 0, 15.9], [0, 0, 1], [0, 1]).intersection(sbox(-15.4, 0, 15.4, 200))
grip['tooth_root_section_z15.9'] = dict(area_mm2=round(reg.area, 2),
    y_extent=[[round(g.bounds[1], 3), round(g.bounds[3], 3)] for g in (reg.geoms if hasattr(reg, 'geoms') else [reg])])
R['grip'] = grip

# Grip body bending between tooth 1 and the crimp root (local -20 .. -7): the couple F*(zf-14)
# travels from the crimp to the hook/front reaction pair through the hollow cartridge section.
g = grip['front_of_teeth']; A, cz, I = g['area_mm2'], g['centroid_mm'], g['I_mm4']
body = {}
for zf in (26.3, 28.8):
    M = F * (zf - 14.0) - F * (cz - 14.0)        # couple less the axial-force offset about the centroid
    body[str(zf)] = dict(M_Nmm=round(M), top_tension_MPa=round(M * (g['high_mm'] - cz) / I + F / A, 1),
                         leg_bottom_compression_MPa=round(-M * (cz - g['low_mm']) / I + F / A, 1))
# Option: top plate 2 mm thicker (cartridge top 18.8 -> 20.8), approximated as an added 80 x 2 slab
A2 = A + 160; cz2 = (A * cz + 160 * 19.8) / A2; I2 = I + A * (cz2 - cz)**2 + 80 * 8 / 12 + 160 * (19.8 - cz2)**2
M = F * (28.8 + 2 - 14.0) - F * (cz2 - 14.0)
body['option_top_plus_2mm'] = dict(I_mm4=round(I2), M_Nmm=round(M), top_tension_MPa=round(M * (20.8 - cz2) / I2 + F / A2, 1),
                                   leg_bottom_compression_MPa=round(-M * (cz2 - 11.2) / I2 + F / A2, 1))
R['grip_body_bending'] = body

# Tooth root bending (Lewis-style cantilever): tooth 30 mm long (X), t=2 mm (Y), hangs from roof z=16.
t, b = 2.0, 30.0; S = b * t * t / 6
cases = {}
for share, label in ((1.0, 'one tooth takes all'), (2/3, 'shared by bearing area (tooth 1)'), (0.5, 'equal share')):
    P1 = F * share; arm = 16.0 - 14.0   # tooth 1 engages z 13..15, resultant z 14
    cases[label] = dict(tooth_load_N=round(P1), arm_mm=arm, root_S_mm3=S,
                        bending_MPa=round(P1 * arm / S, 1), shear_MPa=round(P1 / (b * t), 1))
R['grip_tooth_root'] = dict(note='root plane z=16 is a horizontal (layer) plane, first layer above a 31 mm bridge',
                            cases=cases)

# Grip couple and hook reaction
zt = 14.0
hook = {}
for zf in (23.8, 26.3, 28.8):
    M = F * (zf - zt)
    hook[str(zf)] = dict(couple_Nmm=round(M), R_front_at_tooth1_lever20=round(M / 20), R_front_at_deck_lever40=round(M / 40))
R['grip_couple'] = dict(teeth_force_height_z=zt, cases=hook,
                        note='Hook centre local y -40; front reaction first at tooth-1 bottom (local -20, zero gap) or at the deck (0.2 mm gap)')

# Hook lip contact, from build.py profiles (flank slope dx/dz identical on male and female)
slope = (7.3 - 3.454545) / (12.62 - 9.8)
xf = lambda z, lift: 3.454545 + (z - lift - (9.8 - 0.55)) * slope
xm = lambda z: 4 + (z - 10.8) * 3 / 2.2
# parallel flanks: the lift that brings the female flank onto the male flank
lift = ((4 - 10.8 * 3 / 2.2) - (3.454545 - 9.25 * slope)) / (-slope)
z_lo = 11.2 + lift; z_hi = 13.0
ang = math.atan(slope)                      # flank angle from vertical
strip = (z_hi - z_lo) / math.cos(ang)
area = strip * 12.0 * 4
hk = dict(flank_slope_dx_dz=round(slope, 4), flank_angle_from_horizontal_deg=round(90 - math.degrees(ang), 1),
          catch_lift_mm=round(lift, 3), contact_z=[round(z_lo, 3), z_hi], contact_strip_mm=round(strip, 3),
          contact_strip_in_cartridge_layers_from_bed_mm=[0, round(z_hi - z_lo, 3)],
          horizontal_engagement_per_flank_mm=round(7.0 - xm(z_lo), 3), contact_area_4_flanks_mm2=round(area, 1))
for Rv in (300, 615, 740):
    N = Rv / math.sin(ang)        # normal from vertical component (normal is ang from horizontal)
    H = Rv / math.tan(ang)
    hk[f'R{Rv}'] = dict(normal_total_N=round(N), bearing_MPa=round(N / area, 1), splay_per_flank_N=round(H / 4),
                        outer_leg_root_bending_MPa_12mm=round((H / 4) * 5.1 / (12 * 3.7**2 / 6), 1),
                        outer_leg_root_bending_MPa_22mm=round((H / 4) * 5.1 / (22 * 3.7**2 / 6), 1),
                        crown_plate_2p2mm_bending_MPa_22mm=round((H / 4) * 5.1 / (22 * 2.2**2 / 6), 1),
                        first_layers_peel_MPa=round((Rv/4)/(3.7*12) + 6*(Rv/4)*1.85/(12*3.7**2), 1),
                        rail_neck_tension_MPa=round(Rv / (2 * 2 * xm(11.0) * 12), 1))
R['hook'] = hk

# ---------------------------------------------------------------- sled
sled = {}
reg = region(sl, [0, 0, 14.0], [0, 0, 1], [0, 1]).intersection(sbox(-15.4, 4, 15.4, 54))
sled['rib_at_z14_y_intervals_along_x0'] = chord(reg, (0, 4), (0, 54))
for y in (0.0, 15.0, 20.0, 22.5):
    reg = region(sl, [0, y, 0], [0, 1, 0], [0, 2]); p = props(reg)
    p['stress_top_MPa'] = {str(z): round(F / p['area_mm2'] + F * (z - p['centroid_mm']) * (p['high_mm'] - p['centroid_mm']) / p['I_mm4'], 2) for z in (23.8, 28.8)}
    p['stress_at_notch_floor_z13_MPa'] = {str(z): round(F / p['area_mm2'] + F * (z - p['centroid_mm']) * (13.0 - p['centroid_mm']) / p['I_mm4'], 2) for z in (23.8, 28.8)}
    sled[f'y{y}'] = p
# Land between notches: 2.5 mm thick (Y), 30 mm (X), 2 mm tall (z 13..15), root z=13
land = {}
for P1, arm, lab in ((F * 2/3, 1.0, 'tooth 1 share 2/3, resultant z14'), (F, 1.0, 'tooth 1 takes all'), (F/3, 1.5, 'tooth 2 share 1/3, resultant z14.5')):
    land[lab] = dict(load_N=round(P1), bending_MPa=round(6 * P1 * arm / (30 * 2.5**2), 1), shear_MPa=round(P1 / (30 * 2.5), 1))
sled['notch_land'] = land
R['sled'] = sled

# ---------------------------------------------------------------- frame seam
seam = {}
ra = region(fa, [0, -0.05, 0], [0, 1, 0], [0, 2]); rb = region(fb, [0, 0.05, 0], [0, 1, 0], [0, 2])
seam['A_at_y-0.05'] = props(ra); seam['B_at_y+0.05'] = props(rb)
rt = region(fa, [0, 0.5, 0], [0, 1, 0], [0, 2])
seam['A_teeth_at_y+0.5'] = dict(area_mm2=round(rt.area, 1), bounds=list(np.round(rt.bounds, 3)))
rt = region(fa, [0, 5.5, 0], [0, 1, 0], [0, 2])
seam['A_teeth_at_y+5.5'] = dict(area_mm2=round(rt.area, 1), bounds=list(np.round(rt.bounds, 3)))
# Socket walls of B (horizontal section at z=2 and z=12)
for z in (2.0, 12.0):
    reg = region(fb, [0, 0, z], [0, 0, 1], [0, 1])
    seam[f'B_socket_walls_z{z}'] = {f'y{y}': chord(reg, (40, y), (75, y)) for y in (0.3, 3.0, 6.0, 6.5)}
# Opening moment: palm thrust F at height zp, bearing resultant near top, tooth tension resultant at z~6.3
cz = seam['A_at_y-0.05']['centroid_mm']
op = {}
for zp in (20.0, 24.0, 28.0):
    for zc in (19.0, 17.3):
        T = F * (zp - zc) / (zc - 6.3)
        op[f'palm_z{zp}_bearing_z{zc}'] = dict(tooth_tension_total_N=round(T), per_tooth_N=round(T / 2),
            outboard_wall_splay_N=round(T / 2), outboard_wall_root_MPa=round((T / 2) * 3.7 / (19 * 3.8**2 / 6), 1))
seam['opening'] = op
reg = region(fb, [0, 60, 0], [0, 1, 0], [0, 2]); p = props(reg)
for zp in (24.0, 28.0):
    M = F * (zp - p['centroid_mm'])
    p[f'palm_z{zp}'] = dict(top_MPa=round(-F / p['area_mm2'] - M * (p['high_mm'] - p['centroid_mm']) / p['I_mm4'], 1),
                            bottom_MPa=round(-F / p['area_mm2'] + M * (p['centroid_mm'] - p['low_mm']) / p['I_mm4'], 1))
seam['frame_section_y60_free_of_table'] = p
seam['eccentricity_palm24_mm'] = round(24 - cz, 2)
R['seam'] = seam

# ---------------------------------------------------------------- palm ramp and thumb
palm = {}
for z in (15.0, 25.0):
    reg = region(fb, [0, 0, z], [0, 0, 1], [0, 1]).intersection(sbox(-57.5, 105, 57.5, 140))
    palm[f'z{z}'] = dict(area_mm2=round(reg.area, 1), bounds=list(np.round(reg.bounds, 2)))
palm['bending_at_z15_MPa_F_at_z25'] = round(F * 10 / (114 * 21.2**2 / 6), 2)
R['palm'] = palm
thumb = dict(wall_inplane_S_mm3=14 * 10**2 / 6,
             wall_inplane_MPa_300N_propped=round(3 * 300 * 56 / 16 / (14 * 10**2 / 6), 1),
             brace_euler_N=round(math.pi**2 * 1540 * (14 * 10**3 / 12) / 85**2),
             screen_vertical_100N_wall_MPa=18.4, screen_vertical_100N_brace_MPa=26.0)
R['thumb'] = thumb

out = HERE / 'sections.json'
out.write_text(json.dumps(R, indent=1, default=float) + '\n', encoding='utf-8')
print(json.dumps(R, indent=1, default=float))
