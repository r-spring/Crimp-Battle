"""verify_C2.py: consequence checks for K-14 (tail hook) and K-17 (grip body between teeth and crimp).

Hand calculations only; no mesh is read and nothing is sliced. Inputs are v18 build.py parameters
(line numbers in the comments) and the numbers the two cluster files give as measured. Every number
this prints is "calculated".

Run:  python verify_C2.py <out.json>
"""
import json
import math
import sys

# ------------------------------------------------------------------ inputs
SETTINGS = [50, 55, 60, 65]            # hold_positions_mm (build.py:23)
SLED_END = 55.0                        # sled_length_mm / 2 (build.py:18)
DECK_Z, GRIP_BOT, GRIP_TOP = 11.0, 11.2, 18.8   # build.py:19, 20
TAIL = -45.0                           # hold_tail_inner_y_mm (build.py:21): rear end of the grip, local Y
HOOK_C = -40.0                         # centre of hook_local_y0/y1 = -46/-34 (build.py:43, 400)
LIP_LEN = 11.0                         # K-14: lip length in the mesh (local -45 to -34)
T1_EDGE = -19.0                        # forward bottom edge of tooth 1 (local -20 +/- 1; build.py:49-50)
Z_TOOTH = 14.0                         # tooth bearing resultant, middle of Z 13 to 15 (build.py:51)
CATCH = 1.15                           # K-14: lift before the lips catch
GAP = GRIP_BOT - DECK_Z                # 0.2 mm; deck under the legs only at Y 46 to 55 (build.py:45-46)
LEVER_TOOTH = 20.0                     # K-14: tooth-1 bottom to the hook centre
RAIL_FLANK = ((4.0, 10.8), (7.0, 13.0))        # male_rail_profile (build.py:167): half width, Z
LIP_FLANK = ((3.454545, 9.25), (7.3, 12.07))   # hook_female_profile, hook_lip_drop 0.55 (build.py:146)
ROOF_Z = 16.6                          # hook_roof_z_mm (build.py:43)
LEG_T, LEG_FACE = 3.7, 7.3             # outer leg thickness; its inner face is 7.3 from the rail centre
ROOF_T, GROOVE_W = GRIP_TOP - ROOF_Z, 14.6
OVERLAP = 0.886                        # K-14: lip under the rail head, per side
L_EFF = (22.0, 12.0)                   # S-03's two effective lengths along Y
S_IN, S_ACROSS = 34.0, 18.0            # brief: low-end PETG strengths, in-plane and across layers
E_IN, E_ACROSS = 1810.0, 1540.0        # strength_petg.md table (Bambu PETG HF TDS)
Z_FINGER = (23.8, 26.3, 28.8)          # mid-face, three-quarter height, top of the crimp (build.py:22, 199)
F = 1000.0
A_SEC, ZBAR, I_SEC = 301.5, 16.27, 1292.0     # K-17: section given by S-04
CRIMP_ROOT = -7.0                      # finger face of the crimp, local Y (build.py:199)

out = {}
r2 = lambda v, n=2: round(float(v), n)


def show(title, obj):
    print(f"\n== {title}")
    print(json.dumps(obj, indent=1))


# ------------------------------------------------------------------ K-14: flanks and contact
k = (RAIL_FLANK[1][0] - RAIL_FLANK[0][0]) / (RAIL_FLANK[1][1] - RAIL_FLANK[0][1])      # dx/dz
k_lip = (LIP_FLANK[1][0] - LIP_FLANK[0][0]) / (LIP_FLANK[1][1] - LIP_FLANK[0][1])
alpha = math.degrees(math.atan(1 / k))                    # flank angle above horizontal
hv = 1 / k                                                # wedge force / uplift, per flank, no friction
x_tip = LIP_FLANK[0][0] + k_lip * (GRIP_BOT - LIP_FLANK[0][1])
catch_check = (RAIL_FLANK[0][1] - LIP_FLANK[0][1]) - (RAIL_FLANK[0][0] - LIP_FLANK[0][0]) / k
z_top = RAIL_FLANK[1][1] - catch_check                    # rail head corner in grip coordinates
xc, zc = (x_tip + RAIL_FLANK[1][0]) / 2, (GRIP_BOT + z_top) / 2
strip = math.hypot(RAIL_FLANK[1][0] - x_tip, z_top - GRIP_BOT)
out['flank'] = dict(dx_dz=r2(k, 4), lip_dx_dz=r2(k_lip, 4), angle_deg=r2(alpha), wedge_per_uplift=r2(hv, 4),
                    lip_tip_half_width=r2(x_tip, 3), catch_lift_check=r2(catch_check, 3),
                    strip_mm=r2(strip, 3), contact_centre=[r2(xc, 3), r2(zc, 3)])
show('K-14 flank and contact strip', out['flank'])

# ------------------------------------------------------------------ K-14: which front support
d_tail = T1_EDGE - TAIL
pose = []
for hp in SETTINGS:
    d_front = SLED_END - hp - T1_EDGE                     # tooth-1 edge to the sled's end
    th_front = GAP / d_front                              # rock that closes the 0.2 mm gap
    th_hook = CATCH / d_tail                              # rock about the tooth that would catch the hook
    lift1 = d_tail * th_front
    th2 = (CATCH - lift1) / (SLED_END - hp - TAIL)        # then about the sled's end until the lips catch
    total = th_front + th2
    proud = (CATCH * d_front - d_tail * GAP) / (d_tail + d_front)   # tooth 1 proud of nominal that flips the case
    pose.append(dict(setting=hp, rock_to_land_deg=r2(math.degrees(th_front)), rock_to_catch_on_tooth_deg=r2(math.degrees(th_hook)),
                     loaded_rock_deg=r2(math.degrees(total)), lip_forward_end_gap_mm=r2(LIP_LEN * math.tan(total), 3),
                     tooth1_proud_to_flip_mm=r2(proud, 3), lever_sled_end_to_hook_mm=SLED_END - hp - HOOK_C,
                     tooth_slide_mm=r2((SLED_END - hp - T1_EDGE) * th2, 3)))
out['pose'] = pose
show('K-14 loaded pose per setting', pose)

# ------------------------------------------------------------------ K-14: uplift R at 1000 N
uplift = []
for hp in SETTINGS:
    lever = SLED_END - hp - HOOK_C
    row = dict(setting=hp, lever_mm=lever)
    for zf in Z_FINGER:
        for mu in (0.0, 0.2, 0.3):                        # friction on the tooth face resists the rock
            arm = max(0.0, (zf - Z_TOOTH) - mu * (SLED_END - hp - T1_EDGE))
            row[f'R_zf{zf}_mu{mu}'] = r2(F * arm / lever, 0)
    uplift.append(row)
out['uplift_lower_case_N'] = uplift
out['uplift_tooth_case_N'] = {f'zf{zf}': r2(F * (zf - Z_TOOTH) / LEVER_TOOTH, 0) for zf in Z_FINGER}
show('K-14 uplift R at 1000 N, front on the sled end', uplift)
show('K-14 uplift R at 1000 N, front on the tooth-1 bottom', out['uplift_tooth_case_N'])

# ------------------------------------------------------------------ K-14: section stresses per newton of uplift
aH_leg, eV_leg = ROOF_Z - zc, (LEG_FACE + LEG_T / 2) - xc            # arms at the outer leg root, Z 16.6
aH_roof, eV_roof = (ROOF_Z + ROOF_T / 2) - zc, LEG_FACE - xc         # arms at the roof corner


def coeffs(hv_):
    """Stress = coefficient x R / L. Per lip V = R/4, wedge force H = hv_ x V."""
    leg = (6 * (hv_ * aH_leg + eV_leg) / LEG_T ** 2 + 1 / LEG_T) / 4
    roof = (6 * (hv_ * aH_roof + eV_roof) / ROOF_T ** 2 + hv_ / ROOF_T) / 4
    return leg, roof


c_leg, c_roof = coeffs(hv)
c_leg_S, c_roof_S = 6 * 0.73 * 5.1 / LEG_T ** 2 / 4, 6 * 0.73 * 5.1 / ROOF_T ** 2 / 4   # S-03: wedge moment only
hv_fr = math.tan(math.radians(alpha) - math.atan(0.3))                                  # flank friction 0.3
c_leg_fr, c_roof_fr = coeffs(hv_fr)
out['arms'] = dict(leg_wedge_arm=r2(aH_leg, 3), leg_uplift_eccentricity=r2(eV_leg, 3),
                   roof_wedge_arm=r2(aH_roof, 3), roof_uplift_eccentricity=r2(eV_roof, 3),
                   leg_moment_per_V=r2(hv * aH_leg + eV_leg, 3), leg_moment_per_V_S03=r2(0.73 * 5.1, 3),
                   roof_moment_per_V=r2(hv * aH_roof + eV_roof, 3))
out['coeff_R_over_L'] = dict(leg=r2(c_leg, 4), roof=r2(c_roof, 4), leg_S03=r2(c_leg_S, 4), roof_S03=r2(c_roof_S, 4),
                             leg_flank_mu03=r2(c_leg_fr, 4), roof_flank_mu03=r2(c_roof_fr, 4),
                             leg_ratio_to_S03=r2(c_leg / c_leg_S), roof_ratio_to_S03=r2(c_roof / c_roof_S))
show('K-14 arms', out['arms'])
show('K-14 stress coefficients (MPa = c x R / L)', out['coeff_R_over_L'])

rows = []
for R in (218, 245, 308, 370, 410, 493, 490, 615, 740):
    rows.append(dict(R=R, bearing_or_peel=r2(R / (4 * LIP_LEN * OVERLAP), 1), lip_shear=r2(R / (4 * LIP_LEN * 0.87), 1),
                     leg_L22=r2(c_leg * R / 22, 1), leg_L12=r2(c_leg * R / 12, 1),
                     leg_S03_L22=r2(c_leg_S * R / 22, 1), leg_S03_L12=r2(c_leg_S * R / 12, 1),
                     roof_L22=r2(c_roof * R / 22, 1), roof_L12=r2(c_roof * R / 12, 1),
                     roof_S03_L22=r2(c_roof_S * R / 22, 1)))
out['hook_stress_MPa'] = rows
show('K-14 hook stresses by uplift', rows)

thr = {}
for name, c, lim in (('leg_9', c_leg, 9.0), ('leg_18', c_leg, S_ACROSS), ('roof_17', c_roof, 17.0), ('roof_34', c_roof, S_IN)):
    thr[name] = {f'L{int(L)}': r2(lim * L / c, 0) for L in L_EFF}
ratios_low = [(zf - Z_TOOTH) / (SLED_END - hp - HOOK_C) for hp in SETTINGS for zf in Z_FINGER[:2]]
ratios_55 = [(zf - Z_TOOTH) / (SLED_END - 55 - HOOK_C) for zf in Z_FINGER[:2]]
ratios_up = [(zf - Z_TOOTH) / LEVER_TOOTH for zf in Z_FINGER[:2]]
pull = {}
for name in ('leg_18', 'roof_34'):
    lo, hi = thr[name]['L12'], thr[name]['L22']
    pull[name] = dict(lower_case_all_settings=[r2(lo / max(ratios_low), 0), r2(hi / min(ratios_low), 0)],
                      lower_case_setting_55=[r2(lo / max(ratios_55), 0), r2(hi / min(ratios_55), 0)],
                      tooth_case=[r2(lo / max(ratios_up), 0), r2(hi / min(ratios_up), 0)])
out['uplift_thresholds_N'] = thr
out['pull_thresholds_N'] = pull
out['R_per_F'] = dict(lower=[r2(min(ratios_low), 3), r2(max(ratios_low), 3)], tooth=[r2(min(ratios_up), 3), r2(max(ratios_up), 3)])
show('K-14 uplift at which a section reaches the limit', thr)
show('K-14 pull at which a section reaches strength', pull)

# ------------------------------------------------------------------ K-14: outer lip moving out from under the rail head
i_roof = ROOF_T ** 3 / 12                                  # per mm of length
torque_per_V = hv * aH_roof + eV_roof
opening = {}
for label, factor, L in (('stiff_L22_roof_built_in', 4.0, 22.0), ('soft_L12_both_corners_turn', 2.0, 12.0)):
    K = factor * E_IN * i_roof * L / GROOVE_W
    u_rot = aH_roof * torque_per_V / K / 4                 # mm per N of uplift
    u_leg = hv * aH_leg ** 3 / (3 * E_ACROSS * L * LEG_T ** 3 / 12) / 4
    u = u_rot + u_leg
    opening[label] = dict(mm_per_N=r2(u, 5), at_R218=r2(u * 218), at_R410=r2(u * 410), R_at_overlap_lost=r2(OVERLAP / u, 0))
out['outer_lip_opening'] = opening
show('K-14 outer lip movement, bracket', opening)

# ------------------------------------------------------------------ K-14: print side (P-07)
need = 6.0 * math.tan(math.radians(math.degrees(math.atan2(2.0, 20.0)) + 1.0))    # build.py:400-404
p07 = dict(release_lift_needed=r2(need, 3), lift_margin=r2(CATCH - need, 3), margin_as_lip_width=r2((CATCH - need) * k, 3),
           catch_later_efc_0075=r2(0.075 / k, 3), catch_later_efc_015=r2(0.15 / k, 3),
           layer_overlap_under_rail_head=[r2(w - 0.3) for w in (1.05, 0.78, 0.50, 0.23)],
           layer1_overlap_after_efc=[r2(1.05 - 0.3 - e, 3) for e in (0.075, 0.15)])
out['p07'] = p07
show('K-14 print side', p07)

# ------------------------------------------------------------------ K-17: section check from build.py dimensions
parts = [(31.0, 16.0, 18.8), (2 * 6.2, 11.2, 18.8), (2 * 14.6, 16.6, 18.8), (2 * 3.7, 11.2, 18.8)]   # width, z0, z1
A = sum(w * (z1 - z0) for w, z0, z1 in parts)
zb = sum(w * (z1 - z0) * (z0 + z1) / 2 for w, z0, z1 in parts) / A
I = sum(w * (z1 - z0) ** 3 / 12 + w * (z1 - z0) * ((z0 + z1) / 2 - zb) ** 2 for w, z0, z1 in parts)
out['k17_section_from_build_py'] = dict(A=r2(A, 1), zbar=r2(zb, 3), I=r2(I, 0))
show('K-17 section from build.py dimensions', out['k17_section_from_build_py'])

c_top, c_bot = GRIP_TOP - ZBAR, ZBAR - GRIP_BOT
s_ax = F / A_SEC
m17 = (17.0 - s_ax) * I_SEC / c_top / 1000                # N.m per 1000 N
m34 = (S_IN - s_ax) * I_SEC / c_top / 1000


def body(hp, zf, npts=2601):
    """Moment along the base from the hook centre to the crimp root, front on the sled's end; N.mm at 1000 N."""
    lever = SLED_END - hp - HOOK_C
    R = F * (zf - Z_TOOTH) / lever
    ys = SLED_END - hp
    y = [HOOK_C + (CRIMP_ROOT - HOOK_C) * i / (npts - 1) for i in range(npts)]
    M = []
    for v in y:
        m = R * (v - HOOK_C)
        if v >= T1_EDGE:
            m -= F * (ZBAR - Z_TOOTH)
        if v > ys:
            m -= R * (v - ys)
        M.append(m)
    return y, M


k17 = []
for hp in SETTINGS:
    row = dict(setting=hp, front_support_local_y=SLED_END - hp,
               share_of_couple=r2(min(1.0, (CRIMP_ROOT - HOOK_C) / (SLED_END - hp - HOOK_C)), 3))
    for zf in Z_FINGER:
        y, M = body(hp, zf)
        m = M[-1] / 1000
        st, sb = s_ax + m * 1000 * c_top / I_SEC, s_ax - m * 1000 * c_bot / I_SEC
        dy = y[1] - y[0]
        slope, w = [0.0], [0.0]
        for i in range(1, len(y)):
            kap = 0.5 * (M[i] + M[i - 1]) / (E_IN * I_SEC)
            slope.append(slope[-1] + kap * dy)
            w.append(w[-1] + 0.5 * (slope[-1] + slope[-2]) * dy)
        bow = max(abs(w[i] - w[-1] * (y[i] - y[0]) / (y[-1] - y[0])) for i in range(len(y)))
        row[f'zf{zf}'] = dict(moment_Nm=r2(m), top_MPa=r2(st, 1), bottom_MPa=r2(sb, 1),
                              pull_at_top_34_N=r2(S_IN / st * F, 0), bow_mm=r2(bow, 3),
                              crimp_turn_deg=r2(math.degrees(slope[-1])))
    row['zf_at_17MPa'] = r2((m17 + (ZBAR - Z_TOOTH)) / row['share_of_couple'] + Z_TOOTH)
    k17.append(row)
out['k17'] = dict(axial_MPa=r2(s_ax), moment_for_17_Nm=r2(m17), moment_for_34_Nm=r2(m34),
                  full_moment_Nm={f'zf{zf}': r2(zf - ZBAR) for zf in Z_FINGER}, per_setting=k17,
                  crimp_root_across_layers_MPa={f'zf{zf}': r2(6 * F * (zf - GRIP_TOP) / (78 * 14 ** 2), 1) for zf in Z_FINGER})
show('K-17 grip body at the crimp root, 1000 N, front on the sled end', out['k17'])

if len(sys.argv) > 1:
    with open(sys.argv[1], 'w', encoding='utf-8') as fh:
        json.dump(out, fh, indent=1)
    print('\nwrote', sys.argv[1])
