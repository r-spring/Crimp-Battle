"""verify_C7.py: consequence check for clusters K-36, K-37 and K-38 (Crimp Battle v18, hand posture).

One measurement, shared by the three clusters. ergonomics/hand_pose_v18.py poses a rigid hand in two
postures: "flat", which holds the knuckle (MCP) flexion at 13 degrees (a hangboard value), and "heel on the
slope". They are two points of one continuum. This script sweeps the knuckle flexion from 0 to 75 degrees in
the same rigid model and reads, at each step, the three things the clusters argue about:

  K-38  does the palm line touch the palm block (gap, feature touched, where the wrist is)
  K-37  the angle of the palm contact (which sets the friction a brace needs), the wrist extension with the
        forearm lying on the table, the knuckle skin height above the crimp top, the angle between the last
        finger bone and the hook face
  K-36  where the thumb pad is against the thumb rest face, and the abduction needed to get behind it

Posture rule at each step (the "flat" rule of hand_pose_v18.py with the knuckle flexion as the variable):
finger pads fixed on the crimp's far (hook) face, finger fold (PIP) fixed, the whole hand turned about the
pads so the wrist comes down until the palm line touches the block, the middle finger's proximal phalanx
touches the block, or the wrist crease reaches the table, whichever is first.

The review's posture also fixes the fingertip joint, so two fingertips are run:
  crimp  the review's fingertip: tip joint (DIP) bent back 9 degrees, pad at the height that review solved
  hook   the last finger bone flat against the hook face with its end on the deck; the tip joint follows

Contact class of each posture (column cls):
  K  the knuckle end of the palm line is the nearest point (the knuckle is over or behind the crest)
  C  the crest touches the palm line between the knuckle and the wrist crease
  S  the slope or the wrist edge touches the wrist end of the palm
  -  no palm contact within 1 mm: the wrist crease is on the table first
  F  the finger's proximal phalanx meets the block before the palm does
  X  the fingertip is beyond its range (crimp: last bone more than 5 degrees past the hook face; hook: tip joint
     bent back more than 15 degrees or flexed more than 80); left out of every count of K, C, S and -

Read only. Inputs: v19/review/ergonomics/hand_pose_v18.json (the review's solved postures and the palm block
and thumb rest geometry it measured, taken as given). The kinematics below are copied from
v19/review/ergonomics/hand_pose_v18.py (chain, thumb, palm_fit, to_dev), which copies v04/cad/hand_proxy.py;
the constants are those of v04/cad/hand_proxy.py. Nothing is imported from either folder, so nothing is
written there. The copy is checked against the review's own 48 flat rows and 16 heel rows before it is used.

Hand calculations (brace statics, fingertip statics, contact band and resultant against tissue indentation,
yaw, thumb extension, elbow height) are in the last section and are labelled calculated.

Run:  python -B verify_C7.py            (writes ../work/verify_C7/verify_C7_sweep.json, prints the tables)
      python -B verify_C7.py --quick    (smoke test of the script on a small part of the grid; not the measurement)
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
AP = argparse.ArgumentParser()
AP.add_argument('--pose', default=str(HERE.parents[1] / 'ergonomics' / 'hand_pose_v18.json'))
AP.add_argument('--out', default=None)
AP.add_argument('--quick', action='store_true')
ARGS = AP.parse_args()
OUT = Path(ARGS.out) if ARGS.out else HERE.parent / 'work' / 'verify_C7' / ('verify_C7_quick.json' if ARGS.quick else 'verify_C7_sweep.json')
POSE = json.load(open(ARGS.pose, encoding='utf-8'))

# ---------------------------------------------------------------- constants of v04/cad/hand_proxy.py
PERCENTILES = {
    'p5f': dict(HL=165.0, HB=72.0, T=27.0),
    'p5m': dict(HL=177.0, HB=81.0, T=30.0),
    'p50m': dict(HL=193.0, HB=88.0, T=33.0),
    'p95m': dict(HL=210.0, HB=96.0, T=36.0),
}
BASE_HL, BASE_HB = 193.0, 88.0
SEG_MID = dict(distal=18.8, tip=4.3, middle=28.4, proximal=48.2, mc=69.8)
TIP_LEN = SEG_MID['distal'] + SEG_MID['tip']
R_PROX, R_MID, R_DIST = 10.5, 9.5, 8.5
MCP_TO_WRIST = 97.0
THUMB = dict(cmc_from_wrist=19.0, cmc_radial=30.0, mc=47.0, p1=31.0, p2=27.0, r_mc=13.0, r_p1=11.5, r_p2=10.5)
NATURAL = (48.0, 8.0)                    # hand_proxy defaults: thumb abduction, drop
for _pc, _q in PERCENTILES.items():      # the review's JSON carries the same hands
    assert all(abs(POSE['hands'][_pc][k] - _q[k]) < 1e-9 for k in ('HL', 'HB', 'T')), _pc

# ---------------------------------------------------------------- claimed v18 geometry (taken as given)
GEOM = POSE['geometry']
WALL_Y, FRAME_END_Y = GEOM['palm_wall_y_mm'], GEOM['frame_end_y_mm']
CREST_C, CREST_R = tuple(GEOM['crest_arc_centre_yz']), GEOM['crest_radius_mm']
WRIST_C, WRIST_R = tuple(GEOM['wrist_arc_centre_yz']), 2.0
RAMP_C = GEOM['slope_plane_z_plus_y_mm']                    # z + y on the 45 degree slope
C45 = math.sqrt(0.5)
RAMP_Y0, RAMP_Y1 = CREST_C[0] + CREST_R * C45, WRIST_C[0] + WRIST_R * C45     # tangent points of the slope
DECK_Z, CRIMP_TOP, CREST_Z = GEOM['deck_z_mm'], GEOM['crimp_top_z_mm'], 33.8
BAR_DEPTH = 14.0                                             # build.py crimp_depth_mm
TF = GEOM['thumb_contact_face']
FACE_Y, (FACE_X0, FACE_X1), (FACE_Z0, FACE_Z1) = TF['plane_y_mm'], TF['x_mm'], TF['z_mm']
WALL_TOP_Z = GEOM['thumb_rest_as_built']['wall_top_z_mm']
POCKET_HALF = GEOM['pocket_half_width_mm']
assert abs(RAMP_Y0 + CREST_C[1] + CREST_R * C45 - RAMP_C) < 0.01 and abs(RAMP_Y1 - 132.414) < 0.01
# the block section is the region {crest centre Y <= Y <= wrist arc centre Y, Y + Z <= the centres' common sum} grown by 2.0 mm
assert abs(CREST_R - WRIST_R) < 1e-9 and abs(CREST_C[0] + CREST_C[1] - WRIST_C[0] - WRIST_C[1]) < 0.01
assert abs(CREST_C[0] - CREST_R - WALL_Y) < 0.01 and abs(WRIST_C[0] + WRIST_R - FRAME_END_Y) < 0.01


def dirv(g):
    r = math.radians(g)
    return (math.cos(r), -math.sin(r))


def volarv(g):
    r = math.radians(g)
    return (-math.sin(r), -math.cos(r))


# ---------------------------------------------------------------- copy of the review's kinematics
def chain(pc, pitch, pad_z, pip, mcp=13.0, dip=-9.0):
    """Middle finger chain and palm line, local frame (y toward the opponent, z up from the deck)."""
    q = PERCENTILES[pc]
    s, sw, T = q['HL'] / BASE_HL, q['HB'] / BASE_HB, q['T']
    g_p = pitch + mcp
    g_m = g_p + pip
    g_d = g_m + dip
    Lp, Lm = SEG_MID['proximal'] * s, SEG_MID['middle'] * s
    Ld, Lt = SEG_MID['distal'] * s, SEG_MID['tip'] * s
    rd = R_DIST * sw
    dp, dm, dd, vd = dirv(g_p), dirv(g_m), dirv(g_d), volarv(g_d)
    pj = (Lp * dp[0], Lp * dp[1])
    dj = (pj[0] + Lm * dm[0], pj[1] + Lm * dm[1])
    pad = (dj[0] + 0.55 * (Ld + Lt) * dd[0] + rd * vd[0], dj[1] + 0.55 * (Ld + Lt) * dd[1] + rd * vd[1])
    shift = (-pad[0], pad_z - pad[1])
    f = dirv(pitch)
    wrist = (shift[0] - MCP_TO_WRIST * s * f[0], shift[1] - MCP_TO_WRIST * s * f[1])
    return dict(pc=pc, s=s, sw=sw, T=T, pitch=pitch, mcp=shift, wrist=wrist, vol=volarv(pitch), fwd=f,
                pipj=(shift[0] + pj[0], shift[1] + pj[1]), dip=dip, distal_off_face=90.0 - g_d)


def palm_fit(ch, face_y):
    """Palm line (volar skin under the middle MCP to the wrist crease) against crest arc, slope and wrist arc."""
    T, vol = ch['T'], ch['vol']

    def dev(p):
        return (face_y - p[0], DECK_Z + p[1])

    a = dev((ch['mcp'][0] + vol[0] * T / 2, ch['mcp'][1] + vol[1] * T / 2))
    b = dev((ch['wrist'][0] + vol[0] * T / 2, ch['wrist'][1] + vol[1] * T / 2))
    n = (vol[0], -vol[1])                                    # dorsal normal of the palm line, device (Y, Z)
    d = (b[0] - a[0], b[1] - a[1])
    L2 = d[0] * d[0] + d[1] * d[1]
    L = math.sqrt(L2)
    rows = {}
    for name, c, r in (('crest', CREST_C, CREST_R), ('wrist edge', WRIST_C, WRIST_R)):
        t = min(1.0, max(0.0, ((c[0] - a[0]) * d[0] + (c[1] - a[1]) * d[1]) / L2))
        q = (a[0] + t * d[0], a[1] + t * d[1])
        if 0.0 < t < 1.0:
            g = (q[0] - c[0]) * n[0] + (q[1] - c[1]) * n[1] - r
        else:
            g = math.hypot(q[0] - c[0], q[1] - c[1]) - r
        # contact normal: from the arc centre to the nearest point of the palm line, as an angle from vertical toward the player
        rows[name] = (g, t, math.degrees(math.atan2(q[0] - c[0], q[1] - c[1])))
    for t, p in ((0.0, a), (1.0, b)):
        off = (p[1] + p[0] - RAMP_C) * C45
        foot_y = p[0] - off * C45
        if RAMP_Y0 <= foot_y <= RAMP_Y1 and ('slope' not in rows or off < rows['slope'][0]):
            rows['slope'] = (off, t, 45.0)
    name = min(rows, key=lambda k: rows[k][0])
    return dict(gap=rows[name][0], feature=name, t=rows[name][1], along_mm=rows[name][1] * L, normal_deg=rows[name][2],
                mcp_volar=a, wrist_crease=b, length=L, clear_of_wrist_edge=rows['wrist edge'][0])


def block_clearance(y, z):
    """Distance from a device (Y, Z) point to the palm block section (wall, crest arc, slope, wrist arc and rear
    face in one), negative inside, and the direction of that distance as an angle from vertical toward the player."""
    ay, az = CREST_C
    by, bz = WRIST_C
    inside = ay <= y <= by and (y + z) <= ay + az
    dy, dz = by - ay, bz - az
    t = min(1.0, max(0.0, ((y - ay) * dy + (z - az) * dz) / (dy * dy + dz * dz)))
    cands = [(math.hypot(y - ay - t * dy, z - az - t * dz), (ay + t * dy, az + t * dz)),     # the slope
             (math.hypot(y - ay, z - min(z, az)), (ay, min(z, az))),                          # the wall, down from the crest centre
             (math.hypot(y - by, z - min(z, bz)), (by, min(z, bz)))]                          # the rear face
    d, q = min(cands, key=lambda c: c[0])
    normal = math.degrees(math.atan2(y - q[0], z - q[1])) if d > 1e-9 else None
    return (-d if inside else d) - CREST_R, normal


def finger_fit(ch, face_y):
    """The middle finger's proximal phalanx (a capsule from the knuckle to the PIP joint, radius 10.5 to 9.5 mm
    times the breadth scale, as in hand_proxy) against the block section: least clearance and its direction."""
    best = None
    for i in range(9):
        t = i / 8.0
        y = face_y - (ch['mcp'][0] + t * (ch['pipj'][0] - ch['mcp'][0]))
        z = DECK_Z + ch['mcp'][1] + t * (ch['pipj'][1] - ch['mcp'][1])
        c, nrm = block_clearance(y, z)
        c -= (R_PROX + (R_MID - R_PROX) * t) * ch['sw']
        if best is None or c < best[0]:
            best = (c, t, nrm)
    return dict(clear=best[0], t=best[1], normal_deg=best[2])


def thumb(ch, abd, drop, t_mcp=5.0, t_ip=5.0, hs=-1.0):
    """hand_proxy.build_hand's thumb chain. abd and drop broadcast; points carry a trailing xyz axis."""
    s, sw, T = ch['s'], ch['sw'], ch['T']
    f3 = np.array([0.0, ch['fwd'][0], ch['fwd'][1]])
    r3 = np.array([hs, 0.0, 0.0])
    vol3 = np.array([0.0, ch['vol'][0], ch['vol'][1]])
    wb3 = np.array([0.0, ch['wrist'][0], ch['wrist'][1]])
    cmc = wb3 + THUMB['cmc_from_wrist'] * s * f3 + np.array([hs * THUMB['cmc_radial'] * sw, 0.0, 0.0]) + vol3 * (T / 4)
    ab = np.radians(np.asarray(abd, float))[..., None]
    dr = np.radians(np.asarray(drop, float))[..., None]
    d1 = np.cos(dr) * (np.cos(ab) * f3 + np.sin(ab) * r3) + np.sin(dr) * vol3
    d1 = d1 / np.linalg.norm(d1, axis=-1, keepdims=True)

    def flex(d, deg):
        perp = vol3 - (d @ vol3)[..., None] * d
        with np.errstate(invalid='ignore', divide='ignore'):
            perp = perp / np.linalg.norm(perp, axis=-1, keepdims=True)
        out = d + math.tan(math.radians(deg)) * perp
        return out / np.linalg.norm(out, axis=-1, keepdims=True)

    d2 = flex(d1, t_mcp)
    d3 = flex(d2, t_ip)
    tm = cmc + THUMB['mc'] * s * d1
    ti = tm + THUMB['p1'] * s * d2
    tt = ti + THUMB['p2'] * s * d3
    return dict(cmc=cmc, mcp=tm, ip=ti, tip=tt, pad=ti + d3 * (THUMB['p2'] * s * 0.5), r=THUMB['r_p2'] * sw)


def to_dev(p, face_y):
    p = np.asarray(p, float)
    return np.stack([-p[..., 0], face_y - p[..., 1], DECK_Z + p[..., 2]], axis=-1)


ABD = np.arange(0.0, 120.01, 0.5)
DROP = np.arange(-40.0, 80.01, 0.5)
AA, DD = np.meshgrid(ABD, DROP, indexing='ij')


def thumb_read(ch, face_y):
    """Natural pad against the face, and the review's 'touch' rule: the least abduction at which a straight
    thumb lying at table level has its pad skin behind the contact plane, laterally on the flat."""
    nat = thumb(ch, *NATURAL)
    r = float(nat['r'])
    pad = to_dev(nat['pad'], face_y)
    sw = thumb(ch, AA, DD)
    p, ip, tip = (to_dev(sw[k], face_y) for k in ('pad', 'ip', 'tip'))
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    low = (z >= r) & (z <= FACE_Z1) & (ip[..., 2] >= 0.9 * r) & (tip[..., 2] >= 0.8 * r)
    ok = low & (x >= FACE_X0) & (x <= FACE_X1) & ((y - r) >= FACE_Y)
    rows = np.where(ok.any(axis=1))[0]
    abd = float(ABD[int(rows[0])]) if len(rows) else None
    return dict(natural_pad=[float(v) for v in pad], pad_radius=r,
                natural_pad_skin_to_face_mm=float(pad[1] - r - FACE_Y),          # negative: in front of the face
                natural_pad_centre_above_wall_top_mm=float(pad[2] - WALL_TOP_Z),
                min_abduction_to_touch_deg=abd)


def mu_needed(theta_deg, push, down):
    """The review's formula (use_loads.py): friction for a palm pushing `push` forward and `down` downward on a
    surface whose normal is tilted theta from vertical toward the player. Same as tan(atan(push/down) - theta)."""
    t = math.radians(theta_deg)
    return (push * math.cos(t) - down * math.sin(t)) / (push * math.sin(t) + down * math.cos(t))


PADZ = {}


def pose(pc, hc, pip, m, mode, p):
    if mode == 'crimp':
        return chain(pc, p, PADZ[(pc, hc, pip)], pip, mcp=m)
    s = PERCENTILES[pc]['HL'] / BASE_HL
    return chain(pc, p, 0.45 * TIP_LEN * s, pip, mcp=m, dip=90.0 - p - m - pip)


def first_contact(pc, hc, pip, m, mode):
    """Turn the hand about the pads, wrist coming down from high, until the palm line or the proximal phalanx
    touches the block or the wrist crease reaches the table."""
    face_y = hc - BAR_DEPTH / 2

    def st(p):
        ch = pose(pc, hc, pip, m, mode, p)
        return ch, palm_fit(ch, face_y), finger_fit(ch, face_y)

    def event(x):
        return x[1]['gap'] <= 0.0 or x[1]['wrist_crease'][1] < 0.0 or x[2]['clear'] <= 0.0

    p = 30.0
    if event(st(p)):
        return None                                          # no free start: not a posture this rule can place
    while p > -89.0:
        if event(st(p - 0.5)):
            lo, hi = p - 0.5, p
            for _ in range(40):
                mid = 0.5 * (lo + hi)
                if event(st(mid)):
                    lo = mid
                else:
                    hi = mid
            ch, f, g = st(hi)
            _, fl, gl = st(lo)
            first = 'palm' if fl['gap'] <= 0.0 else ('finger' if gl['clear'] <= 0.0 else 'wrist')
            return dict(ch=ch, fit=f, finger=g, pitch=hi, touching=fl['gap'] <= 0.0, first=first, face_y=face_y)
        p -= 0.5
    return None


def R(v, n=2):
    return None if v is None else round(float(v), n)


def rng(rows, key, n=1):
    v = [r[key] for r in rows if r.get(key) is not None]
    return [R(min(v), n), R(max(v), n)] if v else None


def rng_mu(rows, key):
    v = [r['mu_needed'][key] for r in rows if r['mu_needed'][key] is not None]
    return [min(v), max(v)] if v else None


LOADS = ((400, 100), (400, 190), (250, 100), (250, 190))
REACH = {50: 90, 55: 85, 60: 80, 65: 75}
out = dict(scope='Rigid v04 hand proxy, knuckle (MCP) flexion swept 0 to 75 degrees, two fingertips. Positions and angles only: '
                 'no soft tissue, no forces measured, no real hand.', quick=ARGS.quick)

# ---------------------------------------------------------------- 0 the copy against the review's rows
err = dict(gap=0.0, wrist=0.0, pad=0.0, abd=0.0, resolved_pitch=0.0, resolved_gap=0.0)
flat_review = dict(finger_first_in_resolve=0, finger_clear=[], distal_off_face=[])
for row in POSE['flat_posture']:
    pc, hc, pip = row['percentile'], row['hold_centre_mm'], row['pip_deg']
    PADZ[(pc, hc, pip)] = row['solved_pad_z_mm']
    face_y = hc - BAR_DEPTH / 2
    ch = chain(pc, row['solved_mc_pitch_deg'], row['solved_pad_z_mm'], pip)
    f = palm_fit(ch, face_y)
    th = thumb_read(ch, face_y)
    flat_review['finger_clear'].append(finger_fit(ch, face_y)['clear'])
    flat_review['distal_off_face'].append(ch['distal_off_face'])
    err['gap'] = max(err['gap'], abs(f['gap'] - row['palm']['gap_to_block_mm']))
    err['wrist'] = max(err['wrist'], max(abs(a - b) for a, b in zip(f['wrist_crease'], row['palm']['wrist_crease_yz'])))
    err['pad'] = max(err['pad'], max(abs(a - b) for a, b in zip(th['natural_pad'], row['thumb']['natural']['pad'])))
    t0 = row['thumb']['min_abduction_to_touch']
    assert (t0 is None) == (th['min_abduction_to_touch_deg'] is None), (pc, hc, pip)
    if t0 is not None:
        err['abd'] = max(err['abd'], abs(t0['abd_deg'] - th['min_abduction_to_touch_deg']))
    s0 = first_contact(pc, hc, pip, 13.0, 'crimp')
    if s0['first'] == 'finger':
        flat_review['finger_first_in_resolve'] += 1
    else:
        err['resolved_pitch'] = max(err['resolved_pitch'], abs(s0['pitch'] - row['solved_mc_pitch_deg']))
        err['resolved_gap'] = max(err['resolved_gap'], abs(s0['fit']['gap'] - row['palm']['gap_to_block_mm']))
out['copy_check_against_the_review_rows'] = {k: R(v, 3) for k, v in err.items()}
out['review_flat_rows'] = dict(rows=len(POSE['flat_posture']), finger_first_in_resolve=flat_review['finger_first_in_resolve'],
                               proximal_phalanx_clear_of_block_mm=[R(min(flat_review['finger_clear']), 1), R(max(flat_review['finger_clear']), 1)],
                               last_bone_off_hook_face_deg=[R(min(flat_review['distal_off_face']), 1), R(max(flat_review['distal_off_face']), 1)])
print('copy check, largest difference from the review rows (48 flat postures):', json.dumps(out['copy_check_against_the_review_rows']))
print('review flat rows:', json.dumps(out['review_flat_rows']))
assert err['gap'] < 0.02 and err['wrist'] < 0.02 and err['pad'] < 0.11 and err['abd'] < 0.01, 'copy differs from the review'
assert err['resolved_pitch'] <= 0.26 and err['resolved_gap'] < 0.6, 'first-contact rule differs from the review solve'

heel = POSE['heel_on_slope']
heel_rec = []
for x in heel:
    pc, hc = x['percentile'], x['hold_centre_mm']
    fy = hc - BAR_DEPTH / 2
    ch = chain(pc, -45.0, x['pad_z_mm'], x['with_pip_deg'], mcp=x['least_mcp_flex_deg'])
    f, g = palm_fit(ch, fy), finger_fit(ch, fy)
    nat = [float(v) for v in to_dev(thumb(ch, *NATURAL)['pad'], fy)]
    heel_rec.append(dict(pc=pc, reach=x['reach_mm'], mcp=x['least_mcp_flex_deg'], pip=x['with_pip_deg'],
                         knuckle_diff=abs(f['mcp_volar'][1] - CRIMP_TOP - x['mcp_volar_above_crimp_top_mm']),
                         pad_diff=max(abs(a - b) for a, b in zip(nat, x['thumb']['natural']['pad'])),
                         gap_mm=R(f['gap']), feature=f['feature'], finger_clear_mm=R(g['clear'], 1), last_bone_off_hook_face_deg=R(ch['distal_off_face'], 1),
                         knuckle_behind_hook_face_mm=R(f['mcp_volar'][0] - fy, 1), wrist_behind_hook_face_mm=R(f['wrist_crease'][0] - fy, 1),
                         wrist_z_mm=R(f['wrist_crease'][1], 1)))
out['review_heel_rows_rebuilt'] = dict(
    rows=len(heel_rec), largest_knuckle_height_difference_mm=R(max(h['knuckle_diff'] for h in heel_rec), 3),
    largest_thumb_pad_difference_mm=R(max(h['pad_diff'] for h in heel_rec), 3),
    proximal_phalanx_clear_of_block_mm=rng(heel_rec, 'finger_clear_mm'), last_bone_off_hook_face_deg=rng(heel_rec, 'last_bone_off_hook_face_deg'),
    knuckle_behind_hook_face_mm=rng(heel_rec, 'knuckle_behind_hook_face_mm'), wrist_behind_hook_face_mm=rng(heel_rec, 'wrist_behind_hook_face_mm'),
    rows_list=[{k: v for k, v in h.items() if k not in ('knuckle_diff', 'pad_diff')} for h in heel_rec])
print('review heel rows rebuilt:', json.dumps({k: v for k, v in out['review_heel_rows_rebuilt'].items() if k != 'rows_list'}))
for h in out['review_heel_rows_rebuilt']['rows_list']:
    print('   ', json.dumps(h))
# the review reports its heel rows with the angles rounded to 0.5 degrees, so the rebuild is good to about half a millimetre
assert out['review_heel_rows_rebuilt']['largest_knuckle_height_difference_mm'] < 0.6, 'heel rows differ from the review'

# ---------------------------------------------------------------- 1 the knuckle flexion sweep
PIPS = (45.0, 60.0, 70.0, 75.0)          # 70 added for the half-crimp band; its crimp pad height is interpolated
for (pc, hc, pip) in list(PADZ):
    if pip == 60.0:
        PADZ[(pc, hc, 70.0)] = PADZ[(pc, hc, 60.0)] + (PADZ[(pc, hc, 75.0)] - PADZ[(pc, hc, 60.0)]) * (10.0 / 15.0)
if ARGS.quick:
    MS = [float(m) for m in sorted(set(range(0, 76, 5)) | {13, 14})]
    GRID = [(pc, hc, pip) for pc in ('p5f', 'p50m') for hc in (50, 65) for pip in (60.0, 75.0)]
else:
    MS = [float(m) for m in range(0, 76)]
    GRID = [(pc, hc, pip) for pc in PERCENTILES for hc in (50, 55, 60, 65) for pip in PIPS]
MODES = ('crimp', 'hook')
BANDS = {'flat 0 to 20': (0, 20), 'mid 21 to 44': (21, 44), 'arched 45 to 75': (45, 75)}


def read(pc, hc, pip, m, mode):
    s = first_contact(pc, hc, pip, m, mode)
    if s is None:
        return None
    f, ch, g = s['fit'], s['ch'], s['finger']
    th = thumb_read(ch, s['face_y'])
    near = f['gap'] <= 1.0                                   # the review's rule: within 1 mm counts as touching
    if s['first'] == 'finger':
        cls, theta = 'F', g['normal_deg']
    elif not near:
        cls, theta = '-', None
    else:
        cls, theta = ('K' if f['t'] <= 0.0 else ('C' if f['feature'] == 'crest' else 'S')), f['normal_deg']
    # fingertip limits (mine): the crimp tip may not turn more than 5 degrees past the hook face (the bone would be inside the bar);
    # the hook tip joint stays between 15 degrees bent back and 80 degrees flexed
    if (mode == 'crimp' and ch['distal_off_face'] < -5.0) or (mode == 'hook' and not -15.0 <= ch['dip'] <= 80.0):
        cls = 'X'
    return dict(
        mode=mode, pc=pc, reach=REACH[hc], pip=pip, mcp=m, cls=cls, palm_pitch_deg=R(-s['pitch']), dip_deg=R(ch['dip'], 1),
        last_bone_off_hook_face_deg=R(ch['distal_off_face'], 1), touching=s['touching'], within_1mm=near,
        gap_mm=R(max(f['gap'], 0.0)), feature=f['feature'], contact_t=R(f['t'], 3), contact_from_mcp_mm=R(f['along_mm'], 1),
        contact_normal_deg=R(theta, 1), finger_clear_mm=R(g['clear'], 1),
        knuckle_behind_crest_mm=R(f['mcp_volar'][0] - CREST_C[0], 1), knuckle_behind_hook_face_mm=R(f['mcp_volar'][0] - s['face_y'], 1),
        wrist_behind_hook_face_mm=R(f['wrist_crease'][0] - s['face_y'], 1),
        wrist_behind_end_mm=R(f['wrist_crease'][0] - FRAME_END_Y, 1), wrist_z_mm=R(max(f['wrist_crease'][1], 0.0), 1),
        knuckle_skin_above_crimp_top_mm=R(f['mcp_volar'][1] - CRIMP_TOP, 1),
        mu_needed={f'{p}/{d}': (R(mu_needed(theta, p, d)) if theta is not None else None) for p, d in LOADS},
        thumb_pad_skin_to_face_mm=R(th['natural_pad_skin_to_face_mm'], 1),
        thumb_pad_above_wall_top_mm=R(th['natural_pad_centre_above_wall_top_mm'], 1),
        thumb_pad_x_mm=R(th['natural_pad'][0], 1),
        thumb_pad_skin_behind_hook_face_mm=R(th['natural_pad'][1] - th['pad_radius'] - s['face_y'], 1),
        thumb_min_abduction_deg=th['min_abduction_to_touch_deg'])


sweep = []
unplaced = {m: 0 for m in MODES}
for mode in MODES:
    for pc, hc, pip in GRID:
        for m in MS:
            row = read(pc, hc, pip, m, mode)
            if row is None:
                unplaced[mode] += 1
            else:
                sweep.append(row)
    print(f'sweep {mode}: {sum(r["mode"] == mode for r in sweep)} postures placed, {unplaced[mode]} not placed', flush=True)
out['sweep'] = sweep
out['not_placed'] = unplaced


def sel(rows, **kw):
    return [r for r in rows if all(r[k] == v for k, v in kw.items())]


def intervals(rows):
    """Rows of one hand, setting and fold in knuckle order to a string such as 'K 0-10, C 11-13, - 14-64, S 65-75'."""
    parts, start, prev, cur = [], None, None, None
    for r in rows:
        if r['cls'] != cur:
            if cur is not None:
                parts.append(f'{cur} {start:g}-{prev:g}')
            cur, start = r['cls'], r['mcp']
        prev = r['mcp']
    if cur is not None:
        parts.append(f'{cur} {start:g}-{prev:g}')
    return ', '.join(parts)


def thumb60(rows):
    return [r for r in rows if r['thumb_min_abduction_deg'] is not None and r['thumb_min_abduction_deg'] <= 60.0]


def brace_thumb(rows, key, limit):
    """Postures whose palm contact needs no more friction than `limit` for the load `key`, and what the thumb does there."""
    b = [r for r in rows if r['cls'] in 'KCS' and r['mu_needed'][key] is not None and r['mu_needed'][key] <= limit]
    return dict(postures=len(b), by_class={c: sum(r['cls'] == c for r in b) for c in 'KCS'}, mcp=rng(b, 'mcp', 0), palm_pitch=rng(b, 'palm_pitch_deg'),
                knuckle_above_crimp_top=rng(b, 'knuckle_skin_above_crimp_top_mm'),
                thumb_within_60=len(thumb60(b)), thumb_min_abduction=rng(b, 'thumb_min_abduction_deg'),
                natural_pad_skin_to_face=rng(b, 'thumb_pad_skin_to_face_mm'), natural_pad_above_wall_top=rng(b, 'thumb_pad_above_wall_top_mm'))


def band_table(rows):
    table = {}
    for b, (lo, hi) in BANDS.items():
        for c in 'KCS-FX':
            sub = [r for r in rows if lo <= r['mcp'] <= hi and r['cls'] == c]
            if not sub:
                continue
            table[f'{b} {c}'] = dict(
                postures=len(sub), palm_pitch=rng(sub, 'palm_pitch_deg'), contact_normal=rng(sub, 'contact_normal_deg'),
                mu_400_190=rng_mu(sub, '400/190'), mu_400_100=rng_mu(sub, '400/100'), mu_250_190=rng_mu(sub, '250/190'),
                gap=rng(sub, 'gap_mm'), knuckle_above_crimp_top=rng(sub, 'knuckle_skin_above_crimp_top_mm'),
                knuckle_behind_hook_face=rng(sub, 'knuckle_behind_hook_face_mm'), wrist_behind_hook_face=rng(sub, 'wrist_behind_hook_face_mm'),
                wrist_behind_end=rng(sub, 'wrist_behind_end_mm'), last_bone_off_hook_face=rng(sub, 'last_bone_off_hook_face_deg'),
                dip=rng(sub, 'dip_deg'), finger_clear=rng(sub, 'finger_clear_mm'),
                thumb_reaches_plane_in=sum(r['thumb_min_abduction_deg'] is not None for r in sub),
                thumb_min_abduction=rng(sub, 'thumb_min_abduction_deg'), thumb_within_60=len(thumb60(sub)),
                natural_pad_skin_to_face=rng(sub, 'thumb_pad_skin_to_face_mm'), natural_pad_above_wall_top=rng(sub, 'thumb_pad_above_wall_top_mm'),
                natural_pad_skin_behind_hook_face=rng(sub, 'thumb_pad_skin_behind_hook_face_mm'))
    return table


def per_setting(rows_mode):
    res = []
    for pc in PERCENTILES:
        for reach in (90, 85, 80, 75):
            rows = sel(rows_mode, pc=pc, reach=reach)
            if not rows:
                continue
            flatc = [r for r in rows if r['mcp'] <= 20 and r['cls'] in 'KC']
            arch = [r for r in rows if r['mcp'] >= 45 and r['cls'] in 'CS']
            t60 = thumb60(rows)
            both = [r for r in t60 if r['cls'] in 'KCS']
            res.append(dict(
                pc=pc, reach=reach,
                gap_at_mcp13_by_pip={int(r['pip']): r['gap_mm'] for r in rows if r['mcp'] == 13},
                classes_by_pip={int(p): intervals(sel(rows, pip=p)) for p in PIPS if sel(rows, pip=p)},
                flat_contact_postures=len(flatc), flat_contact_mcp=rng(flatc, 'mcp', 0), flat_contact_mu_400_190=rng_mu(flatc, '400/190'),
                largest_gap_mid_band_mm=max((r['gap_mm'] for r in rows if 21 <= r['mcp'] <= 44), default=None),
                arched_contact_least_mcp_by_pip={int(p): min((r['mcp'] for r in arch if r['pip'] == p), default=None) for p in PIPS},
                least_mcp_mu05_400_190=min((r['mcp'] for r in rows if r['cls'] in 'KCS' and r['mu_needed']['400/190'] <= 0.5), default=None),
                least_mcp_mu08_400_190=min((r['mcp'] for r in rows if r['cls'] in 'KCS' and r['mu_needed']['400/190'] <= 0.8), default=None),
                least_mcp_mu05_250_190=min((r['mcp'] for r in rows if r['cls'] in 'KCS' and r['mu_needed']['250/190'] <= 0.5), default=None),
                least_mcp_mu05_400_190_no_K=min((r['mcp'] for r in rows if r['cls'] in 'CS' and r['mu_needed']['400/190'] <= 0.5), default=None),
                thumb_within_60=len(t60), thumb_within_60_mcp=rng(t60, 'mcp', 0),
                palm_and_thumb_within_60=len(both), palm_and_thumb_classes=''.join(sorted(set(r['cls'] for r in both))),
                palm_and_thumb_mcp=rng(both, 'mcp', 0), palm_and_thumb_pips=sorted(set(r['pip'] for r in both)),
                palm_and_thumb_mu_400_190=rng_mu(both, '400/190'), palm_and_thumb_last_bone_off_hook_face=rng(both, 'last_bone_off_hook_face_deg')))
    return res


HDR = ('mcp', 'cls', 'pitch', 'gap', 'feature', 'fromMCP', 'normal', 'finger', 'wristY', 'knuck', 'kHook', 'offFace', 'dip', 'mu400/190',
       'mu250/190', 'padY', 'padZ', 'abd')
TABLES = (('p50m', 90, 60.0), ('p50m', 90, 75.0), ('p50m', 85, 70.0), ('p95m', 90, 75.0), ('p95m', 90, 60.0), ('p5m', 85, 60.0), ('p5f', 75, 75.0))
out['by_mode'] = {}
for mode in MODES:
    rows_mode = sel(sweep, mode=mode)
    print(f'\n================ fingertip: {mode} ================')
    print('SWEEP, every 5 degrees of knuckle flexion (pitch = palm pitch = wrist extension with the forearm on the table; '
          'wristY = wrist crease behind the frame end; knuck = knuckle skin above the crimp top; kHook = knuckle skin behind the hook face; '
          'offFace = last finger bone off the hook face; padY, padZ = natural thumb pad skin to the face and centre above the wall top)')
    for pc, reach, pip in TABLES:
        rows = sel(rows_mode, pc=pc, reach=reach, pip=pip)
        if not rows:
            continue
        print(f'\n{mode} {pc} reach {reach} PIP {pip:.0f}')
        print(' '.join(f'{h:>9}' for h in HDR))
        for r in rows:
            if r['mcp'] % 5 == 0 or r['mcp'] == 13:
                vals = (r['mcp'], r['cls'], r['palm_pitch_deg'], r['gap_mm'], r['feature'], r['contact_from_mcp_mm'], r['contact_normal_deg'],
                        r['finger_clear_mm'], r['wrist_behind_end_mm'], r['knuckle_skin_above_crimp_top_mm'], r['knuckle_behind_hook_face_mm'],
                        r['last_bone_off_hook_face_deg'], r['dip_deg'], r['mu_needed']['400/190'], r['mu_needed']['250/190'],
                        r['thumb_pad_skin_to_face_mm'], r['thumb_pad_above_wall_top_mm'], r['thumb_min_abduction_deg'])
                print(' '.join(f'{str(v):>9}' for v in vals))

    summary = per_setting(rows_mode)
    print(f'\n{mode}: PER HAND AND SETTING (PIP 45, 60, 70, 75; knuckle flexion 0 to 75; classes K C S - F as in the header)')
    for r in summary:
        print(' ', json.dumps(r))

    at13 = [r for r in rows_mode if r['mcp'] == 13 and r['pip'] != 70.0]
    t60 = thumb60([r for r in rows_mode if r['cls'] != 'X'])
    t60c = [r for r in t60 if r['cls'] in 'KCS']
    tot = dict(postures=len(rows_mode), by_class={c: sum(r['cls'] == c for r in rows_mode) for c in 'KCS-FX'},
               palm_zero_gap=sum(r['touching'] for r in rows_mode if r['cls'] != 'X'),
               at_mcp13_rows=len(at13), at_mcp13_palm_within_1mm=sum(r['within_1mm'] for r in at13),
               thumb_within_60=len(t60), thumb_within_60_by_class={c: sum(r['cls'] == c for r in t60) for c in 'KCS-F'},
               thumb_within_60_mcp=rng(t60, 'mcp', 0),
               palm_and_thumb_within_60=dict(
                   postures=len(t60c), by_band={b: len([r for r in t60c if lo <= r['mcp'] <= hi]) for b, (lo, hi) in BANDS.items()},
                   hands_and_settings=sorted(set(f"{r['pc']} {r['reach']}" for r in t60c)), pips=sorted(set(r['pip'] for r in t60c)),
                   mcp=rng(t60c, 'mcp', 0), palm_pitch=rng(t60c, 'palm_pitch_deg'), contact_normal=rng(t60c, 'contact_normal_deg'),
                   mu_400_190=rng_mu(t60c, '400/190'), mu_400_100=rng_mu(t60c, '400/100'), thumb_min_abduction=rng(t60c, 'thumb_min_abduction_deg'),
                   last_bone_off_hook_face=rng(t60c, 'last_bone_off_hook_face_deg'), knuckle_above_crimp_top=rng(t60c, 'knuckle_skin_above_crimp_top_mm'),
                   knuckle_behind_crest=rng(t60c, 'knuckle_behind_crest_mm'), wrist_behind_end=rng(t60c, 'wrist_behind_end_mm')),
               brace_mu05_400_190=brace_thumb(rows_mode, '400/190', 0.5), brace_mu08_400_190=brace_thumb(rows_mode, '400/190', 0.8),
               brace_mu05_250_190=brace_thumb(rows_mode, '250/190', 0.5))
    bt = band_table(rows_mode)
    print(f'\n{mode}: TOTALS')
    for k, v in tot.items():
        print(' ', k, ':', json.dumps(v))
    print(f'{mode}: BY KNUCKLE BAND AND CONTACT CLASS')
    for k, v in bt.items():
        print(' ', k, ':', json.dumps(v))

    # contact normal bands, palm within 1 mm
    tw = [r for r in rows_mode if r['cls'] in 'KCS']
    nb = {}
    for lo, hi in ((-90, 26), (26, 38), (38, 45.01), (45.01, 91)):
        band = [r for r in tw if lo <= r['contact_normal_deg'] < hi]
        nb[f'contact_normal_{lo:g}_to_{hi:g}'] = dict(
            postures=len(band), classes={c: sum(r['cls'] == c for r in band) for c in 'KCS'},
            thumb_within_60=len(thumb60(band)), thumb_min_abduction=rng(band, 'thumb_min_abduction_deg'),
            natural_pad_skin_to_face=rng(band, 'thumb_pad_skin_to_face_mm'), natural_pad_above_wall_top=rng(band, 'thumb_pad_above_wall_top_mm'),
            wrist_extension=rng(band, 'palm_pitch_deg'), knuckle_above_crimp_top=rng(band, 'knuckle_skin_above_crimp_top_mm'),
            mcp=rng(band, 'mcp', 0))
    print(f'{mode}: BY CONTACT NORMAL (palm within 1 mm)')
    for k, v in nb.items():
        print(' ', k, ':', json.dumps(v))

    # the brief's half crimp (DESIGN_BRIEF.md B2): MCP 13 to 15, PIP 66 to 75, wrist 14 to 17, palm skin under the knuckle +25 to +41
    box = [r for r in rows_mode if 13 <= r['mcp'] <= 15 and r['pip'] in (70.0, 75.0)]
    hcb = dict(postures=len(box), by_class={c: sum(r['cls'] == c for r in box) for c in 'KCS-FX'},
               palm_pitch=rng(box, 'palm_pitch_deg'), knuckle_above_crimp_top=rng(box, 'knuckle_skin_above_crimp_top_mm'),
               knuckle_behind_hook_face=rng(box, 'knuckle_behind_hook_face_mm'), last_bone_off_hook_face=rng(box, 'last_bone_off_hook_face_deg'),
               dip=rng(box, 'dip_deg'), contact_normal_when_within_1mm=rng([r for r in box if r['cls'] in 'KCS'], 'contact_normal_deg'),
               mu_400_190_when_within_1mm=rng_mu([r for r in box if r['cls'] in 'KCS'], '400/190'))
    # knuckle skin at +25 or more above the crimp top: which classes
    hi25 = [r for r in rows_mode if r['knuckle_skin_above_crimp_top_mm'] >= 25.0 and r['cls'] != 'X']
    k25 = dict(postures=len(hi25), by_class={c: sum(r['cls'] == c for r in hi25) for c in 'KCS-F'}, least_mcp=rng(hi25, 'mcp', 0),
               least_mcp_with_palm_contact=rng([r for r in hi25 if r['cls'] in 'KCS'], 'mcp', 0),
               palm_pitch_with_palm_contact=rng([r for r in hi25 if r['cls'] in 'KCS'], 'palm_pitch_deg'))
    lowk = [r for r in rows_mode if r['mcp'] <= 20 and r['cls'] in 'KC']
    print(f'{mode}: BRIEF HALF CRIMP (MCP 13 to 15, PIP 70 and 75):', json.dumps(hcb))
    print(f'{mode}: KNUCKLE SKIN 25 mm OR MORE ABOVE THE CRIMP TOP:', json.dumps(k25))
    print(f'{mode}: FLAT BAND WITH PALM CONTACT, knuckle skin above the crimp top:', json.dumps(rng(lowk, 'knuckle_skin_above_crimp_top_mm')))
    out['by_mode'][mode] = dict(per_setting=summary, totals=tot, by_band_and_class=bt, by_contact_normal=nb, brief_half_crimp_box=hcb,
                                knuckle_25_or_more=k25, flat_band_contact_knuckle_height=rng(lowk, 'knuckle_skin_above_crimp_top_mm'))

# the two fingertips side by side at the review's knuckle angle (K-38's table)
if any(r['mcp'] == 13 for r in sweep):
    print('\nGAP AT KNUCKLE 13 DEGREES, mm, PIP 45 / 60 / 75: crimp fingertip | hook fingertip')
    cmp13 = []
    for pc in PERCENTILES:
        for reach in (90, 85, 80, 75):
            g = {mode: [next((r['gap_mm'] for r in sweep if r['mode'] == mode and r['pc'] == pc and r['reach'] == reach and r['pip'] == p
                              and r['mcp'] == 13), None) for p in (45.0, 60.0, 75.0)] for mode in MODES}
            if any(v is not None for v in g['crimp'] + g['hook']):
                cmp13.append(dict(pc=pc, reach=reach, **g))
                print(f'  {pc:>5} reach {reach}: {g["crimp"]} | {g["hook"]}')
    out['gap_at_mcp13_crimp_and_hook'] = cmp13

# ---------------------------------------------------------------- 3 read from the review's own rows
flat = POSE['flat_posture']
touching22 = [x for x in flat if abs(x['palm']['gap_to_block_mm']) <= 1.0]


def hookface(x):
    return x['hold_centre_mm'] - BAR_DEPTH / 2


out['from_the_review_rows'] = dict(
    flat_touching_rows=len(touching22),
    flat_touching_hook_possible=sum(x['thumb']['hook_front_face']['possible'] for x in touching22),
    heel_rows=len(heel), heel_hook_possible=sum(x['thumb']['hook_front_face']['possible'] for x in heel),
    flat_touching_natural_pad_skin_behind_hook_face_mm=[
        R(min(x['thumb']['natural']['pad'][1] - x['thumb']['pad_radius_mm'] - hookface(x) for x in touching22), 1),
        R(max(x['thumb']['natural']['pad'][1] - x['thumb']['pad_radius_mm'] - hookface(x) for x in touching22), 1)],
    heel_natural_pad_skin_behind_hook_face_mm=[
        R(min(x['thumb']['natural']['pad'][1] - x['thumb']['pad_radius_mm'] - hookface(x) for x in heel), 1),
        R(max(x['thumb']['natural']['pad'][1] - x['thumb']['pad_radius_mm'] - hookface(x) for x in heel), 1)],
    thumb_face_behind_hook_face_mm={str(REACH[hc]): FACE_Y - (hc - BAR_DEPTH / 2) for hc in (50, 55, 60, 65)},
    palm_wall_behind_hook_face_mm={str(REACH[hc]): R(WALL_Y - (hc - BAR_DEPTH / 2), 1) for hc in (50, 55, 60, 65)},
    natural_pad_x_mm=[min(x['thumb']['natural']['pad'][0] for x in flat + heel), max(x['thumb']['natural']['pad'][0] for x in flat + heel)],
    pocket_half_width_mm=POCKET_HALF,
    flat_rows_palm_off_with_thumb_within_60=len([x for x in flat if abs(x['palm']['gap_to_block_mm']) > 1.0 and x['thumb']['min_abduction_to_touch']
                                                 and x['thumb']['min_abduction_to_touch']['abd_deg'] <= 60]),
    flat_rows_palm_touching_with_thumb_within_60=len([x for x in touching22 if x['thumb']['min_abduction_to_touch']
                                                      and x['thumb']['min_abduction_to_touch']['abd_deg'] <= 60]))
print('\nFROM THE REVIEW ROWS')
for k, v in out['from_the_review_rows'].items():
    print(' ', k, ':', json.dumps(v))

# ---------------------------------------------------------------- 4 hand calculations (calculated, not measured)
calc = {}
# 4a brace statics: largest push a contact tilted theta carries = down * tan(theta + atan(mu))
calc['brace_capacity_N'] = {f'contact normal {th:g} deg': {f'down {d} N, mu {mu}': R(d * math.tan(math.radians(th) + math.atan(mu)), 0)
                                                           for d in (100, 190) for mu in (0.3, 0.5, 0.8)} for th in (17.0, 26.5, 45.0)}
calc['contact_normal_needed_deg'] = {f'push {p} N, down {d} N, mu {mu}': R(math.degrees(math.atan(p / d) - math.atan(mu)), 1)
                                     for p, d in LOADS for mu in (0.3, 0.5, 0.8)}
calc['down_force_for_400N_N'] = {f'contact normal {th:g} deg, mu {mu}': R(400 / math.tan(math.radians(th) + math.atan(mu)), 0)
                                 for th in (17.0, 26.5, 45.0) for mu in (0.3, 0.5, 0.8)}
calc['down_force_for_250N_N'] = {f'contact normal {th:g} deg, mu {mu}': R(250 / math.tan(math.radians(th) + math.atan(mu)), 0)
                                 for th in (17.0, 26.5, 45.0) for mu in (0.3, 0.5, 0.8)}
# 4a2 the same statics at the fingertip: a last bone lying off the hook face by a degrees bears on the bar's far top edge with a
#     normal a degrees short of horizontal; it holds without any down-force when a <= atan(mu), else it needs pull / tan(90 - a + atan(mu))
calc['fingertip_holds_without_down_force_up_to_off_face_deg'] = {f'mu {mu}': R(math.degrees(math.atan(mu)), 1) for mu in (0.3, 0.5, 0.8)}
calc['fingertip_down_force_for_400N_N'] = {
    f'off face {a} deg, mu {mu}': (0 if a <= math.degrees(math.atan(mu)) else R(400 / math.tan(math.radians(90 - a) + math.atan(mu)), 0))
    for a in (15, 31, 40, 49, 58, 67) for mu in (0.3, 0.5, 0.8)}


# 4b contact band on the crest against tissue indentation, palm line at pitch p tangent to the 2 mm crest arc.
#    Arc from the wall (normal 90 deg forward) to the slope (normal 45 deg back). Width is measured along the palm line.
def band(delta, p_deg, r=2.0):
    a_s = math.radians(45.0 - p_deg)
    d_s = r * (1 - math.cos(a_s))
    if delta <= d_s:
        slope_side = r * math.sin(math.acos(1 - delta / r))
    else:
        slope_side = r * math.sin(a_s) + (delta - d_s) / math.tan(a_s)
    if delta <= r:                                            # the arc reaches its largest projection at 90 degrees
        wall_side = r * math.sin(math.acos(1 - delta / r))
    else:
        wall_side = r
    return slope_side + wall_side


def winkler_normal(delta, p_deg, r=2.0, n=4000):
    """First-order soft palm: pressure proportional to the local indentation, measured along the palm normal, acting
    normal to the block surface. Direction of the resultant on the palm, degrees from vertical toward the player."""
    p = math.radians(p_deg)
    a0, a1 = math.radians(-90.0), math.radians(45.0)
    fy = fz = 0.0
    da = (a1 - a0) / n
    for i in range(n):                                        # the crest arc, by its normal angle a
        a = a0 + (i + 0.5) * da
        depth = delta - r * (1.0 - math.cos(a - p))
        if depth > 0.0:
            fy += depth * math.sin(a) * r * da
            fz += depth * math.cos(a) * r * da
    d0 = delta - r * (1.0 - math.cos(a1 - p))                 # the slope below the arc: depth falls by sin(45 - p) per mm
    if d0 > 0.0:
        area = 0.5 * d0 * d0 / math.sin(a1 - p)
        fy += area * math.sin(a1)
        fz += area * math.cos(a1)
    dw = delta - r * (1.0 - math.cos(a0 - p))                 # the wall below the arc: depth falls by cos(p) per mm
    if dw > 0.0:
        fy -= 0.5 * dw * dw / math.cos(p)
    return math.degrees(math.atan2(fy, fz))


calc['crest_band_mm_by_indentation'] = {f'palm pitch {p:g} deg': {f'{d:g} mm': R(band(d, p), 1) for d in (1, 2, 3, 4, 5)} for p in (17.0, 26.5)}
calc['crest_pressure_kPa_50th_hand_88mm'] = {f'palm pitch {p:g} deg, {n} N': {f'{d:g} mm': R(n / (88.0 * band(d, p)) * 1000, 0) for d in (1, 2, 3, 4, 5)}
                                             for p in (17.0, 26.5) for n in (250, 400)}
calc['band_for_576kPa_at_400N_on_88mm_mm'] = R(400 / (0.576 * 88.0), 1)
calc['soft_palm_resultant_normal_deg_by_indentation'] = {f'palm pitch {p:g} deg': {f'{d:g} mm': R(winkler_normal(d, p), 1) for d in (1, 2, 3, 4, 5)}
                                                         for p in (17.0, 26.5)}
# 4c yaw: a hand turned psi about the vertical through the middle finger pad moves the thumb pad back by about
#     x_pad * sin(psi) - (y_pad - y_face) * (1 - cos(psi))
calc['thumb_pad_moves_back_mm_with_yaw'] = {f'{psi} deg': dict(
    flat=R(96.6 * math.sin(math.radians(psi)) - 70.0 * (1 - math.cos(math.radians(psi))), 1),
    arched=R(96.6 * math.sin(math.radians(psi)) - 43.0 * (1 - math.cos(math.radians(psi))), 1)) for psi in (10, 20)}
# 4d a thumb bent back in the palm plane at its MCP by e (the proxy cannot): pad moves back by (p1 + p2/2) * (cos(abd) - cos(abd + e))
calc['thumb_pad_moves_back_mm_with_inplane_extension_at_60_abd'] = {f'{e} deg': R((31.0 + 13.5) * (math.cos(math.radians(60)) - math.cos(math.radians(60 + e))), 1)
                                                                     for e in (10, 20)}
# 4e wrist: the arched palm rises 45 degrees from the wrist toward the knuckles. With the wrist on the table and the elbow h above the
#     table top on a 250 mm forearm, the wrist extension is 45 + asin(h / 250): a raised elbow adds, a dropped elbow takes away.
calc['arched_wrist_extension_deg_by_elbow_height'] = {f'elbow {h:+d} mm from the table top': R(45.0 + math.degrees(math.asin(h / 250.0)), 0)
                                                      for h in (-65, 0, 65)}
# 4f arched posture: where a horizontal line at the pad height meets the slope, as a fraction from the crest end to the wrist end
pz = [x['pad_z_mm'] for x in heel]
calc['arched_pull_line_meets_slope_at_fraction_from_crest'] = [R((RAMP_C - (DECK_Z + z) - RAMP_Y0) / (RAMP_Y1 - RAMP_Y0), 2) for z in (max(pz), min(pz))]
out['hand_calculations'] = calc
print('\nHAND CALCULATIONS')
for k, v in calc.items():
    print(' ', k, ':', json.dumps(v))

OUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as fh:
    json.dump(out, fh, indent=1)
print('\nwrote', OUT)
