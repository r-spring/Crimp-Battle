"""Pose the v04 hand proxy on the exported v18 meshes: where the palm, the thumb and the closing gap are.

Read only. Reads <root>/v18/assembly/*.stl, <root>/v18/checks.json, <root>/v04/cad/hand_proxy.py and
cadlib.py (imported with bytecode writing switched off, so nothing is written outside this folder) and
geometry.json written by measure_geometry.py next to this file. Writes hand_pose_v18.json here.

Run:  python hand_pose_v18.py [--root "C:/.../Crimp Battle"]

Player B's right hand, device frame (X across, Y pull, Z up, B at +Y). The proxy is rigid: no soft tissue.

Posture "flat" (the v16 hand_sweep.py method):
  1 finger pads on the crimp's far face, pad height solved for light contact (150 mm3 of overlap)
  2 the whole hand pitched about the pads until the palm line touches the palm block
  3 the wrist crease never below the table
  Three finger folds (PIP 45, 60, 75). One change from v16: v16 tested 11 points of the palm line, about
  9 mm apart, against the ramp plane; here the palm line is tested exactly against the block's crest arc,
  slope and wrist arc as measured on the mesh, so palm gaps differ from v16's by up to a few mm.

Posture "heel on the slope": palm line lying on the 45 degree slope with the wrist crease on the table
  (the lowest the hand can be in that posture), then the finger joint angles needed to reach the crimp.

Thumb: hand_proxy's thumb chain is copied below so it can be swept without building solids (abduction
  0 to 120, drop -40 to 80). The copy is asserted against hand_proxy's own landmarks for every posture.
  Limit of the proxy: its thumb joints flex toward the palm side only (downward for a prone hand).
"""
import argparse
import json
import math
import os
import sys

sys.dont_write_bytecode = True          # v04/cad is imported read only: leave no cache folder there

import numpy as np                      # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
AP = argparse.ArgumentParser()
AP.add_argument('--root', default=r'C:\Users\rober\Documents\3D Designs\Crimp Battle')
AP.add_argument('--out', default=os.path.join(HERE, 'hand_pose_v18.json'))
ARGS = AP.parse_args()
V18 = os.path.join(ARGS.root, 'v18')
sys.path.insert(0, os.path.join(ARGS.root, 'v04', 'cad'))

import cadlib as C                      # noqa: E402
import hand_proxy as H                  # noqa: E402
import measure_geometry as G            # noqa: E402

PERCENTILES = ('p5f', 'p5m', 'p50m', 'p95m')
PIP_SET = (45.0, 60.0, 75.0)
CONTACT_TARGET = 150.0                  # mm3, as v16
PITCHES = np.arange(-60.0, 20.001, 0.25)
COMFORT_ABD = 60.0                      # DESIGN_BRIEF.md B4: thumb abducted 30 to 60 degrees
NATURAL = (48.0, 8.0)                   # hand_proxy defaults: abduction, drop

# ---------------------------------------------------------------- measured v18 geometry
CHECKS = json.load(open(os.path.join(V18, 'checks.json'), encoding='utf-8'))
GEO = json.load(open(os.path.join(HERE, 'geometry.json'), encoding='utf-8'))
PALM = next(r for r in CHECKS['exported_palm_surface_measurements'] if r['player'] == 'b')
REACH = {int(r['hold_centre_mm']): r for r in CHECKS['reach_checks']}
TFACE = next(r for r in CHECKS['exported_thumb_surface_measurements'] if r['player'] == 'b' and r['side'] == 1)
RAMP_Y0, RAMP_Y1 = PALM['exported_tangent_y_interval_mm']
RAMP_C = PALM['exported_planar_inner_tangent_z_mm'] + RAMP_Y0        # z + y is constant on the 45 degree slope
CREST_Z = PALM['exported_inner_crest_z_mm']
SEC = GEO['palm_section_x0']
WALL_Y, FRAME_END_Y = SEC['inner_wall_y_mm'], SEC['rear_face_y_mm']
_cr = next(f for f in SEC['fillets'] if f['total_turn_deg'] > 100)
_wr = next(f for f in SEC['fillets'] if f['total_turn_deg'] < 60)
CREST_R, WRIST_R = _cr['fitted_radius_mm'], _wr['fitted_radius_mm']
CREST_C = np.array([_cr['from_yz'][0] + CREST_R, _cr['from_yz'][1]])
WRIST_C = np.array([_wr['to_yz'][0] - WRIST_R, _wr['to_yz'][1]])
CS = GEO['crimp_section_x0']
DECK_Z = min(c['yz'][1] for c in CS['sharp_corners'])                 # 18.8, the deck the bar stands on
CRIMP_TOP = CS['top_z_mm']
BAR_DEPTH = CS['bar_depth_mm']
BAR_HALF = CS['bar_x_extent_mm'][1]
EXPORT_CENTRE = CS['exported_hold_centre_mm']
POCKET_HALF = GEO['closing_gap']['pocket_width_between_guide_lips_mm'] / 2
GRIP_BASE_Z0 = GEO['side_slot']['grip_side_face_z_mm'][0]
FACE_Y = TFACE['contact_plane_y_mm']
FACE_X0, FACE_X1 = TFACE['verified_flat_contact_x_interval_abs_mm']
FACE_Z0, FACE_Z1 = TFACE['flat_contact_bottom_z_mm'], TFACE['flat_contact_top_z_mm']
PALM_HALF = 57.0                        # build.py line 123: palm prism from X = -57 to 57
BRACE_C = 20.0                          # build.py line 36: brace root (53, 73), tip (113, 133)


def R(v, n=2):
    if v is None:
        return None
    if isinstance(v, (list, tuple, np.ndarray)):
        return [R(x, n) for x in v]
    return round(float(v), n)


def dirv(g):
    r = np.radians(g)
    return np.stack([np.cos(r), -np.sin(r)], axis=-1)


def volarv(g):
    r = np.radians(g)
    return np.stack([-np.sin(r), -np.cos(r)], axis=-1)


# ---------------------------------------------------------------- copy of the proxy's kinematics
def chain(pc, pitch, pad_z, pip, mcp=13.0, dip=-9.0):
    """Middle-finger chain and palm line of hand_proxy.build_hand, local frame (y toward the opponent, z up)."""
    q = H.PERCENTILES[pc]
    s, sw, T = q['HL'] / H.BASE_HL, q['HB'] / H.BASE_HB, q['T']
    g_p = pitch + mcp
    g_m = g_p + pip
    g_d = g_m + dip
    S = H.SEG_MID
    Lp, Lm, Ld, Lt = S['proximal'] * s, S['middle'] * s, S['distal'] * s, S['tip'] * s
    rd = H.R_DIST * sw
    pip_ = Lp * dirv(g_p)
    dip_ = pip_ + Lm * dirv(g_m)
    pad = dip_ + 0.55 * (Ld + Lt) * dirv(g_d) + rd * volarv(g_d)
    shift = np.array([0.0, pad_z]) - pad
    wrist = shift - H.MCP_TO_WRIST * s * dirv(pitch)
    return dict(pc=pc, s=s, sw=sw, T=T, pitch=pitch, mcp=shift, pip=pip_ + shift, dip=dip_ + shift,
                wrist=wrist, vol=volarv(pitch), fwd=dirv(pitch))


def thumb(ch, abd, drop, t_mcp=5.0, t_ip=5.0, hs=-1.0):
    """hand_proxy.build_hand's thumb chain. abd, drop, t_mcp, t_ip broadcast; points have a trailing xyz axis."""
    s, sw, T = ch['s'], ch['sw'], ch['T']
    TH = H.THUMB
    f3 = np.array([0.0, ch['fwd'][0], ch['fwd'][1]])
    r3 = np.array([hs, 0.0, 0.0])
    vol3 = np.array([0.0, ch['vol'][0], ch['vol'][1]])
    wb3 = np.array([0.0, ch['wrist'][0], ch['wrist'][1]])
    cmc = wb3 + TH['cmc_from_wrist'] * s * f3 + np.array([hs * TH['cmc_radial'] * sw, 0.0, 0.0]) + vol3 * (T / 4)
    ab = np.radians(np.asarray(abd, float))[..., None]
    dr = np.radians(np.asarray(drop, float))[..., None]
    d1 = np.cos(dr) * (np.cos(ab) * f3 + np.sin(ab) * r3) + np.sin(dr) * vol3
    d1 = d1 / np.linalg.norm(d1, axis=-1, keepdims=True)

    def flex(d, deg):
        perp = vol3 - (d @ vol3)[..., None] * d
        with np.errstate(invalid='ignore', divide='ignore'):     # a segment flexed exactly onto the palm normal has no
            perp = perp / np.linalg.norm(perp, axis=-1, keepdims=True)   # further flex direction: NaN, which every test below rejects
        out = d + np.tan(np.radians(np.asarray(deg, float)))[..., None] * perp
        return out / np.linalg.norm(out, axis=-1, keepdims=True)

    d2 = flex(d1, t_mcp)
    d3 = flex(d2, t_ip)
    tm = cmc + TH['mc'] * s * d1
    ti = tm + TH['p1'] * s * d2
    tt = ti + TH['p2'] * s * d3
    return dict(cmc=cmc, mcp=tm, ip=ti, tip=tt, pad=ti + d3 * (TH['p2'] * s * 0.5),
                r=TH['r_p2'] * sw, r_p1=TH['r_p1'] * sw, r_mc=TH['r_mc'] * sw)


def to_dev(p, face_y):
    """Proxy local point(s) to the device frame for player B (rotate 180 about Z, then translate)."""
    p = np.asarray(p, float)
    return np.stack([-p[..., 0], face_y - p[..., 1], DECK_Z + p[..., 2]], axis=-1)


def digits_dev(pc, face_y, seg, **post):
    return {n: m.rotate([0, 0, 180]).translate([0, face_y, DECK_Z])
            for n, m in H.digit_solids(pc, side='right', seg=seg, **post).items()}


# ---------------------------------------------------------------- palm against the block profile
def palm_fit(ch, face_y):
    """Palm line (volar skin under the middle MCP to the wrist crease) against crest arc, slope and wrist arc."""
    T = ch['T']

    def d2(p):
        return np.array([face_y - p[0], DECK_Z + p[1]])

    a = d2(ch['mcp'] + ch['vol'] * T / 2)
    b = d2(ch['wrist'] + ch['vol'] * T / 2)
    n = np.array([ch['vol'][0], -ch['vol'][1]])          # dorsal normal of the palm line, device (Y, Z)
    d = b - a
    L = float(np.linalg.norm(d))
    rows = {}
    for name, c, r in (('crest', CREST_C, CREST_R), ('wrist edge', WRIST_C, WRIST_R)):
        t = float(np.clip(((c - a) @ d) / (L * L), 0.0, 1.0))
        q = a + t * d
        g = float((q - c) @ n) - r if 0.0 < t < 1.0 else float(np.linalg.norm(q - c)) - r
        rows[name] = (g, t)
    for t, p in ((0.0, a), (1.0, b)):
        off = (p[1] + p[0] - RAMP_C) / math.sqrt(2.0)
        foot_y = p[0] - off / math.sqrt(2.0)
        if RAMP_Y0 <= foot_y <= RAMP_Y1 and ('slope' not in rows or off < rows['slope'][0]):
            rows['slope'] = (float(off), t)
    name = min(rows, key=lambda k: rows[k][0])
    return dict(gap=rows[name][0], feature=name, t=rows[name][1], along_mm=rows[name][1] * L,
                mcp_volar=a, wrist_crease=b, length=L, clear_of_wrist_edge=rows['wrist edge'][0])


def solve_flat(pc, hc, pip, hold):
    """v16's solve: pad height for light contact, then pitch for the palm, wrist kept above the table."""
    face_y = hc - BAR_DEPTH / 2

    def contact(pad_z, pitch):
        d = digits_dev(pc, face_y, 12, mc_pitch=pitch, pad_z=pad_z, pip=pip)
        return float((C.union_all(list(d.values())) ^ hold).volume())

    pitch, pad_z = 0.0, 6.0
    for _ in range(3):
        lo, hi = 0.5, 14.0
        for _ in range(26):
            pad_z = 0.5 * (lo + hi)
            v = contact(pad_z, pitch)
            if abs(v - CONTACT_TARGET) < 15.0:
                break
            if v > CONTACT_TARGET:
                lo = pad_z
            else:
                hi = pad_z
        best = None
        for p in PITCHES:
            f = palm_fit(chain(pc, float(p), pad_z, pip), face_y)
            wz = f['wrist_crease'][1]
            key = (abs(f['gap']) if wz >= 0.0 else 1e6 + abs(f['gap']), -wz)
            if best is None or key < best[0]:
                best = (key, float(p))
        pitch = best[1]
    return pitch, pad_z, contact(pad_z, pitch)


# ---------------------------------------------------------------- thumb
ABD = np.arange(0.0, 120.01, 0.5)
DROP = np.arange(-40.0, 80.01, 0.5)
AA, DD = np.meshgrid(ABD, DROP, indexing='ij')
HOOK = np.meshgrid(np.arange(30.0, 60.01, 2.0), np.arange(-40.0, 40.01, 4.0),
                   np.arange(0.0, 50.01, 5.0), np.arange(0.0, 80.01, 5.0), indexing='ij')


def thumb_report(ch, face_y, window):
    nat = thumb(ch, *NATURAL)
    r = nat['r']
    natd = {k: to_dev(nat[k], face_y) for k in ('cmc', 'mcp', 'ip', 'tip', 'pad')}
    out = dict(pad_radius_mm=R(r), natural_abd_drop_deg=list(NATURAL),
               natural={k: R(v, 1) for k, v in natd.items()},
               natural_pad_skin_to_contact_plane_mm=R(natd['pad'][1] - r - FACE_Y),
               natural_pad_centre_above_wall_top_mm=R(natd['pad'][2] - window['wall_top_z_mm']),
               natural_pad_is=('behind the contact face' if natd['pad'][1] - r >= FACE_Y else
                               'over the wall' if natd['pad'][1] > window['wall_front_y_mm'] else
                               'in front of the wall'),
               # the brace centreline runs through (53, 73) and (113, 133): X - Y = -20; positive is its outer front side
               natural_pad_from_brace_centreline_mm=R((natd['pad'][0] - natd['pad'][1] + BRACE_C) / math.sqrt(2.0)),
               natural_tip_from_brace_centreline_mm=R((natd['tip'][0] - natd['tip'][1] + BRACE_C) / math.sqrt(2.0)))
    sw = thumb(ch, AA, DD)
    pad, ip, tip = (to_dev(sw[k], face_y) for k in ('pad', 'ip', 'tip'))
    x, y, z = pad[..., 0], pad[..., 1], pad[..., 2]
    low = (z >= r) & (z <= FACE_Z1) & (ip[..., 2] >= 0.9 * r) & (tip[..., 2] >= 0.8 * r)   # lying at table level
    in_x = (x >= FACE_X0) & (x <= FACE_X1)
    for label, squeeze in (('touch', 0.0), ('2mm_pressed', 2.0)):
        ok = low & in_x & ((y - r) >= FACE_Y - squeeze)
        rows = np.where(ok.any(axis=1))[0]
        if len(rows):
            i = int(rows[0])
            j = int(np.argmax(np.where(ok[i], y[i], -1e9)))
            out['min_abduction_to_' + label] = dict(abd_deg=R(ABD[i], 1), drop_deg=R(DROP[j], 1), pad_centre=R(pad[i, j], 1))
        else:
            out['min_abduction_to_' + label] = None
    for a0 in (30.0, 48.0, COMFORT_ABD):
        i = int(np.argmin(np.abs(ABD - a0)))
        m = low[i]
        if m.any():
            j = int(np.argmax(np.where(m, y[i], -1e9)))
            out[f'at_abd_{int(a0)}_table_level'] = dict(
                pad_centre=R(pad[i, j], 1), pad_skin_to_contact_plane_mm=R(y[i, j] - r - FACE_Y),
                laterally_on_the_face=bool(in_x[i, j]))
        else:
            out[f'at_abd_{int(a0)}_table_level'] = None
    # can the thumb go over the wall and hook its front face (the face that looks away from the player)?
    ha, hd, hm, hi = HOOK
    hk = thumb(ch, ha, hd, hm, hi)
    J = {k: to_dev(hk[k], face_y) for k in ('cmc', 'mcp', 'ip', 'tip')}
    J['cmc'] = np.broadcast_to(J['cmc'], J['mcp'].shape)
    ax = J['tip'] - J['ip']
    end = J['tip'] - ax / np.linalg.norm(ax, axis=-1, keepdims=True) * r        # centre of the rounded thumb tip
    y0, y1, top = window['wall_front_y_mm'], FACE_Y, window['wall_top_z_mm']
    clear = np.ones(end.shape[:-1], bool)
    for p, q, rad in ((J['cmc'], J['mcp'], hk['r_mc']), (J['mcp'], J['ip'], hk['r_p1']), (J['ip'], end, r)):
        for t in np.linspace(0.0, 1.0, 9):
            pt = p + t * (q - p)
            sx, sy, sz = pt[..., 0], pt[..., 1], pt[..., 2]
            need = np.where((sx >= FACE_X0 - 3.0) & (sy >= y0) & (sy <= y1), top, -1e9)                      # thumb wall
            need = np.maximum(need, np.where((sx <= PALM_HALF) & (sy >= WALL_Y) & (sy <= FRAME_END_Y),
                                             np.minimum(CREST_Z, RAMP_C - sy), -1e9))                        # palm block
            clear &= sz >= need + 0.7 * rad                                                                  # 30 percent soft tissue squeeze
    wx0 = window['window_x_mm'][0]
    hook = (clear & (np.abs(end[..., 1] + r - y0) <= 1.5) & (end[..., 2] >= 0.8 * r) & (end[..., 2] <= top - 3.0)
            & (end[..., 0] >= wx0 + 0.8 * r) & (end[..., 0] <= wx0 + window['window_width_along_wall_front_mm'] - 0.8 * r))
    hp_ = end
    if hook.any():
        cost = np.where(hook, hm + hi, 1e9)
        k = np.unravel_index(int(np.argmin(cost)), cost.shape)
        out['hook_front_face'] = dict(possible=True, postures_found=int(hook.sum()), of=int(hook.size),
                                      least_flexed=dict(abd_deg=R(ha[k], 0), drop_deg=R(hd[k], 0), mcp_flex_deg=R(hm[k], 0),
                                                        ip_flex_deg=R(hi[k], 0), tip_centre=R(hp_[k], 1)))
    else:
        out['hook_front_face'] = dict(possible=False, postures_found=0, of=int(hook.size))
    return out, nat


def check_copy(ch, pip, pad_z, nat, mcp=13.0):
    """The analytic copy must reproduce hand_proxy's own landmarks."""
    _, L = H.build_hand(ch['pc'], side='right', seg=8, subset='fingers', mc_pitch=ch['pitch'], pad_z=pad_z, pip=pip, mcp=mcp)
    pairs = [(L['thumb_pad_center'], nat['pad']), (L['thumb_cmc'], nat['cmc']), (L['thumb_tip'], nat['tip']),
             (L['thumb_ip'], nat['ip']), (L['mcp']['middle'][1:], ch['mcp']),
             (L['wrist_crease'][1:], ch['wrist'] + ch['vol'] * ch['T'] / 2)]
    err = max(float(np.max(np.abs(np.asarray(p, float) - np.asarray(q, float)))) for p, q in pairs)
    assert err < 0.02, ('analytic copy differs from hand_proxy', err)
    return err


# ---------------------------------------------------------------- thumb rest as built (from the mesh)
def thumb_rest(frame_t):
    wall = [lp for lp in G.section_loops(frame_t, [90.0, 0, 0], [1, 0, 0], [1, 2]) if lp[:, 0].min() > 115]
    assert len(wall) == 1, 'expected one wall loop at X = 90'
    w = wall[0]
    out = dict(wall_front_y_mm=R(w[:, 0].min(), 3), wall_back_y_mm=R(w[:, 0].max(), 3), wall_top_z_mm=R(w[:, 1].max(), 3))
    holes = [lp for lp in G.section_loops(frame_t, [0, 0, 7.0], [0, 0, 1], [0, 1])
             if lp[:, 0].min() > 56.9 and lp[:, 1].min() > 60]
    assert len(holes) == 1, ('expected one open window on the +X side at Z = 7', len(holes))
    h = holes[0]
    area = 0.5 * abs(float(np.sum(h[:-1, 0] * h[1:, 1] - h[1:, 0] * h[:-1, 1])))
    front = h[np.abs(h[:, 1] - h[:, 1].max()) < 0.01]
    out.update(window_x_mm=R([h[:, 0].min(), h[:, 0].max()], 2), window_y_mm=R([h[:, 1].min(), h[:, 1].max()], 2),
               window_area_mm2=R(area, 1), window_width_along_wall_front_mm=R(front[:, 0].max() - front[:, 0].min(), 2),
               window_floor='none: the frame floor is 114 wide, so the table is the floor of the window')
    return out


# ---------------------------------------------------------------- closing gap, hand riding with the sled
def riding(digits, hc):
    hand = C.union_all(list(digits.values()))
    term0 = hc + BAR_DEPTH / 2
    start = WALL_Y - term0
    rows = []
    for g in (start, 25.0, 10.0, 5.0, 1.0):
        s = start - g
        h = hand.translate([0, s, 0])
        between = C.box(-POCKET_HALF, POCKET_HALF, WALL_Y - g, WALL_Y, GRIP_BASE_Z0, CRIMP_TOP)
        column = h ^ C.box(-POCKET_HALF, POCKET_HALF, WALL_Y - g, WALL_Y, -5.0, 150.0)
        low = None if column.is_empty() else float(column.bounding_box()[2])
        rows.append(dict(gap_mm=R(g, 3), sled_travel_mm=R(s, 3), tissue_between_faces_mm3=R((h ^ between).volume(), 1),
                         lowest_skin_over_the_gap_z_mm=R(low), lowest_skin_above_crimp_top_mm=None if low is None else R(low - CRIMP_TOP)))
    return rows


# ---------------------------------------------------------------- heel on the slope
def heel_on_slope(pc, hc, pad_z, window):
    q = H.PERCENTILES[pc]
    s, sw, T = q['HL'] / H.BASE_HL, q['HB'] / H.BASE_HB, q['T']
    face_y = hc - BAR_DEPTH / 2
    L = H.MCP_TO_WRIST * s
    c45 = math.sqrt(0.5)
    wrist_crease = np.array([RAMP_C, 0.0])                 # lowest placement: crease on the table, palm line on the slope plane
    mcp_volar = wrist_crease + L * np.array([-c45, c45])
    mcp_joint = mcp_volar + np.array([c45, c45]) * T / 2
    local = np.array([face_y - mcp_joint[0], mcp_joint[1] - DECK_Z])
    S = H.SEG_MID
    Lp, Lm, Ld, Lt = S['proximal'] * s, S['middle'] * s, S['distal'] * s, S['tip'] * s
    rd = H.R_DIST * sw
    mf, pp = np.meshgrid(np.arange(-20.0, 130.01, 0.5), np.arange(0.0, 130.01, 0.5), indexing='ij')
    g_p = -45.0 + mf
    g_m = g_p + pp
    g_d = g_m - 9.0
    pad = local + Lp * dirv(g_p) + Lm * dirv(g_m) + 0.55 * (Ld + Lt) * dirv(g_d) + rd * volarv(g_d)
    err = np.linalg.norm(pad - np.array([0.0, pad_z]), axis=-1)
    out = dict(wrist_crease_yz=R(wrist_crease), wrist_crease_behind_frame_end_mm=R(RAMP_C - FRAME_END_Y),
               palm_on_slope_from_wrist_crease_mm=R([(RAMP_C - RAMP_Y1) / c45, (RAMP_C - RAMP_Y0) / c45], 1),
               mcp_volar_yz=R(mcp_volar), mcp_volar_above_crimp_top_mm=R(mcp_volar[1] - CRIMP_TOP),
               mcp_joint_behind_hook_face_mm=R(mcp_joint[0] - face_y))
    hit = err < 0.5
    if not hit.any():
        k = np.unravel_index(int(np.argmin(err)), err.shape)
        out.update(fingers_reach_the_crimp=False, closest_miss_mm=R(err[k]), at_mcp_flex_deg=R(mf[k], 1), at_pip_deg=R(pp[k], 1))
        return out, None
    cost = np.where(hit, mf, 1e9)
    k = np.unravel_index(int(np.argmin(cost)), cost.shape)
    out.update(fingers_reach_the_crimp=True, least_mcp_flex_deg=R(mf[k], 1), with_pip_deg=R(pp[k], 1),
               mcp_flex_range_deg=R([mf[hit].min(), mf[hit].max()], 1), pip_range_deg=R([pp[hit].min(), pp[hit].max()], 1))
    ch = chain(pc, -45.0, pad_z, float(pp[k]), mcp=float(mf[k]))
    f = palm_fit(ch, face_y)
    out.update(check_palm_gap_mm=R(f['gap']), check_wrist_crease_z_mm=R(f['wrist_crease'][1]))
    th, nat = thumb_report(ch, face_y, window)
    out['copy_check_max_error_mm'] = R(check_copy(ch, float(pp[k]), pad_z, nat, mcp=float(mf[k])), 4)
    out['thumb'] = th
    return out, ch


def main():
    C.set_segments(24)
    frame_t = G.load(V18, 'compact_frame_b')
    frame = G.manifold(frame_t)
    hold0 = G.manifold(G.load(V18, 'adjustable_crimp_b'))
    window = thumb_rest(frame_t)
    print('thumb rest as built:', json.dumps(window), flush=True)

    flat, heel = [], []
    for pc in PERCENTILES:
        sw = H.PERCENTILES[pc]['HB'] / H.BASE_HB
        for hc in sorted(REACH):
            hold = hold0.translate([0, hc - EXPORT_CENTRE, 0])
            face_y = hc - BAR_DEPTH / 2
            pad_z_60 = None
            for pip in PIP_SET:
                pitch, pad_z, vol = solve_flat(pc, hc, pip, hold)
                if pip == 60.0:
                    pad_z_60 = pad_z
                ch = chain(pc, pitch, pad_z, pip)
                f = palm_fit(ch, face_y)
                th, nat = thumb_report(ch, face_y, window)
                copy_err = check_copy(ch, pip, pad_z, nat)
                digits = digits_dev(pc, face_y, 20, mc_pitch=pitch, pad_z=pad_z, pip=pip)
                fingers = {n: m for n, m in digits.items() if n != 'thumb'}
                bb = [m.bounding_box() for m in fingers.values()]
                x0, x1 = min(b[0] for b in bb), max(b[3] for b in bb)
                over_wall = digits['thumb'] ^ C.box(FACE_X0 - 3, 117.0, window['wall_front_y_mm'], FACE_Y, -5, 150)
                row = dict(
                    percentile=pc, label=H.PERCENTILES[pc]['label'], hold_centre_mm=hc, reach_mm=REACH[hc]['reach_mm'], pip_deg=pip,
                    solved_mc_pitch_deg=R(pitch), solved_pad_z_mm=R(pad_z), hold_contact_mm3=R(vol, 1), copy_check_max_error_mm=R(copy_err, 4),
                    palm=dict(gap_to_block_mm=R(f['gap']), nearest_feature=f['feature'],
                              contact_distance_from_mcp_along_palm_mm=R(f['along_mm'], 1), palm_line_length_mm=R(f['length'], 1),
                              mcp_volar_yz=R(f['mcp_volar']), wrist_crease_yz=R(f['wrist_crease']),
                              wrist_crease_behind_frame_end_mm=R(f['wrist_crease'][0] - FRAME_END_Y),
                              mcp_volar_behind_palm_wall_mm=R(f['mcp_volar'][0] - WALL_Y),
                              mcp_volar_above_crest_mm=R(f['mcp_volar'][1] - CREST_Z),
                              palm_line_clear_of_wrist_edge_mm=R(f['clear_of_wrist_edge'])),
                    fingers=dict(four_finger_x_extent_mm=R([x0, x1]), four_finger_span_mm=R(x1 - x0),
                                 overhang_each_side_if_centred_on_the_bar_mm=R((x1 - x0) / 2 - BAR_HALF),
                                 into_frame_mm3=R((C.union_all(list(fingers.values())) ^ frame).volume(), 1)),
                    thumb=dict(th, natural_thumb_into_frame_mm3=R((digits['thumb'] ^ frame).volume(), 1),
                               natural_thumb_lowest_skin_over_wall_minus_wall_top_mm=(
                                   None if over_wall.is_empty() else R(over_wall.bounding_box()[2] - window['wall_top_z_mm']))),
                    riding=riding(digits, hc))
                flat.append(row)
                ta = th['min_abduction_to_touch']
                print(f"{pc:>5} reach {REACH[hc]['reach_mm']:>4.0f} pip {pip:>3.0f}: pitch {pitch:>7.2f} pad_z {pad_z:>5.2f} "
                      f"palm gap {f['gap']:>6.2f} ({f['feature']}, {f['along_mm']:>5.1f} from MCP) wrist {f['wrist_crease'][0] - FRAME_END_Y:>6.1f} behind end, z {f['wrist_crease'][1]:>5.1f} | "
                      f"thumb pad {th['natural']['pad']} skin {th['natural_pad_skin_to_contact_plane_mm']:>6.1f} from face, "
                      f"touch at abd {ta['abd_deg'] if ta else None} | hook {th['hook_front_face']['possible']} | "
                      f"riding min {min((r['lowest_skin_above_crimp_top_mm'] for r in row['riding'] if r['lowest_skin_above_crimp_top_mm'] is not None), default=float('nan')):>5.1f}",
                      flush=True)
            hs, _ = heel_on_slope(pc, hc, pad_z_60, window)
            heel.append(dict(percentile=pc, hold_centre_mm=hc, reach_mm=REACH[hc]['reach_mm'], pad_z_mm=R(pad_z_60), **hs))
            t = hs.get('thumb')
            print(f"{pc:>5} reach {REACH[hc]['reach_mm']:>4.0f} heel on slope: MCP skin {hs['mcp_volar_above_crimp_top_mm']} above crimp top, "
                  f"reach {hs['fingers_reach_the_crimp']}, MCP flex {hs.get('least_mcp_flex_deg')} PIP {hs.get('with_pip_deg')}, "
                  f"thumb touch {None if not t else t['min_abduction_to_touch']}", flush=True)

    # ---------------------------------------------------------------- summary tables
    def best(pc, hc):
        rows = [r for r in flat if r['percentile'] == pc and r['hold_centre_mm'] == hc]
        return min(rows, key=lambda r: abs(r['palm']['gap_to_block_mm']))

    summary = dict(palm=[], thumb=[], riding=[])
    for pc in PERCENTILES:
        for hc in sorted(REACH):
            rows = [r for r in flat if r['percentile'] == pc and r['hold_centre_mm'] == hc]
            b = best(pc, hc)
            touches = [r['thumb']['min_abduction_to_touch'] for r in rows]
            pressed = [r['thumb']['min_abduction_to_2mm_pressed'] for r in rows]
            summary['palm'].append(dict(
                percentile=pc, reach_mm=REACH[hc]['reach_mm'],
                palm_gap_mm_by_fold={int(r['pip_deg']): r['palm']['gap_to_block_mm'] for r in rows},
                best_fold_pip_deg=b['pip_deg'], best_gap_mm=b['palm']['gap_to_block_mm'], best_feature=b['palm']['nearest_feature'],
                best_contact_from_mcp_mm=b['palm']['contact_distance_from_mcp_along_palm_mm'],
                best_pitch_deg=b['solved_mc_pitch_deg'], best_wrist_crease_behind_frame_end_mm=b['palm']['wrist_crease_behind_frame_end_mm'],
                best_wrist_crease_z_mm=b['palm']['wrist_crease_yz'][1], fingers_into_frame_mm3=b['fingers']['into_frame_mm3']))
            summary['thumb'].append(dict(
                percentile=pc, reach_mm=REACH[hc]['reach_mm'],
                natural_pad_centre_by_fold={int(r['pip_deg']): r['thumb']['natural']['pad'] for r in rows},
                natural_pad_skin_to_contact_plane_mm_by_fold={int(r['pip_deg']): r['thumb']['natural_pad_skin_to_contact_plane_mm'] for r in rows},
                natural_pad_is=sorted({r['thumb']['natural_pad_is'] for r in rows}),
                min_abduction_to_touch_deg_by_fold={int(r['pip_deg']): (t['abd_deg'] if t else None) for r, t in zip(rows, touches)},
                min_abduction_to_press_2mm_deg_by_fold={int(r['pip_deg']): (t['abd_deg'] if t else None) for r, t in zip(rows, pressed)},
                pad_skin_to_contact_plane_at_60deg_mm_by_fold={
                    int(r['pip_deg']): (r['thumb']['at_abd_60_table_level'] or {}).get('pad_skin_to_contact_plane_mm') for r in rows},
                can_hook_the_front_face=[r['thumb']['hook_front_face']['possible'] for r in rows]))
            summary['riding'].append(dict(
                percentile=pc, reach_mm=REACH[hc]['reach_mm'],
                max_tissue_between_faces_mm3=max(x['tissue_between_faces_mm3'] for r in rows for x in r['riding']),
                min_lowest_skin_above_crimp_top_mm=min((x['lowest_skin_above_crimp_top_mm'] for r in rows for x in r['riding']
                                                        if x['lowest_skin_above_crimp_top_mm'] is not None), default=None)))
    out = dict(
        scope='Rigid v04 hand proxy on the exported v18 meshes. Positions and angles only: no soft tissue, no forces, no comfort rating.',
        geometry=dict(palm_wall_y_mm=WALL_Y, frame_end_y_mm=FRAME_END_Y, crest_arc_centre_yz=R(CREST_C, 3), crest_radius_mm=CREST_R,
                      wrist_arc_centre_yz=R(WRIST_C, 3), slope_plane_z_plus_y_mm=R(RAMP_C, 3), crest_z_mm=CREST_Z, deck_z_mm=DECK_Z,
                      crimp_top_z_mm=CRIMP_TOP, bar_half_width_mm=BAR_HALF, pocket_half_width_mm=R(POCKET_HALF, 3),
                      thumb_contact_face=dict(plane_y_mm=FACE_Y, x_mm=[FACE_X0, FACE_X1], z_mm=[FACE_Z0, FACE_Z1]),
                      thumb_rest_as_built=window),
        hands={pc: dict(H.PERCENTILES[pc], thumb_pad_radius_mm=R(H.THUMB['r_p2'] * H.PERCENTILES[pc]['HB'] / H.BASE_HB),
                        thumb_cmc_to_pad_centre_mm=R((H.THUMB['mc'] + H.THUMB['p1'] + 0.5 * H.THUMB['p2']) * H.PERCENTILES[pc]['HL'] / H.BASE_HL, 1))
               for pc in PERCENTILES},
        thumb_rules=dict(push_on_face='pad centre between its own radius and the top of the flat (lying at table level), laterally on the flat, '
                                      'pad skin on the wrist side of the contact plane; thumb joints straight (5 degrees each, the proxy default)',
                         comfortable_abduction_deg=[30, COMFORT_ABD],
                         hook='abduction 30 to 60, thumb MCP flexed 0 to 50 and IP 0 to 80 toward the palm side, every thumb segment clear of the wall top '
                              'and the palm block by 0.7 of its radius, the rounded thumb tip within 1.5 mm of the wall front face with its centre 3 mm '
                              'or more below the wall top, above the table and inside the open window'),
        summary=summary, flat_posture=flat, heel_on_slope=heel)
    with open(ARGS.out, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, indent=1)
    print('\nPALM (flat posture): gap by fold, best fold')
    for r in summary['palm']:
        print(' ', json.dumps(r))
    print('\nTHUMB (flat posture)')
    for r in summary['thumb']:
        print(' ', json.dumps(r))
    print('\nRIDING')
    for r in summary['riding']:
        print(' ', json.dumps(r))
    print('\nwrote', ARGS.out)


if __name__ == '__main__':
    main()
