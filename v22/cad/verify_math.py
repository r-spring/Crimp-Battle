"""Hand calculations for Crimp Battle v22: reach settings, win stop, print size, and stresses.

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


print("=== 1. SIZE AND SCREW STACK ===")
half_y = hy + P["tongue_len_mm"]
print(f"  Frame half {P['frame_overall_width_mm']:.0f} x {half_y:.0f} x {P['frame_max_height_mm']:.0f} mm on a 256 mm bed: "
      f"{0.5 * (256 - P['frame_overall_width_mm']):.0f} mm spare left/right, {0.5 * (256 - half_y):.0f} mm front/back. Assembled {P['frame_overall_width_mm']:.0f} x {2 * hy:.0f} mm")
past = P["bolt_length_mm"] - P["washer_t_mm"] - P["bolt_head_seat_y_mm"] - P["nut_wall_y_mm"] - P["washer_t_mm"] - P["nut_t_mm"]
print(f"  M6 x {P['bolt_length_mm']:.0f}: {past:.1f} mm of thread past the nut")
assert past >= 2.0 and half_y <= 246.0

print("\n=== 2. REACH SETTINGS AND WIN STOP ===")
stop_y = P["sled_stop_y_mm"]
travel = stop_y - P["sled_length_mm"] / 2.0
assert abs(travel - P["win_travel_mm"]) < 1e-9
share = {}
for r, sp in REACH_KEY_SPEC.items():
    hand = dict(zip(P["size_names"], P["longest_hand_mm"]))[sp["size"]]
    share[sp["size"]] = r / hand
    grip_y = sp["pocket_y"] - (P["grip_bay_center_y_mm"] + sp["offset"])            # key lug sits in the pocket
    reach = hy - (grip_y + P["crimp_front_local_y_mm"])                              # rear edge of palm block to pulling face
    gap = reach - travel - P["crimp_depth_mm"] - P["palm_depth_mm"]                  # bar back to palm wall when it is pulled in
    nose = P["palm_front_y_mm"] - (grip_y + P["grip_nose_y_mm"]) - travel            # grip body to palm wall
    engaged = P["sled_length_mm"] / 2.0 - travel                                     # sled left in the loser's half
    least = {"S": 15.0, "M": 20.0}.get(sp["size"], 25.0)                             # ISO 13854 asks 25 mm for fingers; S and M stay below it
    assert abs(reach - r) < 1e-9 and gap >= least and nose >= 14.0 and engaged >= 35.0
    print(f"  {sp['size']:>2s} {r:3d}, hands up to {hand:.0f} mm: bar {reach:.0f} -> win {reach - travel:.0f}, loss {reach + travel:.0f} | "
          f"finger gap at win {gap:.0f} mm | grip body to palm wall {nose:.0f} mm")
print("  Reach is " + ", ".join(f"{100 * v:.0f} % ({n})" for n, v in share.items()) + " of the longest hand of each size")
assert max(share.values()) - min(share.values()) < 0.015, "the sizes do not grow in step with the hands"
print(f"  Pull to win {travel:.0f} mm at every setting ({2 * travel:.0f} mm end to end); {engaged:.0f} mm of sled still in the loser's half at the stop")
tails = 2.0 * (min(P["hold_positions_mm"]) + P["grip_tail_y_mm"])
room = P["crimp_front_local_y_mm"] - (P["grip_bay_center_y_mm"] + P["key_lug_offset_mm"] + P["key_lug_y_mm"] / 2.0)
print(f"  Grips clear each other by {tails:.0f} mm at XL / XL; fingertip room behind the bar at least {room:.1f} mm")
assert tails >= 1.5 and room >= 18.0

print("\n=== 3. STRESSES AT 1,000 N (2,000 N PROOF) ===")
# Bolted seam. In play both players push their own half toward the centre, so the seam is compressed and the screws
# carry only their preload. They are loaded only by pulling the halves apart, or by prying the palm crests (Z 40)
# apart in the hands: pads pivot at Z 20, screws at Z 10, so T_total * 10 = F * 20.
A_s = 20.1                                                                          # M6 tensile stress area
A_washer = math.pi / 4 * (P["washer_od_mm"] ** 2 - P["bolt_clear_d_mm"] ** 2)
A_shear = math.pi * P["washer_od_mm"] * P["nut_wall_y_mm"]
chk = Path(__file__).resolve().parents[1] / "checks.json"
A_pad = json.loads(chk.read_text())["seam"]["seam_pad_contact_area_mm2"] if chk.exists() else 1584.0
print(f"  Seam in play: {F / A_pad:.2f} MPa compression on {A_pad:.0f} mm2 of boss pads")
for label, per_screw in (("straight pull-apart", F / 2), ("hand-held crest pry", F)):
    print(f"  Seam, {label}: {per_screw:.0f} N per screw -> steel {per_screw / A_s:.0f} MPa, PETG under washers {per_screw / A_washer:.1f} MPa, wall shear {per_screw / A_shear:.1f} MPa")
T_limit = XY * A_washer
print(f"  Plastic-limited screw load {T_limit:.0f} N each ({2 * T_limit / 1000:.1f} kN straight pull-apart, {T_limit / 1000:.1f} kN crest pry)")
for tq in (0.7, 1.5):
    pre = tq * 1000.0 / (0.2 * P["bolt_nominal_d_mm"])
    print(f"  Tightening to {tq:.1f} N.m: about {pre:.0f} N preload, {pre / A_washer:.0f} MPa under the washers, {tq * 1000 / 80:.0f} N at the end of the 80 mm arm")
assert 2 * F / A_washer < XY and 1.5e3 / (0.2 * P["bolt_nominal_d_mm"]) < T_limit

rows = []                                                                            # (what, MPa at 1 kN, limit)
# Win stop: sled end bears on the bar, the bar bends off the channel floor
h = P["sled_stop_top_z_mm"] - P["floor_thickness_mm"]
bear = P["channel_lower_width_mm"] - 10.0
contact_z = 0.5 * (P["sled_bottom_z_mm"] + P["sled_stop_top_z_mm"]) - P["floor_thickness_mm"]
rows += [("Win stop, bearing", F / (77.6 * (P["sled_stop_top_z_mm"] - P["sled_bottom_z_mm"])), Z),
         ("Win stop, root bending", 6 * F * contact_z / (P["channel_lower_width_mm"] * P["sled_stop_length_mm"] ** 2) / solid_share(P["sled_stop_length_mm"], "frame"), Z)]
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
rows.append((f"Grip wall behind the key ({wall:.0f} mm)", 6 * (F * 0.5 * 13.8 / 8.0) / (12.4 * wall ** 2) / solid_share(wall, "grip"), XY_REPEAT))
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
    pivot = min(P["sled_length_mm"] / 2.0 - sp["hp"], P["grip_nose_y_mm"])
    Le = pivot - P["grip_tail_y_mm"]
    q0 = 3.0 * M / Le ** 2
    x = np.linspace(max(0.0, pivot - (P["grip_bay_center_y_mm"] + P["grip_bay_width_y_mm"] / 2.0)), Le, 400)
    M_bay = float(np.trapezoid(q0 * x / Le * (x - x[0]), x))
    rows += [(f"Grip dovetails, {sp['size']} ({Le:.0f} mm on the sled)", q0 / 8.0 * ((0.8 / 1.2) * 4.4 / (3.6 ** 2 / 6.0) + 1.0 / 3.6), Z),
             (f"Grip body beside the key, {sp['size']}", F / A + M_bay * max(z1 - zc, zc - z0) / I, XY)]
for what, s, lim in rows:
    print(f"  {what:40s} {s:5.1f} MPa at 1 kN, {2 * s:5.1f} at 2 kN (limit {lim:.0f})")
    assert 2 * s < lim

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
for i in np.where((wall_line[:, 0] > 66.0) & (wall_line[:, 0] < 105.0))[0]:
    dx, dy = wall_line[i + 1] - wall_line[i - 1]
    worst = max(worst, peak(i, 200.0 * np.array([dy, -dx, 0.0]) / math.hypot(dx, dy)))
lean = peak(tip, [0.0, 0.0, -300.0])                                                 # wing held clear of the table, 300 N pushing its tip down
print(f"  Thumb wing, 200 N thumb push {worst:.1f} MPa; 300 N leaning on the tip with no table under it {lean:.1f} MPa (limits {XY_REPEAT:.0f} / {XY:.0f})")
assert worst < XY_REPEAT and lean < XY
table = [("Bolted seam pads, in play", F / A_pad, XY), ("Plastic under the washers, halves pulled apart", F / 2 / A_washer, XY),
         ("Plastic under the washers, palm crests pried apart", F / A_washer, XY)]
table += [r for r in rows if not r[0].split(" (")[0].endswith((", XL", ", L", ", M"))]           # S is the worst case for the grip
out = dict(service_load_n=F, rows=[dict(what=w.split(" (")[0], mpa=round(v, 3), limit_mpa=l) for w, v, l in table],
           thumb_wing=[dict(what="Thumb wing, 200 N thumb push", mpa=round(float(worst), 3), limit_mpa=XY_REPEAT),
                       dict(what="Thumb wing tip, 300 N leaned on it off the table", mpa=round(float(lean), 3), limit_mpa=XY)])
(Path(__file__).resolve().parents[1] / "strength.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print("\nAll v22 calculations pass. These are calculations: no physical load test has been run.")
