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

from build import P, REACH_KEY_SPEC, box, build_full_frame_body, build_grip, build_sled, thumb_face_s, thumb_wall_mid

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
for r, sp in REACH_KEY_SPEC.items():
    grip_y = sp["pocket_y"] - (P["grip_bay_center_y_mm"] + sp["offset"])            # key lug sits in the pocket
    reach = hy - (grip_y + P["crimp_front_local_y_mm"])                              # rear edge of palm block to pulling face
    gap = reach - travel - P["crimp_depth_mm"] - P["palm_depth_mm"]                  # bar back to palm wall when it is pulled in
    nose = P["palm_front_y_mm"] - (grip_y + P["grip_nose_y_mm"]) - travel            # grip body to palm wall
    engaged = P["sled_length_mm"] / 2.0 - travel                                     # sled left in the loser's half
    assert abs(reach - r) < 1e-9 and gap >= 18.0 - 1e-9 and nose >= 16.0 - 1e-9 and engaged >= 35.0
    print(f"  {sp['size']:>2s} {r:3d}: hand {2 * r - 10:3.0f}-{2 * r + 10:.0f} mm | bar {reach:.0f} -> win {reach - travel:.0f}, loss {reach + travel:.0f} | "
          f"finger gap at win {gap:.0f} mm | grip body to palm wall {nose:.0f} mm")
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
# Sled cross-section at a lock pocket: pull runs along the lug height, above the centroid
sled = build_sled()
for name, y in (("C", P["pocket_c_y_mm"]), ("O", P["pocket_o_y_mm"])):
    A, zc, I, z0, z1 = printed(cut(sled, y), "sled")
    e = 0.5 * (P["sled_pocket_floor_z_mm"] + P["sled_track_top_z_mm"]) - zc
    rows.append((f"Sled body at the {name} pocket", F / A + F * abs(e) * max(z1 - zc, zc - z0) / I, XY))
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

# Thumb wing: 200 N at the largest hand's thumb pad, square to the face. Worst CAD section along the wall, trying cuts
# square to it and cuts turned toward the rail.
t = P["thumb_wall_thickness_mm"]
x_pad = 98.0
k = (thumb_face_s(x_pad + 0.1) - thumb_face_s(x_pad - 0.1)) / 0.2
load = np.array([x_pad, hy - thumb_face_s(x_pad)])
push = 200.0 * np.array([k, -1.0]) / math.hypot(k, 1.0) * np.array([-1.0, 1.0])
corner = build_full_frame_body() ^ box(40.0, 130.0, 30.0, 160.0, -1.0, 45.0)
worst = 0.0
for xm in np.arange(63.0, 85.0, 1.0):
    a, b = (np.array([x, thumb_wall_mid(x)[1]]) for x in (xm - 1.0, xm + 1.0))
    mid, lever = 0.5 * (a + b), load - 0.5 * (a + b)
    moment = abs(lever[0] * push[1] - lever[1] * push[0])
    for turn in (0.0, 15.0, 30.0, 45.0):
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) + turn
        cs = cut(corner.translate([-float(mid[0]), -float(mid[1]), 0.0]).rotate([0.0, 0.0, 90.0 - ang]), 0.0)
        wing = [q for q in cs.decompose() if not (q ^ CrossSection.square([0.4, 0.4], True).translate([0.0, 10.0])).is_empty()]
        if wing and wing[0].bounds()[2] - wing[0].bounds()[0] <= 34.0:                # wider cuts have run into the rail itself
            _, c, I, lo, hi = printed(wing[0], "frame", 90.0)
            worst = max(worst, moment * max(hi - c, c - lo) / I)
lean = 0.0                                                                           # wing held clear of the table, 300 N pushing its tip down
for x, height in ((64.0, P["guide_top_z_mm"]), (73.0, P["thumb_wall_height_mm"])):
    _, c, I, lo, hi = printed(CrossSection([[(0.0, 0.0), (t, 0.0), (t, height), (0.0, height)]]), "frame")
    lean = max(lean, 300.0 * (P["thumb_outer_x_mm"] - 7.0 - x) * max(hi - c, c - lo) / I)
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
