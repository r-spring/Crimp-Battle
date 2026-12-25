"""Hand calculations for Crimp Battle v22: reach settings, pull to the wall, print size, and stresses. Run build.py first.

Dimensions come from build.py, the formulas are written out here independently of the CAD. Service load is
1,000 N, about twice the 477 N that male climbers averaged with one hand in a half-crimp test
(Gonzalez-Martin et al. 2025, Appl. Sci. 15:7161); proof load 2,000 N.
PETG limits used: 34 MPa along the layers, 18 MPa across them, 17 MPa for loads repeated every game.
Thick sections count as they are printed: solid walls and top and bottom layers, with the infill inside
adding only its density squared (its stiffness next to solid plastic).
"""
import json
import math
from pathlib import Path

import numpy as np
from manifold3d import CrossSection

from build import P, REACH_KEY_SPEC, build_grip, build_sled, fillet_pts, thumb_brace_line, thumb_wall_line

XY, Z, XY_REPEAT = 34.0, 18.0, 17.0
F = 1000.0
hy = P["frame_length_mm"] / 2.0


def cut(solid, y):
    """CAD cross-section at a given Y, in (x, z)."""
    return solid.translate([0.0, -float(y), 0.0]).rotate([-90.0, 0.0, 0.0]).slice(0.0)


def props(cs):
    """Area, first and second moment about z = 0, lowest and highest z."""
    area = first = second = 0.0
    zs = []
    for q in cs.to_polygons():
        (x, z), (x1, z1) = q.T, np.roll(q, -1, axis=0).T
        cr = x * z1 - x1 * z
        area += cr.sum() / 2.0
        first += ((z + z1) * cr).sum() / 6.0
        second += ((z * z + z * z1 + z1 * z1) * cr).sum() / 12.0
        zs += [z.min(), z.max()]
    return area, first, second, min(zs, default=0.0), max(zs, default=0.0)


WALL, SHELL = 0.407, 1.0        # mm per printed wall (0.45 mm lines, 0.2 mm layers); five solid top and bottom layers


def printed(cs, part, turn=0.0):
    """Area, centroid height, second moment and height range of a cross-section as printed. turn=90 bends it sideways."""
    walls, infill = P["print_walls_infill"][part]
    core = cs
    for d in np.linspace(-WALL * walls, WALL * walls, 13):
        core = core ^ cs.translate([float(d), 0.0])
    for d in np.linspace(-SHELL, SHELL, 7):
        core = core ^ cs.translate([0.0, float(d)])
    full, inside = props(cs.rotate(turn)), props(core.rotate(turn))
    area, first, second = (a - (1.0 - infill ** 2) * b for a, b in zip(full[:3], inside[:3]))
    return area, first / area, second - first ** 2 / area, full[3], full[4]


def solid_share(t, part):
    """Bending strength of a printed plate t mm thick, as a share of the same plate printed solid."""
    walls, infill = P["print_walls_infill"][part]
    return 1.0 - max(0.0, 1.0 - 2.0 * WALL * walls / t) ** 3 * (1.0 - infill ** 2)


print("=== 1. SIZE AND BOLT STACK ===")
half_y = hy + P["tongue_len_mm"]
print(f"  Frame half {P['frame_overall_width_mm']:.0f} x {half_y:.0f} x {P['frame_max_height_mm']:.0f} mm on a 256 mm bed: "
      f"{0.5 * (256 - P['frame_overall_width_mm']):.0f} mm spare left/right, {0.5 * (256 - half_y):.0f} mm front/back. Assembled {P['frame_overall_width_mm']:.0f} x {2 * hy:.0f} mm")
past = P["bolt_length_mm"] - P["washer_t_mm"] - P["bolt_head_seat_y_mm"] - P["nut_wall_y_mm"] - P["washer_t_mm"] - P["nut_t_mm"]
print(f"  M5 x {P['bolt_length_mm']:.0f}: {past:.1f} mm of thread past the nut")
assert past >= 2.0 and half_y <= 246.0

print("\n=== 2. REACH SETTINGS AND PULL TO THE WALL ===")
share, pull = {}, {}
for r, sp in REACH_KEY_SPEC.items():
    hand = dict(zip(P["size_names"], P["longest_hand_mm"]))[sp["size"]]
    share[sp["size"]] = r / hand
    grip_y = sp["pocket_y"] - (P["grip_bay_center_y_mm"] + sp["offset"])            # key lug sits in the pocket
    reach = hy - (grip_y + P["crimp_front_local_y_mm"])                              # rear edge of palm block to pulling face
    travel = pull[sp["size"]] = hy - P["palm_depth_mm"] - (grip_y + P["grip_nose_y_mm"])     # nose of the grip to the palm wall
    gap = reach - travel - P["crimp_depth_mm"] - P["palm_depth_mm"]                  # bar back to palm wall when it is pulled in
    engaged = P["sled_length_mm"] / 2.0 - travel                                     # sled left in the loser's half
    middle = grip_y + P["grip_tail_y_mm"]                                            # rear end of the grip to the centre line
    assert abs(reach - r) < 1e-9 and abs(travel - P["win_travel_by_reach_mm"][str(r)]) < 1e-3 and abs(gap - 17.0) < 1e-9 and engaged >= 15.0 and middle >= 0.0
    print(f"  {sp['size']:>2s} {r:3d}, hands up to {hand:.0f} mm: bar {reach:.0f} -> {reach - travel:.0f} mm at the wall, pull {travel:.1f} mm | "
          f"bar to palm wall {gap:.0f} mm | grip to centre line {middle:.0f} mm | {engaged:.0f} mm of sled still in the other half")
print("  Reach is " + ", ".join(f"{100 * v:.0f} % ({n})" for n, v in share.items()) + " of the longest hand of each size")
assert max(share.values()) - min(share.values()) < 0.015, "the sizes do not grow in step with the hands"
assert min(P["hold_positions_mm"]) + P["grip_tail_y_mm"] == 0.0, "two XL grips do not touch on the centre line"
room = P["crimp_front_local_y_mm"] - (P["grip_bay_center_y_mm"] + P["key_lug_offset_mm"] + P["key_lug_y_mm"] / 2.0)
print(f"  Two XL grips touch in the middle; fingertip room behind the bar at least {room:.1f} mm; whole battle {2 * pull['S']:.0f} mm (S / S) to {2 * pull['XL']:.0f} mm (XL / XL)")
assert room >= 18.0

print("\n=== 3. STRESSES AT 1,000 N (2,000 N PROOF) ===")
# Bolted seam. Both players push their own half toward the middle, so on the table the rail ends are only pressed together.
# The palm lies on the 45-deg slope and pushes the frame down as well as in; a tenth of its force is enough to keep the
# ends of the frame down, and the bolts then carry no more than their preload.
# Held in the hands instead, the halves try to fold upward: the rail ends bear on each other near the top and the bolts
# hold them together below. Where that pressure sits (Z 16.5) and the peak stresses in the rail at the hidden bolts come
# from a separate finite-element run of one rail end with the walls and infill it is printed with: mean of the worst
# 8 mm3 at 1,000 N. In the air it is the pull between the layers that counts, when pulled apart the rail beside the washers.
# The same model gives the wall beside the nut while the bolt is tightened: a nyloc nut turns stiffly, and the slot has to
# hold it. ISO 2320 allows at most 0.8 N.m for a new M5 nut with a nylon ring (half of the 1.6 N.m of an all-metal nut).
RAIL_HELD, RAIL_PULLED, Z_PRESS = 14.1, 17.4, 16.5
NUT_SLOT_PER_NM, NUT_DRAG_NM = 11.5, 0.8                                            # MPa across the layers for every N.m on the nut
A_s = 14.2                                                                          # M5 tensile stress area
chk = json.loads((Path(__file__).resolve().parents[1] / "checks.json").read_text())
A_pad, A_nose, A_washer = chk["seam"]["seam_pad_contact_area_mm2"], chk["slide"]["lands_on_palm_wall"]["XL"]["contact_area_mm2"], chk["seam"]["washer_rests_on_mm2"]
z_palm, y_palm = 0.5 * (P["palm_rear_top_z_mm"] + P["frame_max_height_mm"]), hy - P["palm_depth_mm"] / 2.0      # middle of the slope
z_seat = P["bolt_z_mm"] + P["nut_wall_y_mm"] * math.sin(math.radians(P["bolt_tilt_deg"]))                       # the bolt sits highest at the nut
down = (z_palm - (P["guide_top_z_mm"] - 2.0)) / y_palm
held = F / 2.0 * (z_palm - Z_PRESS) / (Z_PRESS - z_seat)
print(f"  Seam in play: {F / A_pad:.1f} MPa compression on {A_pad:.0f} mm2 of rail ends. On the table {100 * down:.0f} % of the palm force pushing down keeps the bolts unloaded")
for label, per_bolt, peak_mpa, lim in (("halves pulled straight apart", F / 2, RAIL_PULLED, XY), ("game held in the air, palms on the middle of the slope", held, RAIL_HELD, Z)):
    print(f"  Seam, {label}: {per_bolt:.0f} N per bolt -> steel {per_bolt / A_s:.0f} MPa, PETG under the washers {per_bolt / A_washer:.1f} MPa, rail {peak_mpa:.0f} MPa (limit {lim:.0f}, reached at {F * lim / peak_mpa:.0f} N)")
    assert per_bolt / A_washer < XY and F * lim / peak_mpa > 2.5 * 477.0
print(f"  Nut slot, stiffest M5 nyloc nut allowed by ISO 2320 ({NUT_DRAG_NM:.1f} N.m): {NUT_SLOT_PER_NM * NUT_DRAG_NM:.1f} MPa across the layers beside the nut (limit {Z:.0f}, reached at {Z / NUT_SLOT_PER_NM:.1f} N.m)")
assert NUT_SLOT_PER_NM * NUT_DRAG_NM * 1.5 < Z
for tq in (0.7, 1.5):
    pre = tq * 1000.0 / (0.2 * P["bolt_nominal_d_mm"])
    print(f"  Tightening to {tq:.1f} N.m: about {pre:.0f} N preload, {pre / A_washer:.0f} MPa under the washers, {tq * 1000 / 70:.0f} N at the end of the 70 mm arm")
    assert pre / A_washer < XY

rows = []                                                                            # (what, MPa at 1 kN, limit)
rows.append(("Nose of the grip on the rear wall", F / A_nose, XY_REPEAT))
# Sled: wall between each lock pocket and the sled end, pushed outward by the key lug 2.6 mm above the pocket floor
for name, y, b in (("C pocket", P["pocket_c_y_mm"], 26.0), ("O pocket", P["pocket_o_y_mm"], 23.6)):
    t = P["sled_length_mm"] / 2.0 - (y + P["pocket_width_y_mm"] / 2.0)
    rows.append((f"Sled wall, {name} ({t:.0f} mm thick)", 6 * F * 2.6 / (b * t ** 2) / solid_share(t, "sled"), Z))
# Sled cross-section through the lock pockets, weakest where the C and O pockets lie side by side for 3 mm: the pull runs
# along the lug height, above the centroid
sled = build_sled()


def sled_body(y):
    A, zc, I, z0, z1 = printed(cut(sled, y), "sled")
    e = 0.5 * (P["sled_pocket_floor_z_mm"] + P["sled_track_top_z_mm"]) - zc
    return F / A + F * abs(e) * max(z1 - zc, zc - z0) / I


rows.append(("Sled body across the lock pockets", max(sled_body(y) for y in np.arange(P["pocket_c_y_mm"] - 5.0, P["pocket_o_y_mm"] + 5.1, 1.5)), XY))
# Lock key: shear through the smaller pair of lugs; grip wall behind the key
rows.append(("Lock key lug, shear", F / (22.0 * P["key_lug_y_mm"]), XY_REPEAT))
wall = P["grip_bay_center_y_mm"] - P["grip_bay_width_y_mm"] / 2.0 - P["grip_tail_y_mm"]
height = P["grip_deck_top_z_mm"] - P["grip_bottom_z_mm"] - P["grip_tail_chamfer_mm"]
rows.append((f"Grip wall behind the key ({wall:.0f} mm)", 6 * (F * 0.5 * 13.8 / 8.0) / (height * wall ** 2) / solid_share(wall, "grip"), XY_REPEAT))
# Crimp bar: fingertips press at mid-height; worst case everything on the top edge
S_bar = 82.0 * P["crimp_depth_mm"] ** 2 / 6.0 * solid_share(P["crimp_depth_mm"], "grip")
rows += [("Crimp bar root, load at mid-height", F * P["crimp_height_mm"] / 2.0 / S_bar, Z),
         ("Crimp bar root, load at the top edge", F * (P["crimp_height_mm"] - P["crimp_top_radius_mm"]) / S_bar, Z)]
# Grip tilt: the fingers pull 32 mm up, the key holds it at 20.5 mm, so the front of the grip presses down on the sled
# and the dovetails hold the tail down. Eight 45-deg hooks, load growing toward the tail; the outer webs are hooked on one
# side only and also bend (friction 0.2). The body is weakest beside the key bay.
grip = build_grip()
A, zc, I, z0, z1 = printed(cut(grip, P["grip_bay_center_y_mm"]), "grip")
M = F * (P["crimp_top_z_mm"] - P["crimp_height_mm"] / 2.0 - 20.5)
for r, sp in REACH_KEY_SPEC.items():
    pivot = P["sled_length_mm"] / 2.0 - sp["hp"]
    assert pivot <= P["grip_groove_end_y_mm"] - 1.0
    Le = pivot - P["grip_tail_y_mm"]
    q0 = 3.0 * M / Le ** 2
    x = np.linspace(max(0.0, pivot - (P["grip_bay_center_y_mm"] + P["grip_bay_width_y_mm"] / 2.0)), Le, 400)
    M_bay = float(np.trapezoid(q0 * x / Le * (x - x[0]), x))
    rows += [(f"Grip dovetails, {sp['size']} ({Le:.0f} mm on the sled)", q0 / 8.0 * ((0.8 / 1.2) * 4.4 / (3.6 ** 2 / 6.0) + 1.0 / 3.6), Z),
             (f"Grip body beside the key, {sp['size']}", F / A + M_bay * max(z1 - zc, zc - z0) / I, XY)]
for what, s, lim in rows:
    print(f"  {what:40s} {s:5.1f} MPa at 1 kN, {2 * s:5.1f} at 2 kN (limit {lim:.0f})")
    assert 2 * s < lim

# The slide lands on the wall. When one player's fingers slip, the other hand pulls the slide home at finger speed. The
# winner's grip stops on the wall, the winner's lock key stops the sled, and the loser's key stops the other grip on it.
# Each key first crosses its play, so the two knocks come one after the other. Solved in small time steps.
SPEED = 3.0                                                                          # m/s: finger joints peak near 1,100 to 1,400 deg/s, which adds up to 2.7 m/s at the bar
M_SLED, M_GRIP = 0.086, 0.065                                                        # kg as printed: the sled; one grip with its key
STIFF, PLAY = 5.0e6, 1.2e-3                                                          # N/m through lug, pocket and grip body (estimate); m of play at one key


def knock(late):
    """Highest force in the winner's key. late: how much of its play the loser's key still has to cross, in m."""
    xs, xg, vs, vg, dt, top = 0.0, 0.0, SPEED, SPEED, 2e-7, 0.0
    for _ in range(int(2.5e-3 / dt)):
        f1, f2 = STIFF * max(0.0, xs - PLAY), STIFF * max(0.0, xg - xs - late)
        vs, vg = vs + dt * (f2 - f1) / M_SLED, vg - dt * f2 / M_GRIP
        xs, xg, top = xs + dt * vs, xg + dt * vg, max(top, f1)
    return top


slam = max(knock(q * PLAY) for q in (0.0, 0.25, 0.5, 0.75, 1.0))
slam_mpa = slam / (22.0 * P["key_lug_y_mm"])
print(f"  Slide landing on the wall at {SPEED:.0f} m/s: about {slam / 1000:.1f} kN through the winner's lock key, {slam_mpa:.1f} MPa in its lugs (limit {XY_REPEAT:.0f}). Estimate")
assert slam_mpa < XY_REPEAT

# Thumb wing: the curved wall and the brace meet at the tip and are both fixed in the rail, so they carry a load together.
# Solved as a frame of short straight beams in three dimensions (every joint can shift and turn along all three axes).
t, height = P["thumb_wall_thickness_mm"], P["thumb_wall_height_mm"]
bar = CrossSection([fillet_pts([(-t / 2, 0.0), (t / 2, 0.0), (t / 2, height), (-t / 2, height)], [0.0, 0.0, P["thumb_wall_edge_radius_mm"], P["thumb_wall_edge_radius_mm"]])])
A, zc, I_up, z0, z1 = printed(bar, "frame")                                          # bending up and down
_, xc, I_side, x0, x1 = printed(bar, "frame", 90.0)                                  # bending in plan
twist = height * t ** 3 * (1.0 / 3.0 - 0.21 * t / height) * (I_up + I_side) / (t * height ** 3 / 12.0 + height * t ** 3 / 12.0)
side, up = max(x1 - xc, xc - x0), max(z1 - zc, zc - z0)
rail = P["frame_main_width_mm"] / 2.0
wall_line, brace_line = (q[np.searchsorted(q[:, 0], rail) - 1:] for q in (thumb_wall_line(56), thumb_brace_line(40)))
nodes = np.concatenate([wall_line, brace_line[:-1]])                                 # the brace ends at the wall's tip
tip = len(wall_line) - 1
pieces = [(i, i + 1) for i in range(tip)] + [(i, i + 1) for i in range(tip + 1, len(nodes) - 1)] + [(len(nodes) - 1, tip)]
freed = np.setdiff1d(np.arange(6 * len(nodes)), [6 * i + k for i in (0, tip + 1) for k in range(6)])


def beam(i, j):
    """Stiffness of one straight piece (Young's modulus 1), its turn from the drawing's axes, and its length."""
    d = np.append(nodes[j] - nodes[i], 0.0)
    L = np.linalg.norm(d)
    turn = np.kron(np.eye(4), [d / L, np.cross([0.0, 0.0, 1.0], d / L), [0.0, 0.0, 1.0]])
    k = np.zeros((12, 12))
    for a, b, stiff in ((0, 6, A / L), (3, 9, twist / 2.7 / L)):
        k[np.ix_((a, b), (a, b))] = stiff * np.array([[1, -1], [-1, 1]])
    for (a, b, c, e), I, w in (((1, 5, 7, 11), I_side, 1.0), ((2, 4, 8, 10), I_up, -1.0)):
        k[np.ix_((a, b, c, e), (a, b, c, e))] = I / L ** 3 * np.array([[12, 6 * w * L, -12, 6 * w * L], [6 * w * L, 4 * L * L, -6 * w * L, 2 * L * L],
                                                                     [-12, -6 * w * L, 12, -6 * w * L], [6 * w * L, 2 * L * L, -6 * w * L, 4 * L * L]])
    return k, turn


beams = [beam(i, j) for i, j in pieces]
K = np.zeros((6 * len(nodes),) * 2)
for (i, j), (k, turn) in zip(pieces, beams):
    at = np.r_[6 * i:6 * i + 6, 6 * j:6 * j + 6]
    K[np.ix_(at, at)] += turn.T @ k @ turn


def peak(node, force):
    """Highest stress anywhere in the wing under one force."""
    load, shift = np.zeros(6 * len(nodes)), np.zeros(6 * len(nodes))
    load[6 * node:6 * node + 3] = force
    shift[freed] = np.linalg.solve(K[np.ix_(freed, freed)], load[freed])
    held = K @ shift - load
    assert np.allclose(held.reshape(-1, 6).sum(0)[:3], -np.array(force, float), atol=1e-6)      # the rail carries exactly the load
    ends = np.concatenate([(k @ turn @ shift[np.r_[6 * i:6 * i + 6, 6 * j:6 * j + 6]]).reshape(2, 6) for (i, j), (k, turn) in zip(pieces, beams)])
    return float((abs(ends[:, 0]) / A + abs(ends[:, 5]) * side / I_side + abs(ends[:, 4]) * up / I_up).max())


worst = 0.0                                                                          # thumb pad anywhere along the wall, pushing square to it
for i in np.where((wall_line[:, 0] > rail + 4.0) & (np.arange(len(wall_line)) < tip))[0]:
    dx, dy = wall_line[i + 1] - wall_line[i - 1]
    worst = max(worst, peak(i, 200.0 * np.array([dy, -dx, 0.0]) / math.hypot(dx, dy)))
lean = peak(tip, [0.0, 0.0, -300.0])                                                 # wing held clear of the table, 300 N pushing its tip down
print(f"  Thumb wing, 200 N thumb push {worst:.1f} MPa; 300 N leaning on the tip with no table under it {lean:.1f} MPa (limits {XY_REPEAT:.0f} / {XY:.0f})")
assert worst < XY_REPEAT and lean < XY
table = [("Rail ends pressed together at the seam, in play", F / A_pad, XY)]
table += [r for r in rows if not r[0].split(" (")[0].endswith((", XL", ", L", ", M"))]           # S is the worst case for the grip
out = dict(service_load_n=F, rows=[dict(what=w.split(" (")[0], mpa=round(v, 3), limit_mpa=l) for w, v, l in table],
           single_cases=[dict(what="Lock key lug, grip slammed into the rear wall at 3 m/s", mpa=round(slam_mpa, 3), limit_mpa=XY_REPEAT),
                         dict(what="Thumb wing, 200 N thumb push", mpa=round(float(worst), 3), limit_mpa=XY_REPEAT),
                         dict(what="Thumb wing tip, 300 N leaned on it off the table", mpa=round(float(lean), 3), limit_mpa=XY),
                         dict(what="Rail at the hidden bolts, halves pulled apart with 1,000 N", mpa=RAIL_PULLED, limit_mpa=XY),
                         dict(what="Rail at the hidden bolts, 1,000 N with the game held in the air", mpa=RAIL_HELD, limit_mpa=Z),
                         dict(what="Nut slot, stiffest nyloc nut while tightening", mpa=round(NUT_SLOT_PER_NM * NUT_DRAG_NM, 3), limit_mpa=Z)])
(Path(__file__).resolve().parents[1] / "strength.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print("\nAll v22 calculations pass. These are calculations: no physical load test has been run.")
