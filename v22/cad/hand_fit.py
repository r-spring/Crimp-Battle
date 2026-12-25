"""Does Crimp Battle v22 fit real hands? Side-view hand model run on the actual CAD geometry.

What it does
  For each hand size it plants the heel of the hand on the palm block, hooks four fingertips over the
  crimp bar and solves every finger joint. It then asks, with the heel staying where it is, whether the
  fingers can follow the bar through the whole stroke: from the win stop (bar pulled in 27 mm) to the
  opponent's win stop (bar dragged out 27 mm). It also places the thumb and checks finger gaps, finger
  room and bar width. Results go to hand_fit.json; hand_figures.py draws them.

Hand length (HL) = wrist crease to middle fingertip, hand flat. Reach = rear edge of the palm block to the
pulling face of the bar.

Where the numbers come from
  Adult hand sizes      ANSUR II (2012), 5th / 50th / 95th percentile
  Children              NIST AnthroKids, 1975 survey, combined sexes
  Joint positions       Buchholz, Armstrong & Goldstein (1992), Ergonomics 35:261-273, fractions of hand length / breadth
  Finger thickness      Greiner (1991) index-finger depths; other fingers by its ratios
  Joint limits          published active ranges, kept inside: knuckle 90, middle joint 105, end joint 75, wrist 65 deg
  Skin friction         0.5 on dry printed plastic, so the fingertip must hang at least 63 deg below horizontal

This is a calculation, not a test with real people. Tendon strength, comfort and flexibility differ between
people with the same hand length.
"""
from __future__ import annotations

import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import P, finger_gap_at_win, palm_profile, thumb_face_s

ROOT = Path(__file__).resolve().parents[1]

# (name, hand length, hand breadth) in mm
HANDS = [
    ("Child, 10 years", 146, 68),
    ("Child, 12 years", 158, 73),
    ("Woman, 5th percentile", 165, 72),
    ("Man, 5th percentile", 177, 81),
    ("Woman, average", 180, 78),
    ("Man, average", 193, 88),
    ("Woman, 95th percentile", 199, 85),
    ("Man, 95th percentile", 210, 96),
]
ADULTS = [h for h in HANDS if "Child" not in h[0]]

# Joint centres: x along the hand (fraction of HL from the wrist crease), z across it (fraction of breadth),
# segment lengths (fraction of HL), joint depths relative to the index finger
FINGERS = {
    "index": dict(x=0.447, z=-0.251, seg=(0.245, 0.143, 0.097), kp=1.00, kd=1.00),
    "middle": dict(x=0.446, z=0.000, seg=(0.266, 0.170, 0.108), kp=1.03, kd=1.03),
    "ring": dict(x=0.409, z=0.206, seg=(0.244, 0.165, 0.107), kp=0.97, kd=0.97),
    "little": dict(x=0.368, z=0.402, seg=(0.204, 0.117, 0.093), kp=0.86, kd=0.88),
}
THUMB = dict(x=0.073, z=-0.196, seg=(0.251, 0.196, 0.158))
TIP = 3.95 / 183.0          # flesh beyond the last bone
PIP_DEPTH = 17.8 / 178.1    # index finger, middle joint
DIP_DEPTH = 14.0 / 178.1    # index finger, end joint
PIP_BREADTH = 19.4 / 178.1
FOUR_FINGERS = 1.00 + 1.01 + 0.94 + 0.82   # summed breadths relative to the index finger
KNUCKLE_THICKNESS = 30.5 / 178.0
PALMAR = 0.6                # share of the finger's thickness on the palm side of the joint centres
MU = 0.5
SQUASH = 3.0                # mm of soft tissue that may flatten at a contact
LIMITS = dict(mcp=(-20.0, 90.0), pip=(0.0, 105.0), dip=(-25.0, 75.0), wrist=65.0)

THETA = np.arange(0.0, 66.0, 2.5)      # palm pitch
HEEL = np.arange(0.13, 0.23, 0.03)     # where the block crest sits under the hand, fraction of HL from the wrist crease
YAW = np.array([0.0, 8.0, 16.0])       # forearm turned so the little finger gets further forward
TIP_DEG = np.arange(math.degrees(math.atan(1.0 / MU)) + 1.6, 106.0, 5.0)   # fingertip angle below horizontal: 65 .. 105
PAD = np.array([4.0, 6.0, 8.0])        # contact point, mm from the fingertip


def densify(pts: np.ndarray, step: float = 0.5) -> np.ndarray:
    out = []
    for a, b in zip(pts, np.roll(pts, -1, axis=0)):
        n = max(1, int(np.hypot(*(b - a)) / step))
        out += [a + (b - a) * i / n for i in range(n)]
    return np.array(out)


BLOCK = densify(np.array(palm_profile(24)))
BAR_TOP, DECK = P["crimp_top_z_mm"], P["grip_deck_top_z_mm"]
BAR_R, BAR_DEPTH = P["crimp_top_radius_mm"], P["crimp_depth_mm"]
STROKE = P["win_travel_mm"]


def recommend(hl: float) -> float:
    """Setting nearest to half the hand length; the smaller one on a tie."""
    return min(sorted(P["reach_mm"]), key=lambda r: abs(r - hl / 2.0))


def bar_outline(r: float) -> np.ndarray:
    x0, x1, q = r - BAR_DEPTH, r, np.linspace(0.0, math.pi / 2.0, 8)
    return np.array([(x0, DECK), (x0, BAR_TOP - BAR_R)]
                    + [(x0 + BAR_R - BAR_R * math.cos(t), BAR_TOP - BAR_R + BAR_R * math.sin(t)) for t in q]
                    + [(x1 - BAR_R + BAR_R * math.sin(t), BAR_TOP - BAR_R + BAR_R * math.cos(t)) for t in q] + [(x1, DECK)])


def seat_palm(hl: float, theta: float, xc: float):
    """Palm pitched by theta with the block crest under palm point xc. Returns the wrist crease and the palm axes."""
    d, n = np.array([math.cos(theta), math.sin(theta)]), np.array([-math.sin(theta), math.cos(theta)])
    crest = BLOCK[np.argmax(BLOCK[:, 1])]
    x, y = (BLOCK - crest) @ d + xc, (BLOCK - crest) @ n
    u = x / hl
    hollow = np.where((u > 0.22) & (u < 0.42), 0.030 * hl * np.sin(np.clip((u - 0.22) / 0.20, 0, 1) * math.pi), 0.0)
    heel = np.where(u < 0.08, 0.42 * hl * (0.08 - np.clip(u, -0.05, 0.08)), 0.0)
    near = (u > -0.05) & (u < 0.55)
    lift = (y - hollow - heel)[near].max() - SQUASH
    return crest - xc * d + lift * n, d, n


def penetration(points, a, b, ra, rb):
    """Deepest overlap of an obstacle outline with a finger segment (thinner on the back of the finger)."""
    ab = b - a
    t = np.clip(((points[None] - a[:, None]) * ab[:, None]).sum(-1) / (ab ** 2).sum(-1)[:, None], 0, 1)
    dv = points[None] - (a[:, None] + t[..., None] * ab[:, None])
    side = ab[:, None, 0] * dv[..., 1] - ab[:, None, 1] * dv[..., 0]
    rr = ra + t * (rb - ra)
    return np.where(side <= 0, rr, 0.67 * rr).__sub__(np.hypot(dv[..., 0], dv[..., 1])).max(1)


def wrap(a):
    return (a + 180.0) % 360.0 - 180.0


def solve_hand(hl: float, hb: float, reaches: np.ndarray):
    """cost[reach, pitch, heel, yaw]: posture cost summed over the four fingers (inf = cannot hold), plus the chosen fingertip poses."""
    top = BLOCK[BLOCK[:, 1] > P["palm_rear_top_z_mm"] - 8.0][::3]
    th = np.radians(THETA)
    D, N = np.stack([np.cos(th), np.sin(th)], 1), np.stack([-np.sin(th), np.cos(th)], 1)
    W, wrist = np.zeros((len(th), len(HEEL), 2)), np.full((len(th), len(HEEL)), np.nan)
    for i, t in enumerate(th):
        for j, xc in enumerate(HEEL):
            W[i, j], _, n = seat_palm(hl, float(t), xc * hl)
            joint = W[i, j] + 0.115 * hl * n
            if joint[1] >= 0.105 * hl - 0.5:                     # the forearm stays above the table, elbow resting on it
                wrist[i, j] = THETA[i] - math.degrees(math.asin(np.clip((joint[1] - 0.23 * hl) / (1.40 * hl), -1, 1)))
    wrist_ok = np.nan_to_num(wrist, nan=999.0) <= LIMITS["wrist"]
    shape = (len(reaches), len(th), len(HEEL), len(YAW))
    total, pick = np.zeros(shape), {}
    de = np.radians(TIP_DEG)
    u, nn = np.stack([np.cos(de), -np.sin(de)], 1), np.stack([np.sin(de), np.cos(de)], 1)
    for name, f in FINGERS.items():
        lp, lm, ld = f["seg"][0] * hl, f["seg"][1] * hl, (f["seg"][2] + TIP) * hl
        dd, pd = DIP_DEPTH * hl * f["kd"], PIP_DEPTH * hl * f["kp"]
        rho, rm, rp, rd = max(PALMAR * dd - 2.5, 3.0), PALMAR * KNUCKLE_THICKNESS * hl, PALMAR * pd, PALMAR * dd
        best, arg = np.full(shape, np.inf), np.zeros(shape + (2,))
        for yi, yaw in enumerate(np.radians(YAW)):
            mcp = W + (f["x"] * hl * math.cos(yaw) + f["z"] * hb * math.sin(yaw)) * D[:, None] + PALMAR * KNUCKLE_THICKNESS * hl * N[:, None]
            for ri, r in enumerate(reaches):
                bar = bar_outline(r)
                for p in PAD:
                    c = np.array([r - BAR_R, BAR_TOP - BAR_R]) + BAR_R * nn
                    c[TIP_DEG > 80.0] = [r, min(BAR_TOP - BAR_R, DECK + p + 1.0)]
                    dip = c + rho * nn - (ld - p) * u
                    v = dip[None, None] - mcp[:, :, None]
                    dist = np.hypot(v[..., 0], v[..., 1])
                    ok = (dist < lp + lm) & (dist > abs(lp - lm)) & ((dip + ld * u)[:, 1] > DECK - 0.5) & wrist_ok[:, :, None]
                    if not ok.any():
                        continue
                    a = (lp ** 2 - lm ** 2 + dist ** 2) / (2 * dist)
                    e = v / dist[..., None]
                    pip = mcp[:, :, None] + a[..., None] * e + np.sqrt(np.maximum(0, lp ** 2 - a ** 2))[..., None] * np.stack([-e[..., 1], e[..., 0]], -1)
                    a1 = np.degrees(np.arctan2(pip[..., 1] - mcp[:, :, None, 1], pip[..., 0] - mcp[:, :, None, 0]))
                    a2 = np.degrees(np.arctan2(dip[None, None, :, 1] - pip[..., 1], dip[None, None, :, 0] - pip[..., 0]))
                    ang = np.stack([wrap(THETA[:, None, None] - a1), wrap(a1 - a2), wrap(a2 + TIP_DEG)], -1)
                    for q, key in enumerate(("mcp", "pip", "dip")):
                        ok &= (ang[..., q] >= LIMITS[key][0]) & (ang[..., q] <= LIMITS[key][1])
                    I = np.argwhere(ok)
                    if not len(I):
                        continue
                    m, pi, di = mcp[I[:, 0], I[:, 1]], pip[I[:, 0], I[:, 1], I[:, 2]], dip[I[:, 2]]
                    hit = np.maximum.reduce([penetration(bar, pi, di, rp, rd), penetration(bar, m, pi, rm, rp),
                                             penetration(top, m, pi, rm, rp), penetration(top, pi, di, rp, rd)])
                    I = I[hit <= SQUASH]
                    A = ang[I[:, 0], I[:, 1], I[:, 2]]
                    cost = ((A[:, 0] - 40) / 45) ** 2 + ((A[:, 1] - 60) / 45) ** 2 + ((A[:, 2] - 20) / 40) ** 2
                    for (ti, xi, k), co in zip(I, cost):
                        if co < best[ri, ti, xi, yi]:
                            best[ri, ti, xi, yi] = co
                            arg[ri, ti, xi, yi] = (TIP_DEG[k], p)
        total += best
        pick[name] = arg
    total += np.nan_to_num(((wrist - 30.0) / 35.0) ** 2, nan=np.inf)[None, :, :, None]
    return total, pick, wrist


def finger_joints(hl, hb, name, w, d, n, r, tip_deg, p, yaw):
    f, de, y = FINGERS[name], math.radians(tip_deg), math.radians(yaw)
    lp, lm, ld = f["seg"][0] * hl, f["seg"][1] * hl, (f["seg"][2] + TIP) * hl
    mcp = w + (f["x"] * hl * math.cos(y) + f["z"] * hb * math.sin(y)) * d + PALMAR * KNUCKLE_THICKNESS * hl * n
    nn, u = np.array([math.sin(de), math.cos(de)]), np.array([math.cos(de), -math.sin(de)])
    c = np.array([r, min(BAR_TOP - BAR_R, DECK + p + 1.0)]) if tip_deg > 80 else np.array([r - BAR_R, BAR_TOP - BAR_R]) + BAR_R * nn
    dip = c + max(PALMAR * DIP_DEPTH * hl * f["kd"] - 2.5, 3.0) * nn - (ld - p) * u
    v = dip - mcp
    dist = float(np.hypot(*v))
    a = (lp ** 2 - lm ** 2 + dist ** 2) / (2 * dist)
    e = v / dist
    pip = mcp + a * e + math.sqrt(max(0.0, lp ** 2 - a ** 2)) * np.array([-e[1], e[0]])
    return dict(mcp=mcp, pip=pip, dip=dip, tip=dip + ld * u)


def palm_frame(hl, hb, theta, xc, yaw, side=1.0):
    """Wrist crease and palm axes in 3D (x toward the thumb, s forward, z up): along the hand, out of the back of the hand, toward the thumb.

    The four fingertips stay centred on the bar, or slid by side * slack toward the thumb, so a turned wrist sits further out.
    """
    w, d, n = seat_palm(hl, math.radians(theta), xc * hl)
    y = math.radians(yaw)
    D = np.array([math.sin(y) * d[0], math.cos(y) * d[0], d[1]])
    N = np.array([math.sin(y) * n[0], math.cos(y) * n[0], n[1]])
    E = np.cross(D, N)
    E *= np.sign(E[0])
    slack = max(0.0, P["crimp_width_mm"] - FOUR_FINGERS * PIP_BREADTH * hl) / 2.0
    a, b = FINGERS["index"], FINGERS["little"]
    x = side * slack + 0.5 * (a["z"] + b["z"]) * hb * math.cos(y) - 0.5 * (a["x"] + b["x"]) * hl * D[0]
    return np.array([x, w[0], w[1]]), D, N, E


def thumb_fit(hl, hb, theta, xc, yaw):
    """Thumb postures whose pad rests on the wing: (sideways deg, downward deg, X of the pad), most relaxed first."""
    x_lo, x_hi = P["thumb_ridge_inner_x_mm"] + 2.0, P["thumb_outer_x_mm"] - 7.0
    a, p = np.meshgrid(np.arange(22.0, 61.0), np.arange(0.0, 56.0), indexing="ij")
    ra, rp = np.radians(a)[..., None], np.radians(p)[..., None]
    length = (THUMB["seg"][0] + THUMB["seg"][1] + 0.55 * THUMB["seg"][2]) * hl * 0.96
    out = []
    for side in (1.0, 0.0):
        w, D, N, E = palm_frame(hl, hb, theta, xc, yaw, side)
        q = w - THUMB["z"] * hb * E + THUMB["x"] * hl * D + 0.08 * hl * N + length * (np.cos(rp) * (np.cos(ra) * D + np.sin(ra) * E) - np.sin(rp) * N)
        face = np.vectorize(thumb_face_s)(q[..., 0])
        ok = (q[..., 0] >= x_lo) & (q[..., 0] <= x_hi) & (q[..., 2] >= 12.0) & (q[..., 2] <= P["thumb_wall_height_mm"]) & (abs(face - 0.0486 * hl - q[..., 1]) < 1.0)
        out += [(float(a[i]), float(p[i]), float(q[i][0]), side) for i in map(tuple, np.argwhere(ok))]
    return sorted(out, key=lambda t: ((t[0] - 45.0) / 10.0) ** 2 + ((t[1] - 33.0) / 14.0) ** 2)


def check_hand(hand) -> dict:
    name, hl, hb = hand
    r0 = recommend(hl)
    reaches = r0 + np.arange(-45.0, 58.6, 1.5)            # contains r0 and r0 +/- 27 exactly
    cost, pick, wrist = solve_hand(hl, hb, reaches)
    i0, iw, il = (int(np.argmin(abs(reaches - v))) for v in (r0, r0 - STROKE, r0 + STROKE))
    best = None
    for j, xc in enumerate(HEEL):
        can = np.isfinite(cost[:, :, j]).any((1, 2))
        lo, hi = i0, i0
        if not can[i0]:
            continue
        while lo > 0 and can[lo - 1]:
            lo -= 1
        while hi < len(reaches) - 1 and can[hi + 1]:
            hi += 1
        spare = min(reaches[iw] - reaches[lo], reaches[hi] - reaches[il])
        if best is None or spare > best["spare"]:
            best = dict(spare=float(spare), heel=j, lo=float(reaches[lo]), hi=float(reaches[hi]))
    j, poses = best["heel"], {}
    for tag, i in (("win", iw), ("start", i0), ("loss", il)):
        c = cost[i, :, j]
        if not np.isfinite(c).any():
            continue
        ti, yi = np.unravel_index(np.argmin(c), c.shape)
        w, d, n = seat_palm(hl, math.radians(THETA[ti]), HEEL[j] * hl)
        poses[tag] = dict(reach=float(reaches[i]), pitch=float(THETA[ti]), yaw=float(YAW[yi]), wrist=round(float(wrist[ti, j]), 0), w=w.tolist(), d=d.tolist(), n=n.tolist(),
                          fingers={k: {q: v.tolist() for q, v in finger_joints(hl, hb, k, w, d, n, reaches[i], *pick[k][i, ti, j, yi], YAW[yi]).items()} for k in FINGERS})
    thumbs = {k: thumb_fit(hl, hb, v["pitch"], float(HEEL[j]), v["yaw"]) for k, v in poses.items()}
    mid = thumbs["start"][0] if thumbs["start"] else None
    hp = P["palm_rear_y_mm"] - r0 - P["crimp_front_local_y_mm"]
    return dict(hand=name, hand_length_mm=hl, half_hand_mm=hl / 2.0, setting=P["size_by_reach"][str(int(r0))], reach_mm=r0,
                holdable_from_mm=best["lo"], holdable_to_mm=best["hi"], stroke_mm=[r0 - STROKE, r0 + STROKE], spare_mm=best["spare"],
                holdable_as_fraction=[round(best["lo"] / hl, 2), round(best["hi"] / hl, 2)], wrist_extension_deg={k: v["wrist"] for k, v in poses.items()},
                finger_gap_at_win_mm=round(finger_gap_at_win(hp), 1), finger_thickness_mm=round(PIP_DEPTH * 1.03 * hl, 1),
                four_finger_width_mm=round(FOUR_FINGERS * PIP_BREADTH * hl, 1), fingertip_depth_mm=round(DIP_DEPTH * 1.03 * hl, 1),
                thumb=dict(reaches_wing=bool(mid), reaches_wing_at={k: bool(v) for k, v in thumbs.items()}, sideways_deg=round(mid[0]) if mid else None, downward_deg=round(mid[1]) if mid else None, x_mm=round(mid[2]) if mid else None),
                poses=poses)


def main():
    with ProcessPoolExecutor(4) as ex:
        rows = list(ex.map(check_hand, HANDS))
    room = P["crimp_front_local_y_mm"] - (P["grip_bay_center_y_mm"] + P["key_lug_offset_mm"] + P["key_lug_y_mm"] / 2.0)
    print(f"Stroke {STROKE:.0f} mm each way at every setting. Fingertip room behind the bar {room:.1f} mm. Bar {P['crimp_width_mm']:.0f} mm wide, {P['crimp_height_mm']:.0f} mm tall.\n")
    print(f"{'hand':24s}{'length':>7s}{'half':>7s}  setting   can hold (heel planted)   stroke used   spare   gap/finger   thumb on wing")
    for r in rows:
        t = r["thumb"]
        print(f"{r['hand']:24s}{r['hand_length_mm']:7d}{r['half_hand_mm']:7.1f}  {r['setting']:>2s} {r['reach_mm']:4.0f}   {r['holdable_from_mm']:5.0f} .. {r['holdable_to_mm']:3.0f} mm         "
              f"{r['stroke_mm'][0]:3.0f} .. {r['stroke_mm'][1]:3.0f}   {r['spare_mm']:+5.1f}   {r['finger_gap_at_win_mm']:4.0f} / {r['finger_thickness_mm']:4.1f}   "
              + (f"yes, {t['sideways_deg']} deg out, X {t['x_mm']} ({'whole stroke' if all(t['reaches_wing_at'].values()) else 'not at ' + ', '.join(k for k, v in t['reaches_wing_at'].items() if not v)})" if t["reaches_wing"] else "NO"))
    adults = [r for r in rows if "Child" not in r["hand"]]
    assert all(r["spare_mm"] >= 0.0 for r in rows), "a hand cannot follow the whole stroke at its setting"
    assert all(r["finger_gap_at_win_mm"] >= 25.0 for r in adults), "finger gap below 25 mm at an adult setting"
    assert all(r["finger_gap_at_win_mm"] > r["finger_thickness_mm"] for r in rows), "finger gap smaller than the finger"
    assert all(r["fingertip_depth_mm"] + 3.0 <= room and r["four_finger_width_mm"] <= P["crimp_width_mm"] for r in rows)
    assert all(r["thumb"]["reaches_wing"] for r in rows), "a thumb cannot reach its wing"
    (ROOT / "hand_fit.json").write_text(json.dumps(dict(stroke_each_way_mm=STROKE, fingertip_room_mm=round(room, 1), hands=[{k: v for k, v in r.items() if k != "poses"} for r in rows]), indent=2), encoding="utf-8")
    print("\nAll hands pass: full stroke, finger gaps, finger room, bar width, thumb wings.")
    return rows


if __name__ == "__main__":
    main()
