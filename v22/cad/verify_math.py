"""Analytical stress, kinematics, bolted-seam, thumb-brace, and 256 mm bed-fit verifier for Crimp Battle v22 (bolt-together)."""
import math
import numpy as np

P = dict(
    # Two-piece frame with FULL approved thumb braces & BIG travel!
    frame_length_mm=276.0,         # Y in [-138.0, +138.0] -> Half A 154 mm deep (with 16 mm hooks), Half B 138 mm deep!
    frame_main_width_mm=122.0,     # |X| <= 61.0 -> 14.5 mm solid lower walls!
    frame_overall_width_mm=234.0,  # |X| <= 117.0 with full approved flat upright thumb braces! (11.0 mm L/R margin on 256 bed!)
    frame_max_height_mm=40.0,      # Exact 200 x 0.2 mm layers; palm crest exact 5.0 above 35.0 crimp
    floor_thickness_mm=6.0,        # 30 layers solid unbroken floor
    channel_lower_width_mm=93.0,   # |X| = 46.5
    channel_upper_width_mm=82.6,   # |X| = 41.3
    guide_lip_z0_mm=8.6,           # 45-deg self-supporting lip (46.5, 8.6) -> (41.3, 13.8)
    guide_lip_z1_mm=13.8,
    guide_top_z_mm=20.0,
    palm_pitch_deg=45.0,
    palm_nominal_slope_mm=30.0,    # run = rise = 21.213 -> palm_front_y = 116.787 mm!
    palm_crest_radius_mm=4.0,
    palm_wrist_radius_mm=6.0,
    # Bolted butt seam: 2 x M6 x 30 screws (1 per side), washer + captive nyloc nut, identical halves
    seam_boss_inner_x_mm=47.2,     # 0.70 mm outboard of 46.5 lower channel -> never pinches the sled
    seam_boss_outer_x_mm=94.0,
    seam_boss_y_mm=28.0,
    seam_boss_top_z_mm=20.0,
    bolt_d_mm=6.0, bolt_len_mm=30.0, bolt_x_mm=(70.0,), bolt_z_mm=10.0, bolt_clear_d_mm=6.6,
    bolt_head_seat_y_mm=9.0, washer_od_mm=12.0, washer_t_mm=1.6,
    nut_af_mm=10.0, nut_t_mm=6.0, nut_wall_y_mm=9.0,
    tongue_len_mm=8.0,
    # Beefed-up approved thumb braces (234 mm span, 12 mm wall, 18 mm tall root, 4 mm fillets, square bed bottom)
    thumb_outer_x_mm=117.0,
    thumb_wall_thickness_mm=12.0,  # Y in [126.0, 138.0] (was 10 mm in v18/v19)
    thumb_wall_height_mm=16.0,     # Raised from 14 -> 16 mm to match raised palm/crimp stack!
    thumb_brace_width_mm=12.0,
    thumb_brace_root_height_mm=18.0,
    # Sled (114.0 mm long, 100% CONTINUOUS 45-deg side flanges, ZERO bayonet cutouts!)
    sled_length_mm=114.0,          # Y in [-57.0, +57.0] -> parks 2.787 mm clear of Y=0 seam!
    sled_bottom_z_mm=6.4,
    sled_deck_top_z_mm=12.4,       # 6.0 mm solid unbroken floor
    sled_dovetail_top_z_mm=14.4,
    sled_pocket_floor_z_mm=15.0,
    sled_track_top_z_mm=19.8,
    sled_body_width_mm=81.6,
    sled_flange_outer_x_mm=45.8,
    # Tracks & ONLY 2 staggered lock pockets per half (C & O)
    track_c_x=(2.2, 15.2),         # 26.0 mm total
    track_o_x=(19.0, 30.8),        # 23.6 mm total
    side_rib_x=(30.8, 36.4),       # 11.2 mm unbroken outer side rib!
    pocket_c_y_mm=28.5,            # Center bridge 49 mm! Outboard wall 24.5 mm!
    pocket_o_y_mm=38.5,            # Center bridge 69 mm! Outboard wall 14.5 mm!
    pocket_width_y_mm=8.0,         # 7.4 mm lug + 0.30/face
    # Grip (full-length 45-deg dovetail captive, 1 key bay, 15 mm anti-pinch nose -> BIG TRAVEL!)
    grip_bottom_z_mm=12.6,
    grip_flare_z0_mm=20.2,
    grip_deck_top_z_mm=25.0,
    crimp_top_z_mm=35.0,           # Exact 10.0 mm vertical finger ledge
    crimp_width_mm=88.0,           # |X| <= 44.0 (clears seam bosses X=47.2 by 3.2 mm X & 5.0 mm Z!)
    crimp_depth_mm=12.0,           # local Y in [-6.0, +6.0] (12x88 = 1,056 mm2 solid PETG!)
    stop_nose_length_mm=15.0,      # local Y in [+6.0, +21.0] -> 15 mm anti-pinch gap + BIG 83.6 mm max travel!
    grip_bay_center_y_mm=-28.0,    # bay [-34.5, -21.5] -> 14.0 mm clear of finger face (-6.0)!
    grip_bay_width_y_mm=13.0,
    grip_tail_y_mm=-42.5,          # 8.0 mm solid rear wall (-42.5..-34.5)! Total grip length = 63.5 mm!
    # 4-Way Flat-Printed Solid Lock Key (12.4 mm body, 7.4 mm flush offset lugs)
    key_body_y_mm=12.4,
    key_lug_y_mm=7.4,
    key_lug_offset_mm=2.5,
    key_lug_z_mm=4.6,              # Z 15.4..20.0
    key_body_z_mm=5.0,             # Z 20.0..25.0
    key_c_lug_x=(2.6, 14.8),       # 24.4 mm
    key_o_lug_x=(19.4, 30.4),      # 22.0 mm
    # Approved 90 / 85 / 80 / 75 mm reaches!
    # Finger face = palm_rear_y - reach = 138 - {90,85,80,75} = {48, 53, 58, 63}
    # Since crimp front is local Y = -6.0, hp = {54, 59, 64, 69}!
    hold_positions_mm=[54.0, 59.0, 64.0, 69.0],
    reaches_mm=[90.0, 85.0, 80.0, 75.0],
)

palm_run = P["palm_nominal_slope_mm"] * math.cos(math.radians(P["palm_pitch_deg"]))
palm_front_y = P["frame_length_mm"] / 2.0 - palm_run
boss_out_x = P["seam_boss_outer_x_mm"]
print(f"palm_front_y = {palm_front_y:.3f} mm | park clearance = {palm_front_y - P['sled_length_mm']:.3f} mm (target >= 1.5)")
half_y = P["frame_length_mm"] / 2 + P["tongue_len_mm"]
print(f"Seam boss X = [{P['seam_boss_inner_x_mm']:.1f}, {boss_out_x:.2f}] | screws at X = +/-{P['bolt_x_mm'][0]:.0f} ({2*P['bolt_x_mm'][0]:.0f} mm apart), Z = {P['bolt_z_mm']:.0f}")
print(f"Frame half print size (both identical) = {P['frame_overall_width_mm']:.1f} x {half_y:.1f} x {P['frame_max_height_mm']:.1f} mm -> 256 bed margins: X={0.5*(256-234):.1f} mm, Y={0.5*(256-half_y):.1f} mm")
tip = P["bolt_len_mm"] - P["washer_t_mm"] - P["bolt_head_seat_y_mm"]
past = tip - P["nut_wall_y_mm"] - P["washer_t_mm"] - P["nut_t_mm"]
print(f"Screw stack: {P['washer_t_mm']:.1f} washer + {P['bolt_head_seat_y_mm']:.0f} head-side wall + {P['nut_wall_y_mm']:.0f} nut-side wall + {P['washer_t_mm']:.1f} washer + {P['nut_t_mm']:.0f} nyloc nut -> {past:.1f} mm of thread past the nut (M6 x 30)")
assert past >= 2.0
print("\n=== 1. KINEMATICS, BIG TRAVEL, SLED VERTICAL SEAM LOCK & GRIP DROP-IN ===")
configs = [
    (90, 54.0, "C", P["pocket_c_y_mm"], +2.5),
    (85, 59.0, "C", P["pocket_c_y_mm"], -2.5),
    (80, 64.0, "O", P["pocket_o_y_mm"], +2.5),
    (75, 69.0, "O", P["pocket_o_y_mm"], -2.5),
]
grip_len = 21.0 - P["grip_tail_y_mm"]
for reach, hp, track, yp, off in configs:
    hp_calc = yp - (P["grip_bay_center_y_mm"] + off)
    finger_y = hp - 6.0
    reach_calc = P["frame_length_mm"] / 2.0 - finger_y
    nose_y = hp + 21.0
    wt = palm_front_y - nose_y
    sled_in_loser = P["sled_length_mm"] / 2.0 - wt
    drop_win = palm_front_y - (-wt + P["sled_length_mm"] / 2.0)
    assert abs(hp_calc - hp) < 1e-9 and abs(reach_calc - reach) < 1e-9
    print(f"  Reach {reach:2d}: hp={hp:.1f}, {track}@{yp}, off={off:+.1f} | "
          f"win_travel={wt:.2f} mm ({2*wt:.1f} total!) | sled_in_loser={sled_in_loser:.2f} mm | "
          f"GripB drop spare={drop_win - grip_len:+.2f} mm")
    assert wt >= 25.0 and sled_in_loser >= 15.0 and (drop_win - grip_len) >= 20.0

print(f"  Double-90 tail gap between Grip A & B = {2*(54.0 + P['grip_tail_y_mm']):.1f} mm")

print("\n=== 2. STRUCTURAL STRESS AUDIT (1000 N SERVICE / 2000 N PROOF) ===")
F = 1000.0
# 2A. Bolted seam (2 x M6 x 30, washer under each head, washer + captive nut on the other side)
# In play both players push their own half toward the centre, so the seam is in COMPRESSION and the
# screws carry only their preload. Screw tension appears only in handling / misuse cases:
#   (i)  straight pull-apart of the two halves with force F  -> F/2 per screw
#   (ii) prying the palm crests (Z = 40) apart while hand-held: pads pivot at the top edge (Z = 20),
#        screws at Z = 10 -> T_total * 10 = F * 20 -> T_total = 2 F -> F per screw
import json, pathlib
N_SCREWS = 2
A_s = 20.1                                   # M6 tensile stress area, mm2
A_washer = math.pi / 4 * (P["washer_od_mm"]**2 - P["bolt_clear_d_mm"]**2)   # same washer under the head and in front of the nut
A_nut_bare = (math.sqrt(3) / 2) * P["nut_af_mm"]**2 - math.pi / 4 * P["bolt_clear_d_mm"]**2
_chk = pathlib.Path(__file__).resolve().parents[1] / "checks.json"
A_pad = json.loads(_chk.read_text())["seam"]["seam_pad_contact_area_mm2"] if _chk.exists() else 1584.0   # measured from the CAD
A_shear = math.pi * P["washer_od_mm"] * P["nut_wall_y_mm"]                 # washer perimeter x nut-side wall
proof_88, proof_a2 = 580.0 * A_s, 450.0 * A_s                               # class 8.8 proof / A2-70 0.2 % yield
print(f"  Seam compression in play: {F / A_pad:.2f} MPa on {A_pad:.0f} mm2 of boss pads (2 kN: {2*F/A_pad:.2f} vs 34 XY)")
for label, per_screw in (("straight pull-apart", F / N_SCREWS), ("hand-held crest pry", 2 * F / N_SCREWS)):
    print(f"  1 kN {label}: {per_screw:.0f} N/screw -> steel {per_screw/A_s:.0f} MPa (8.8 proof {proof_88/1000:.1f} kN, A2-70 {proof_a2/1000:.1f} kN/screw) | "
          f"PETG under washers {per_screw/A_washer:.1f} MPa | wall shear-out {per_screw/A_shear:.1f} MPa")
T_limit = 34.0 * A_washer                    # screw tension at which PETG under a washer reaches the 34 MPa XY limit
print(f"  Plastic-limited capacity: {T_limit:.0f} N per screw (washer face at 34 MPa; a bare nut would give {34.0*A_nut_bare:.0f} N)")
print(f"    -> {N_SCREWS*T_limit/1000:.1f} kN straight pull-apart, {N_SCREWS*T_limit/2000:.1f} kN crest pry")
sig_washer_pry_2kN = (2 * 2 * F / N_SCREWS) / A_washer
# Hand tightening: T = K d F with K ~ 0.2. Snug only:
for tq in (0.4, 0.6):
    pre = tq * 1000.0 / (0.2 * P["bolt_d_mm"])
    print(f"  Tightening {tq:.1f} N.m -> ~{pre:.0f} N preload/screw -> {pre/A_washer:.0f} MPa under the washers")
print("  (Calculated values. No physical load test has been run on the bolted seam.)")

# 2B. Beefed-up Thumb Brace (12 mm wall x 16 mm tall, 12 mm brace x 18 mm root) under 200 N thumb push & 300 N downward misuse lean!
# 300 N downward lean at tip (X=117, lever arm L = 56 mm from X=61 side wall), shared between wall (h=16, t=12 -> I=12*16^3/12=4096)
# and 45-deg diagonal brace (h=18, t=12 -> I=12*18^3/12=5832):
S_wall_z = 12.0 * 16.0**2 / 6.0   # 512 mm3
S_brace_z = 12.0 * 18.0**2 / 6.0  # 648 mm3
# Combined vertical bending capacity (brace length 1.414*56, effective stiffness ratio ~0.48 wall + 0.52 brace):
sig_thumb_lean300 = (300.0 * 56.0) / (S_wall_z + S_brace_z * 0.707)
print(f"  Thumb Brace 300 N Downward Misuse Lean: {sig_thumb_lean300:.2f} MPa XY (vs 34 MPa UTS -> SAFE!)")
sig_thumb_push200 = (200.0 * 40.0) / (16.0 * 12.0**2 / 6.0 + 18.0 * 12.0**2 / 6.0 * 0.707)
print(f"  Thumb Brace 200 N Normal Thumb Push: {sig_thumb_push200:.2f} MPa XY (limit 17 XY)")

# 2C. Sled pocket outboard walls (C: 24.5 mm, O: 14.5 mm!)
for name, b, t in [("Sled C outboard wall", 26.0, 24.5), ("Sled O outboard wall", 23.6, 14.5)]:
    sig_z = 6 * F * 2.6 / (b * t**2)
    print(f"  {name:22s}: t={t} -> 1kN bend={sig_z:.2f} MPa Z (2kN={2*sig_z:.2f} vs 18 Z)")

# 2D. Grip rear wall (8.0 mm thick x 12.4 mm tall, 5-web braced span 13.8 mm!)
M_rear = (F * 0.5) * 13.8 / 8.0
sig_rear = 6 * M_rear / (12.4 * 8.0**2)
print(f"  Grip rear wall (8.0x12.4 mm): 1kN ultra-conserv = {sig_rear:.2f} MPa XY")

# 2E. Crimp bar root (12 mm deep x 82 mm eff width, e = 5 mm)
sig_crimp_z = 6 * F * 5.0 / (82.0 * 12.0**2)
print(f"  Crimp bar root (12x82 mm): 1kN = {sig_crimp_z:.2f} MPa Z (2kN={2*sig_crimp_z:.2f} vs 18 Z)")

assert sig_washer_pry_2kN < 34.0 and proof_a2 > 5 * F and sig_thumb_lean300 < 20.0 and sig_crimp_z < 4.0
print("\nAll v22 bolt-together analytical checks passed.")
