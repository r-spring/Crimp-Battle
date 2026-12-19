"""Crimp Battle v22 — Bolt-Together Edition (mm).

Same game, same sled / grips / lock keys as v21. The printed hook-and-socket frame seam is
replaced by a bolted butt joint that uses ordinary hardware-store fasteners:

  2 x M6 x 30 mm socket-head cap screws (ISO 4762 / DIN 912)
  2 x M6 nyloc nuts (ISO 10511 / DIN 985); plain M6 hex nuts (ISO 4032 / DIN 934) also fit
  4 x M6 flat washers (ISO 7089 / DIN 125): one under each screw head, one in front of each nut

The two frame halves are now ONE identical part printed twice (each half is the other rotated
180 deg about Z). Every half carries, on one side, a counterbored screw hole plus an alignment
tongue, and on the other side a drop-in captive washer + nut slot plus the matching tongue socket.

Fits any 256 x 256 x 256 mm printer in 3 plates, zero supports:
  Plate 1: Frame Half (234 x 146 x 40 mm)
  Plate 2: Frame Half (identical)
  Plate 3: Monolithic Sled (114 mm) + 2 Captive Full-Dovetail Grips + 2 Flat-Printed 4-Way Lock Keys
"""
from __future__ import annotations

import hashlib
import json
import math
import shutil
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold, Mesh, OpType

from cadlib import (
    box,
    cyl,
    cyl_y,
    export_stl,
    fillet_pts,
    poly,
    prism_x,
    prism_y,
    prism_z,
    rounded_block,
    rrect,
    to_trimesh,
    union_all,
)

ROOT = Path(__file__).resolve().parents[1]

# =====================================================================
# SINGLE SOURCE OF TRUTH — ALL CRITICAL Z PLANES ON EXACT 0.2 mm GRID
# =====================================================================
P: dict = dict(
    version="v22-bolt-together-petg",
    units="mm",
    printer_bed_mm=[256.0, 256.0, 256.0],
    layer_height_mm=0.2,
    # Two-piece frame with full approved thumb braces (234 mm overall) & big travel (276 mm assembled)
    frame_length_mm=276.0,           # Y in [-138.0, +138.0]
    frame_main_width_mm=122.0,       # |X| <= 61.0 -> 14.5 mm solid lower walls
    frame_overall_width_mm=234.0,    # |X| <= 117.0 (11.0 mm L/R margin on 256 mm Bambu bed!)
    frame_max_height_mm=40.0,        # Exact 200 layers; 5.0 mm above 35.0 crimp
    frame_corner_radius_mm=6.0,
    floor_thickness_mm=6.0,          # 30 solid layers
    channel_lower_width_mm=93.0,     # |X| = 46.5
    channel_upper_width_mm=82.6,     # |X| = 41.3
    guide_lip_z0_mm=8.6,             # Exact 45.0-deg self-supporting lip (46.5, 8.6) -> (41.3, 13.8)
    guide_lip_z1_mm=13.8,
    guide_top_z_mm=20.0,             # 6.2 mm vertical lip nose
    frame_inner_top_chamfer_mm=1.0,
    frame_outer_top_chamfer_mm=2.0,
    palm_side_chamfer_mm=2.0,
    palm_pitch_deg=45.0,
    palm_nominal_slope_mm=30.0,
    palm_crest_radius_mm=4.0,
    palm_wrist_radius_mm=6.0,
    # Sculpted curved ergonomic thumb braces (all 4 corners, concave thumb arc, 4 mm rolled top, square bed Z = 0)
    thumb_outer_x_mm=117.0,
    thumb_wall_thickness_mm=13.0,    # Sweeps smoothly forward 16 mm along a concave thumb-cradling arc!
    thumb_wall_height_mm=17.0,
    thumb_wall_edge_radius_mm=4.0,   # Plush 4.0 mm top roll-over radius (zero overhangs, square bed bottom!)
    thumb_curve_sweep_y_mm=16.0,     # Concave forward sweep from Y=138 at palm to Y=122 at outer tip
    thumb_brace_width_mm=13.0,
    thumb_brace_root_height_mm=18.0,
    thumb_fillet_radius_mm=4.0,
    # Bolted butt seam: 2 x M6 x 30 horizontal screws (1 per side) clamp the two identical halves face to face
    seam_boss_channel_clear_mm=0.70, # Boss inner face = 46.5 + 0.70 = 47.20 mm (never pinches the sled)
    seam_boss_outer_x_mm=94.0,       # Boss X in [47.2, 94.0]
    seam_boss_y_mm=28.0,             # Each boss runs 28 mm back from the seam plane
    seam_boss_top_z_mm=20.0,
    seam_face_relief_mm=0.25,        # Central seam faces stand back 0.25/half -> contact only on the boss pads
    seam_bed_chamfer_mm=0.8,
    seam_top_chamfer_mm=0.6,
    seam_mouth_relief_mm=0.6,
    bolt_thread="M6",
    bolt_nominal_d_mm=6.0,
    bolt_length_mm=30.0,             # Under-head length; M6 x 35 also fits
    bolt_x_mm=[70.0],                # One screw per side, 140 mm apart
    bolt_z_mm=10.0,                  # Mid-height of the 20 mm boss
    bolt_clear_d_mm=6.6,             # Teardrop clearance hole (prints without support)
    bolt_head_seat_y_mm=9.0,         # Screw head / washer seats 9 mm back from the seam
    bolt_cbore_d_mm=13.0,            # Counterbore takes an M6 washer (OD 12) and any head up to 12 mm
    bolt_head_d_mm=10.0,
    bolt_head_h_mm=6.0,
    bolt_hex_key_mm=5.0,
    washer_od_mm=12.0,
    washer_id_mm=6.4,
    washer_t_mm=1.6,
    nut_af_mm=10.0,                  # M6 hex nut across flats
    nut_t_mm=6.0,                    # Nyloc DIN 985 = 6.0 (modelled); DIN 934 = 5.0 and ISO 4032 = 5.2 also fit
    nut_wall_y_mm=9.0,               # Solid wall between the seam and the nut-side washer
    washer_slot_y_mm=2.0,            # Groove right behind the wall: a washer spreads the nut load into the PETG
    washer_slot_x_mm=12.6,
    washer_slot_floor_z_mm=4.0,      # Washer (OD 12) rests here, centred on the screw axis
    nut_slot_y_mm=6.5,
    nut_slot_x_mm=12.1,              # 11.55 across corners + 0.28/side
    nut_slot_floor_z_mm=4.8,         # Nut flat rests here, 0.2 below the centred position
    bolt_end_pocket_y_mm=26.0,       # Clearance past the nut for the screw tip (30 or 35 mm screws)
    tongue_x_mm=85.5,                # Alignment tongue centre, outboard of the screw
    tongue_w_mm=8.0,
    tongue_shoulder_z_mm=9.0,        # Vertical sides to Z 9, then a 45-deg gable to Z 13
    tongue_len_mm=8.0,
    tongue_fit_mm=0.25,              # Clearance per face in the socket
    tongue_tip_clear_mm=0.6,
    pad_pocket_diameter_mm=16.0,
    pad_pocket_depth_mm=0.8,
    brim_ear_diameter_mm=12.0,
    brim_ear_height_mm=0.2,
    # Monolithic Sled (114.0 mm long, 100% CONTINUOUS 45-deg side flanges — ZERO bayonet cutouts!)
    sled_length_mm=114.0,            # Y in [-57.0, +57.0] -> parks 2.787 mm clear of Y = 0 seam!
    sled_bottom_z_mm=6.4,
    sled_bed_chamfer_mm=0.4,
    sled_deck_top_z_mm=12.4,         # 6.0 mm solid unbroken floor
    sled_dovetail_top_z_mm=14.4,     # 2.0 x 45-deg dovetail undercut (12.4..14.4)
    sled_pocket_floor_z_mm=15.0,     # 2.6 mm unbroken base above deck -> all 4 dovetails 100% intact
    sled_track_top_z_mm=19.8,        # 7.4 mm tall tracks, 4.8 mm pocket depth
    sled_body_width_mm=81.6,         # |X| = 40.8
    sled_flange_outer_x_mm=45.8,     # 0.70 mm/side clearance to 46.5 lower channel
    sled_flange_tip_top_z_mm=8.6,    # Continuous 2.2 mm vertical outer edge + 45-deg bevel to (42.0, 12.4)
    track_c_x_mm=[2.2, 15.2],        # Twin center spine ribs: 2 x 13.0 = 26.0 mm
    track_o_x_mm=[19.0, 30.8],       # Outer lock tracks: 2 x 11.8 = 23.6 mm
    side_rib_x_mm=[30.8, 36.4],      # Unbroken outer side ribs: 2 x 5.6 = 11.2 mm
    pocket_c_y_mm=28.5,              # Center pocket (Reach 90 & 85): 24.5 mm outboard wall!
    pocket_o_y_mm=38.5,              # Outer pocket (Reach 80 & 75): 14.5 mm outboard wall!
    pocket_width_y_mm=8.0,           # 7.4 mm lug + 0.30 mm/face PETG clearance
    centre_mark_width_mm=1.2,
    centre_mark_height_mm=0.4,
    # Captive Full-Dovetail Grip (1 key bay, 15 mm anti-pinch nose -> BIG 83.6 mm total travel!)
    grip_bottom_z_mm=12.6,           # Print bed plane
    grip_bed_chamfer_mm=0.4,
    grip_flare_z0_mm=20.2,           # Clears Z=20.0 frame guide top
    grip_deck_top_z_mm=25.0,
    crimp_top_z_mm=35.0,             # Exact 10.0 mm vertical finger ledge
    crimp_width_mm=88.0,             # |X| <= 44.0 (clears seam bosses 47.2 by 3.2 mm X & 5.0 mm Z!)
    crimp_depth_mm=12.0,             # local Y in [-6.0, +6.0]
    crimp_height_mm=10.0,
    crimp_plan_radius_mm=3.0,
    crimp_top_radius_mm=2.0,
    crimp_root_fillet_mm=1.5,
    stop_nose_length_mm=15.0,        # local Y in [+6.0, +21.0] -> anti-pinch + BIG 41.8/36.8/31.8/26.8 mm travel!
    stop_nose_chamfer_mm=3.0,
    grip_tail_y_mm=-42.5,            # local Y in [-42.5, +21.0] -> 63.5 mm long, 8.0 mm solid rear wall!
    grip_bay_center_y_mm=-28.0,      # local Y in [-34.5, -21.5] -> 14.0 mm clear of crimp finger face!
    grip_bay_width_y_mm=13.0,
    grip_bay_half_x_mm=31.2,
    grip_central_web_half_x_mm=1.8,
    grip_inner_leg_x_mm=[15.6, 18.6],
    grip_outer_neck_x_mm=[36.8, 40.4],
    # 4-Way Reversible Flat-Printed Solid Lock Key
    key_body_y_mm=12.4,
    key_lug_y_mm=7.4,
    key_lug_offset_mm=2.5,
    key_lug_z_mm=4.6,                # Z 15.4..20.0 (0.4 mm floor clearance above 15.0)
    key_body_z_mm=5.0,               # Z 20.0..25.0 inside Grip bay
    key_c_lug_x_mm=[2.6, 14.8],      # 24.4 mm
    key_o_lug_x_mm=[19.4, 30.4],     # 22.0 mm
    key_shank_half_x_mm=30.8,
    key_detent_bump_mm=0.20,
    key_edge_chamfer_mm=0.4,
    # Approved 90 / 85 / 80 / 75 mm reach settings!
    hold_positions_mm=[54.0, 59.0, 64.0, 69.0],
    reach_mm=[90.0, 85.0, 80.0, 75.0],
    hold_defaults=dict(a=59.0, b=59.0),  # Default Reach 85/85
)

# Derived parameters (never duplicated!)
_ang = math.radians(P["palm_pitch_deg"])
P["palm_rear_y_mm"] = P["frame_length_mm"] / 2.0  # 138.0
P["palm_horizontal_run_mm"] = P["palm_nominal_slope_mm"] * math.cos(_ang)
P["palm_vertical_rise_mm"] = P["palm_nominal_slope_mm"] * math.sin(_ang)
P["palm_front_y_mm"] = P["palm_rear_y_mm"] - P["palm_horizontal_run_mm"]  # 116.787
P["channel_length_mm"] = 2.0 * P["palm_front_y_mm"]
P["sled_park_clearance_mm"] = P["palm_front_y_mm"] - P["sled_length_mm"]  # 2.787 mm!
assert P["sled_park_clearance_mm"] >= 2.0
P["seam_boss_x_mm"] = [
    P["channel_lower_width_mm"] / 2.0 + P["seam_boss_channel_clear_mm"],
    P["seam_boss_outer_x_mm"],
]
# Screw stack-up along Y (seam plane = 0, head side negative, nut side positive)
P["bolt_tip_y_mm"] = P["bolt_length_mm"] - P["washer_t_mm"] - P["bolt_head_seat_y_mm"]                      # 19.4 with washer
P["bolt_thread_past_nut_mm"] = P["bolt_tip_y_mm"] - (P["nut_wall_y_mm"] + P["washer_t_mm"] + P["nut_t_mm"])  # 2.8 mm
assert P["bolt_thread_past_nut_mm"] >= 2.0, "screw too short to fully engage a nyloc nut"
assert P["bolt_length_mm"] + 5.0 - P["bolt_head_seat_y_mm"] <= P["bolt_end_pocket_y_mm"], "screw tip bottoms out"
P["palm_virtual_apex_z_mm"] = P["frame_max_height_mm"] + P["palm_crest_radius_mm"] * (1.0 / math.tan(_ang / 2.0) - 1.0)
P["palm_rear_top_z_mm"] = P["palm_virtual_apex_z_mm"] - P["palm_vertical_rise_mm"]
P["crimp_front_local_y_mm"] = -P["crimp_depth_mm"] / 2.0  # -6.0
P["crimp_back_local_y_mm"] = P["crimp_depth_mm"] / 2.0    # +6.0
P["stop_nose_local_y_mm"] = P["crimp_back_local_y_mm"] + P["stop_nose_length_mm"]  # +21.0
P["grip_length_mm"] = P["stop_nose_local_y_mm"] - P["grip_tail_y_mm"]  # 63.5


def win_travel(hp: float) -> float:
    return P["palm_front_y_mm"] - (hp + P["stop_nose_local_y_mm"])


P["win_travel_by_reach_mm"] = {
    str(int(r)): round(win_travel(hp), 3) for r, hp in zip(P["reach_mm"], P["hold_positions_mm"])
}
P["travel_each_mm"] = max(win_travel(hp) for hp in P["hold_positions_mm"])
P["travel_total_mm"] = 2.0 * P["travel_each_mm"]

REACH_KEY_SPEC = {
    90: dict(hp=54.0, track="C", pocket_y=P["pocket_c_y_mm"], flip_x=False, rot_z180=False, offset=+2.5),
    85: dict(hp=59.0, track="C", pocket_y=P["pocket_c_y_mm"], flip_x=False, rot_z180=True, offset=-2.5),
    80: dict(hp=64.0, track="O", pocket_y=P["pocket_o_y_mm"], flip_x=True, rot_z180=False, offset=+2.5),
    75: dict(hp=69.0, track="O", pocket_y=P["pocket_o_y_mm"], flip_x=True, rot_z180=True, offset=-2.5),
}


# =====================================================================
# HELPERS
# =====================================================================
def rr(w, l, r, z0, z1, x=0.0, y=0.0):
    return rrect(w, l, r, n=16, cx=x, cy=y).extrude(z1 - z0).translate([0.0, 0.0, z0])


def end_mirror(m: Manifold, sign: int) -> Manifold:
    return m if sign > 0 else m.rotate([0.0, 0.0, 180.0])


def sym_x(m: Manifold) -> Manifold:
    return m + m.mirror([1.0, 0.0, 0.0])


def layered_cs(cs: CrossSection, z0: float, z1: float, bot: float = 0.0, top: float = 0.0, layer: float = 0.2, foot: float = 0.0, cap: float = 0.0) -> Manifold:
    nb = int(round(bot / layer))
    nt = int(round(top / layer))
    bits = []
    lap = 0.01

    def inset(d: float) -> CrossSection:
        return cs.offset(-d, JoinType.Round, 2.0, 24).simplify(1e-5)

    for i in range(nb):
        low = foot if i == 0 else 0.0
        bits.append(inset(bot - (i + 0.5) * layer).extrude(layer + lap + low).translate([0.0, 0.0, z0 + i * layer - low]))
    za = z0 + nb * layer
    zb = z1 - nt * layer
    low = foot if nb == 0 else 0.0
    high = cap if nt == 0 else 0.0
    bits.append(cs.extrude(zb - za + low + high).translate([0.0, 0.0, za - low]))
    for i in range(nt):
        high = cap if i == nt - 1 else 0.0
        bits.append(inset((i + 0.5) * layer).extrude(layer + lap + high).translate([0.0, 0.0, zb + i * layer - lap]))
    return union_all(bits)


def overlap(a: Manifold, b: Manifold) -> float:
    return max(0.0, float((a ^ b).volume()))


def free_travel(part: Manifold, other: Manifold, direction, limit: float, tol: float = 0.005) -> float:
    d = np.asarray(direction, dtype=float)
    d = d / np.linalg.norm(d)

    def clear(t: float) -> bool:
        return overlap(part.translate([float(v) for v in d * t]), other) < 1e-4

    if not clear(0.0):
        return -1.0
    if clear(limit):
        return float(limit)
    lo, hi = 0.0, float(limit)
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        if clear(mid):
            lo = mid
        else:
            hi = mid
    return round(lo, 3)


# =====================================================================
# 1. TWO-PIECE FRAME WITH FULL THUMB BRACES & ZERO-SNAP-ARM HOOK SEAM
# =====================================================================
def build_full_frame_body() -> Manifold:
    W = P["frame_main_width_mm"]    # 122.0
    L = P["frame_length_mm"]        # 276.0
    R = P["frame_corner_radius_mm"]
    hx = W / 2.0                    # 61.0
    hy = L / 2.0                    # 138.0
    xl = P["channel_lower_width_mm"] / 2.0  # 46.5
    xu = P["channel_upper_width_mm"] / 2.0  # 41.3
    zf = P["floor_thickness_mm"]            # 6.0
    zl0 = P["guide_lip_z0_mm"]              # 8.6
    zl1 = P["guide_lip_z1_mm"]              # 13.8
    zt = P["guide_top_z_mm"]                # 20.0
    p_fy = P["palm_front_y_mm"]             # 116.787

    outer_cs = rrect(W, L, R, n=16)
    base_floor = outer_cs.extrude(zf)

    # Continuous 100% unbroken 45-deg self-supporting guide lips along entire channel!
    c_in = P["frame_inner_top_chamfer_mm"]
    c_out = P["frame_outer_top_chamfer_mm"]
    wall_prof = [
        (xl, zf - 0.5),
        (hx, zf - 0.5),
        (hx, zt - c_out),
        (hx - c_out, zt),
        (xu + c_in, zt),
        (xu, zt - c_in),
        (xu, zl1),
        (xl, zl0),
    ]
    walls = sym_x(prism_y(wall_prof, -hy + 0.5, hy - 0.5)) ^ outer_cs.extrude(zt + 1.0).translate([0.0, 0.0, zf - 1.0])
    floor_fillet = sym_x(prism_y([(xl - 0.8, zf - 0.1), (xl + 0.2, zf - 0.1), (xl + 0.2, zf + 0.9)], -p_fy - 1.0, p_fy + 1.0))

    # Approved 45-deg palm blocks (30 mm nominal slope, R4 crest at Z=40, R6 wrist edge)
    palm_prof = fillet_pts(
        [
            (p_fy, 0.0),
            (hy, 0.0),
            (hy, P["palm_rear_top_z_mm"]),
            (p_fy, P["palm_virtual_apex_z_mm"]),
        ],
        [0.0, 0.0, P["palm_wrist_radius_mm"], P["palm_crest_radius_mm"]],
        n=14,
    )
    palm_one = prism_x(palm_prof, -hx, hx) ^ outer_cs.extrude(P["frame_max_height_mm"] + 2.0)
    sc = P["palm_side_chamfer_mm"]
    cheek_cut = sym_x(
        prism_y(
            [(hx - sc, P["frame_max_height_mm"] + 2.0), (hx + 2.0, P["frame_max_height_mm"] + 2.0),
             (hx + 2.0, zt - c_out), (hx, zt - c_out), (hx - sc, zt - c_out + sc)],
            p_fy - 2.0,
            hy + 2.0,
        )
    )
    palm_one = palm_one - cheek_cut

    # SCULPTED CURVED ERGONOMIC THUMB BRACES (234 mm span, concave forward arc, 4 mm rolled top, square bed Z = 0!)
    tx_out = P["thumb_outer_x_mm"]           # 117.0
    tw_t = P["thumb_wall_thickness_mm"]      # 13.0
    tw_h = P["thumb_wall_height_mm"]         # 17.0
    tw_r = P["thumb_wall_edge_radius_mm"]    # 4.0
    sweep_y = P["thumb_curve_sweep_y_mm"]    # 16.0 (sweeps forward from Y=138 to Y=122!)
    tb_w = P["thumb_brace_width_mm"]         # 13.0
    tb_rh = P["thumb_brace_root_height_mm"]  # 18.0
    fr = P["thumb_fillet_radius_mm"]         # 4.0

    def top_rounded_extrude(cs: CrossSection, h: float, r_top: float, layer: float = 0.2) -> Manifold:
        """Extrude 2D CrossSection flat & square on bed Z=0 with a true circular-arc top fillet of radius r_top."""
        z_flat = h - r_top
        bits = [cs.extrude(z_flat + 0.01)]
        n_layers = int(round(r_top / layer))
        for i in range(n_layers):
            zm = (i + 0.5) * layer
            # Circular arc inset: d = r_top - sqrt(r_top^2 - zm^2)
            inset_d = r_top - math.sqrt(max(0.0, r_top * r_top - zm * zm))
            off = cs.offset(-inset_d, JoinType.Round, 2.0, 20).simplify(1e-5)
            if not off.is_empty():
                bits.append(off.extrude(layer + 0.01).translate([0.0, 0.0, z_flat + i * layer]))
        return union_all(bits)

    # Build smooth C1-tangent concave curved thumb-wall centerline from palm (X=52, Y=hy-tw_t/2) to tip (X=tx_out-tw_t/2, Y=hy-tw_t/2-sweep_y)
    # Using a smooth arc curve y(t) = y0 - sweep_y * (t^1.85) so it starts dead-tangent to the palm rear wall
    # and curves forward ergonomically to cradle the thumb pad!
    x_start = 52.0
    x_tip_c = tx_out - tw_t / 2.0            # 110.5 -> outer tip reaches exact X = 117.0!
    y_start_c = hy - tw_t / 2.0              # 131.5 -> rear tangent reaches exact Y = 138.0!
    n_arc = 28
    c_pts = []
    for i in range(n_arc + 1):
        t = i / n_arc
        cx_i = x_start + (x_tip_c - x_start) * t
        cy_i = y_start_c - sweep_y * (t ** 1.85)
        c_pts.append((cx_i, cy_i))

    # Offset centerline +/- tw_t/2 along smooth normals + rounded semicircle cap at the outer tip!
    outer_edge, inner_edge = [], []
    for i, (px, py) in enumerate(c_pts):
        p_prev = c_pts[max(0, i - 1)]
        p_next = c_pts[min(n_arc, i + 1)]
        tx_v, ty_v = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        tlen = math.hypot(tx_v, ty_v)
        # Normal pointing toward +Y (rear wrist side): (-ty_v, tx_v) / tlen
        nx_v, ny_v = -ty_v / tlen, tx_v / tlen
        outer_edge.append((px + nx_v * (tw_t / 2.0), py + ny_v * (tw_t / 2.0)))
        inner_edge.append((px - nx_v * (tw_t / 2.0), py - ny_v * (tw_t / 2.0)))

    # Add smooth 180-deg rounded semicircle cap at the outer tip
    tip_x, tip_y = c_pts[-1]
    p_prev = c_pts[-2]
    tip_ang = math.atan2(tip_y - p_prev[1], tip_x - p_prev[0])
    tip_cap = []
    for j in range(1, 16):
        a = tip_ang + math.pi / 2.0 - math.pi * (j / 16.0)
        tip_cap.append((tip_x + (tw_t / 2.0) * math.cos(a), tip_y + (tw_t / 2.0) * math.sin(a)))

    curved_wall_cs = poly(outer_edge + tip_cap + list(reversed(inner_edge)))
    # Clip cleanly so nothing ever protrudes past Y = hy or X = tx_out
    clip_2d = poly([(46.0, 60.0), (tx_out, 60.0), (tx_out, hy), (46.0, hy)])
    curved_wall_cs = curved_wall_cs ^ clip_2d

    # Smooth curved diagonal brace sweeping from the curved wing tip (108, 114) into the frame side root (58, 78)
    b_pts = []
    b_p0 = (58.0, 82.0)
    b_p1 = (84.0, 93.0)   # gentle outward arch for ergonomic stiffness & organic silhouette
    b_p2 = (tip_x - 2.0, tip_y - 1.5)
    n_br = 20
    for i in range(n_br + 1):
        u = i / n_br
        bx_i = (1 - u) ** 2 * b_p0[0] + 2 * (1 - u) * u * b_p1[0] + u ** 2 * b_p2[0]
        by_i = (1 - u) ** 2 * b_p0[1] + 2 * (1 - u) * u * b_p1[1] + u ** 2 * b_p2[1]
        b_pts.append((bx_i, by_i))
    bo_edge, bi_edge = [], []
    for i, (px, py) in enumerate(b_pts):
        p_prev = b_pts[max(0, i - 1)]
        p_next = b_pts[min(n_br, i + 1)]
        tx_v, ty_v = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        tlen = math.hypot(tx_v, ty_v)
        nx_v, ny_v = -ty_v / tlen, tx_v / tlen
        bo_edge.append((px + nx_v * (tb_w / 2.0), py + ny_v * (tb_w / 2.0)))
        bi_edge.append((px - nx_v * (tb_w / 2.0), py - ny_v * (tb_w / 2.0)))
    brace_cs = poly(bo_edge + list(reversed(bi_edge))) ^ clip_2d

    # Combine curved wall + curved brace in 2D first so they fuse seamlessly with zero seam line, then extrude with 4 mm plush rolled top!
    wing_2d = CrossSection.batch_boolean([curved_wall_cs, brace_cs], OpType.Add)
    wing_main = top_rounded_extrude(wing_2d, tw_h, tw_r)

    # Raised 18 mm solid root gusset joining brace solidly into frame side (X 52..72, Y 72..94) + 4 mm inside fillets
    root_raw = rounded_block(52.0, 72.0, 72.0, 94.0, -2.5, tb_rh, 2.5, seg=24) ^ box(50.0, 74.0, 70.0, 96.0, 0.0, tb_rh + 2.0)
    y_tw0_inner = hy - tw_t
    fils = []
    for cy, dy, fz in ((72.0, -1, tb_rh - 2.5), (94.0, +1, tb_rh - 2.5), (y_tw0_inner, -1, tw_h - tw_r)):
        y0_f, y1_f = (cy - fr, cy) if dy < 0 else (cy, cy + fr)
        fils.append(box(hx - 0.5, hx + fr, y0_f, y1_f, 0.0, fz) - cyl(2.0 * fr, fz + 2.0, -1.0, hx + fr, cy + dy * fr, seg=24))
    wing = sym_x(union_all([wing_main, root_raw, *fils]))

    end_b = palm_one + wing
    ends = end_b + end_mirror(end_b, -1)

    m = union_all([base_floor, walls, floor_fillet, ends])

    # Debossed reach setting ticks & tactile pits (1=90, 2=85, 3=80, 4=75) on guide wall top band X in [48, 58]
    mark_cuts = []
    for idx, hp in enumerate(P["hold_positions_mm"], start=1):
        y_tick = hp + P["crimp_front_local_y_mm"]  # 48, 53, 58, 63
        for s_y in (-1, 1):
            yt = s_y * y_tick
            mark_cuts.append(sym_x(box(48.0, 52.8, yt - 0.4, yt + 0.4, zt - 0.6, zt + 0.5)))
            for p_i in range(idx):
                px = 54.0 + (p_i % 2) * 2.4
                py = yt + (-0.9 if p_i < 2 else +0.9) * (1 if idx > 2 else 0)
                if idx == 2:
                    px, py = 54.2 + p_i * 2.4, yt
                elif idx == 1:
                    px, py = 55.2, yt
                mark_cuts.append(sym_x(cyl(1.6, 1.0, zt - 0.6, px, py, seg=20)))

    # Center start pointers at Y = 0 (set back with central seam relief)
    chev = prism_z([(47.5, 0.0), (54.5, -2.2), (54.5, +2.2)], zt - 0.6, zt + 0.5)
    mark_cuts.append(sym_x(chev))

    # 4 silicone anti-slip pad pockets under solid palm blocks (D=16, 0.8 mm deep)
    pads = [
        cyl(P["pad_pocket_diameter_mm"], P["pad_pocket_depth_mm"] + 0.1, -0.1, sx * 44.0, sy * 124.0, seg=32)
        for sx in (-1, 1)
        for sy in (-1, 1)
    ]
    m = m - union_all(mark_cuts + pads)
    return m


def teardrop_y(d: float, y0: float, y1: float, x: float, z: float, flat: float | None = None, seg: int = 48) -> Manifold:
    """Horizontal hole along Y that prints without support: round below, 45-deg roof above.
    `flat` truncates the roof at z + flat with a short bridge."""
    r = d / 2.0
    pts = [(x + r * math.cos(math.radians(45.0 - 270.0 * i / seg)), z + r * math.sin(math.radians(45.0 - 270.0 * i / seg))) for i in range(seg + 1)]
    peak = r * math.sqrt(2.0)
    if flat is None or flat >= peak:
        pts.append((x, z + peak))
    else:
        hw = peak - flat
        pts += [(x - hw, z + flat), (x + hw, z + flat)]
    return prism_y(pts, y0, y1)


def house_xz(xc: float, grow: float = 0.0, z0: float = 0.0) -> list:
    """Tongue cross-section (X, Z): vertical sides, 45-deg gable roof. `grow` offsets every face except the bed."""
    h = P["tongue_w_mm"] / 2.0 + grow
    zs = P["tongue_shoulder_z_mm"] + grow * (math.sqrt(2.0) - 1.0)
    return [(xc - h, z0), (xc + h, z0), (xc + h, zs), (xc, zs + h), (xc - h, zs)]


def seam_mouth() -> Manifold:
    """Ease the 45-deg channel section at the seam plane so a small step cannot catch the sled."""
    xl = P["channel_lower_width_mm"] / 2.0
    xu = P["channel_upper_width_mm"] / 2.0
    zf = P["floor_thickness_mm"]
    zl0, zl1 = P["guide_lip_z0_mm"], P["guide_lip_z1_mm"]
    sec = poly([(-xl, zf), (xl, zf), (xl, zl0), (xu, zl1), (xu, 30.0), (-xu, 30.0), (-xu, zl1), (-xl, zl0)])
    r = P["seam_mouth_relief_mm"]
    rel = P["seam_face_relief_mm"]
    n = int(round(r / 0.2))
    bits = []
    for i in range(n):
        grown = sec.offset(r - (i + 0.5) * 0.2, JoinType.Miter, 2.0, 0).to_polygons()[0]
        y0 = rel + i * 0.2 - (0.3 if i == 0 else 0.0)
        bits.append(prism_y([(float(x), float(z)) for x, z in grown], y0, rel + (i + 1) * 0.2))
    return union_all(bits)


def brim_ears_half() -> Manifold:
    """1-layer (0.2 mm) hold-down ears at the curved thumb-wing tips and behind the seam bosses (inside X in [-117, +117])."""
    d = P["brim_ear_diameter_mm"]
    h = P["brim_ear_height_mm"]
    hy = P["palm_rear_y_mm"]
    y_tip_ear = hy - P["thumb_wall_thickness_mm"] / 2.0 - P["thumb_curve_sweep_y_mm"] + 3.0  # 118.5
    spots = [(109.5, +y_tip_ear), (84.0, P["seam_boss_y_mm"] + 1.5)]
    return union_all([cyl(d, h, 0.0, sx * ex, ey, seg=32) for ex, ey in spots for sx in (-1, 1)])


def build_frame_half() -> Manifold:
    """One frame half in its assembled pose on the +Y side of the seam (Y >= 0).

    +X side: counterbored M6 screw hole + alignment tongue (points toward -Y, into the mating half).
    -X side: drop-in washer + nut slot + tongue socket.
    The mating half is this same solid rotated 180 deg about Z, so head meets nut and tongue meets socket.
    """
    body = build_full_frame_body()
    xi, xo = P["seam_boss_x_mm"]        # 47.2, 90.4
    rel = P["seam_face_relief_mm"]
    by = P["seam_boss_y_mm"]
    top = P["seam_boss_top_z_mm"]
    bz = P["bolt_z_mm"]

    boss = sym_x(rr(xo - xi, by + 1.0, 3.0, 0.0, top, x=0.5 * (xi + xo), y=0.5 * (by - 1.0)))
    keep = box(-xi - 0.01, xi + 0.01, rel, 200.0, -1.0, 60.0) + sym_x(box(xi, 140.0, 0.0, 200.0, -1.0, 60.0))
    m = (body + boss) ^ keep

    # Elephant-foot relief along the bed edge of the seam faces, small lead chamfer on the boss tops
    cb, ct = P["seam_bed_chamfer_mm"], P["seam_top_chamfer_mm"]
    cuts = [
        prism_x([(rel - 0.1, -0.1), (rel + cb, -0.1), (rel - 0.1, cb)], -xi - 0.01, xi + 0.01),
        sym_x(prism_x([(-0.1, -0.1), (cb, -0.1), (-0.1, cb)], xi, xo + 1.0)),
        sym_x(prism_x([(-0.1, top + 0.1), (ct, top + 0.1), (-0.1, top - ct)], xi, xo + 1.0)),
        seam_mouth(),
    ]

    seat = P["bolt_head_seat_y_mm"]
    wy0 = P["nut_wall_y_mm"]
    ny0 = wy0 + P["washer_slot_y_mm"]
    ny1 = ny0 + P["nut_slot_y_mm"]
    whx, nhx = P["washer_slot_x_mm"] / 2.0, P["nut_slot_x_mm"] / 2.0
    for bx in P["bolt_x_mm"]:
        # Head side (+X): clearance hole, then a counterbore open to the back of the boss
        cuts.append(teardrop_y(P["bolt_clear_d_mm"], -1.0, seat + 0.1, +bx, bz))
        cuts.append(teardrop_y(P["bolt_cbore_d_mm"], seat, by + 1.0, +bx, bz, flat=P["bolt_cbore_d_mm"] / 2.0 + 0.8))
        # Nut side (-X): clearance hole through to the screw-tip pocket; stepped slot open to the top:
        # a thin groove for a washer against the wall, then the nut pocket (flats on the floor, cannot turn)
        cuts.append(teardrop_y(P["bolt_clear_d_mm"], -1.0, P["bolt_end_pocket_y_mm"], -bx, bz))
        cuts.append(box(-bx - whx, -bx + whx, wy0, ny0 + 0.01, P["washer_slot_floor_z_mm"], top + 1.0))
        cuts.append(box(-bx - nhx, -bx + nhx, ny0, ny1, P["nut_slot_floor_z_mm"], top + 1.0))
        cuts.append(prism_x([(wy0 - 0.6, top + 0.1), (ny1 + 0.6, top + 0.1), (ny1, top - 0.6), (wy0, top - 0.6)], -bx - whx - 0.6, -bx + whx + 0.6))

    # Tongue socket (-X): tongue section grown by the fit clearance, with a bed-edge relief
    tx = P["tongue_x_mm"]
    fit = P["tongue_fit_mm"]
    sock_len = P["tongue_len_mm"] + P["tongue_tip_clear_mm"]
    hw = P["tongue_w_mm"] / 2.0 + fit
    cuts.append(prism_y(house_xz(-tx, grow=fit, z0=-0.1), -1.0, sock_len))
    cuts.append(prism_y([(-tx - hw - 0.5, -0.1), (-tx + hw + 0.5, -0.1), (-tx + hw, 0.5), (-tx - hw, 0.5)], -1.0, sock_len))
    m = m - union_all(cuts)

    # Alignment tongue (+X): full section for 6.8 mm, tapered 1 mm over the last 1.2 mm as a lead-in
    tl = P["tongue_len_mm"]
    tongue = Manifold.batch_hull([
        prism_y(house_xz(+tx), -(tl - 1.2), 0.5),
        prism_y(house_xz(+tx, grow=-1.0), -tl, -(tl - 0.1)),
    ])
    return m + tongue


def build_frame_halves() -> tuple[Manifold, Manifold]:
    """Half B is the canonical half (Y >= 0). Half A is the SAME part rotated 180 deg about Z."""
    half_b = build_frame_half()
    return half_b.rotate([0.0, 0.0, 180.0]), half_b


def build_hardware() -> list[dict]:
    """Display / interference solids for the screw hardware (not printed).
    Screw 1 has its head in Half B at +X and its nut in Half A; screw 2 is the 180-deg copy."""
    bz = P["bolt_z_mm"]
    seat = P["bolt_head_seat_y_mm"]
    wt = P["washer_t_mm"]
    hd, hh = P["bolt_head_d_mm"], P["bolt_head_h_mm"]
    d = P["bolt_nominal_d_mm"]
    tip = -P["bolt_tip_y_mm"]
    wy = -P["nut_wall_y_mm"]
    out = []
    for i, bx in enumerate(P["bolt_x_mm"], start=1):
        screw = (
            cyl_y(hd, seat + wt, seat + wt + hh, bx, bz, seg=40)
            - cyl_y(P["bolt_hex_key_mm"] / math.cos(math.pi / 6.0), seat + wt + hh - 3.0, seat + wt + hh + 0.1, bx, bz, seg=6)  # hex socket
            + cyl_y(d, tip, seat + wt + 0.01, bx, bz, seg=32)
        )
        ring = lambda y0, y1: cyl_y(P["washer_od_mm"], y0, y1, bx, bz, seg=40) - cyl_y(P["washer_id_mm"], y0 - 0.1, y1 + 0.1, bx, bz, seg=32)
        nut = cyl_y(P["nut_af_mm"] / math.cos(math.pi / 6.0), wy - wt - P["nut_t_mm"], wy - wt, bx, bz, seg=6) - cyl_y(d + 0.02, wy - wt - P["nut_t_mm"] - 0.1, wy - wt + 0.1, bx, bz, seg=32)
        for kind, solid, in_b in (("screw", screw, True), ("washer", ring(seat, seat + wt), True), ("nutwasher", ring(wy - wt, wy), False), ("nut", nut, False)):
            out.append(dict(name=f"{kind}_{i}", kind=kind, solid=solid, x=bx, motion="frame_b" if in_b else "frame_a", insert_dir_y=+1))
            out.append(dict(name=f"{kind}_{i + len(P['bolt_x_mm'])}", kind=kind, solid=solid.rotate([0.0, 0.0, 180.0]), x=-bx, motion="frame_a" if in_b else "frame_b", insert_dir_y=-1))
    return out


# =====================================================================
# 2. MONOLITHIC CAPTURED SLED (114 mm, 100% CONTINUOUS 45-DEG FLANGES!)
# =====================================================================
def build_sled() -> Manifold:
    L = P["sled_length_mm"]              # 114.0
    hy = L / 2.0                         # 57.0
    bw = P["sled_body_width_mm"]         # 81.6
    hbx = bw / 2.0
    fx = P["sled_flange_outer_x_mm"]     # 45.8
    z0 = P["sled_bottom_z_mm"]           # 6.4
    ztip = P["sled_flange_tip_top_z_mm"] # 8.6
    zd = P["sled_deck_top_z_mm"]         # 12.4
    zdt = P["sled_dovetail_top_z_mm"]    # 14.4
    zpf = P["sled_pocket_floor_z_mm"]    # 15.0
    zt = P["sled_track_top_z_mm"]        # 19.8
    ch_b = P["sled_bed_chamfer_mm"]      # 0.4

    # Continuous full-length 45-deg side-flanged base deck (zero bayonet cutouts!)
    base_prof_xz = [
        (-fx + ch_b, z0),
        (fx - ch_b, z0),
        (fx, z0 + ch_b),
        (fx, ztip),
        (fx - (zd - ztip), zd),   # (42.0, 12.4) -> exact 45-deg bevel under frame guide lip!
        (-fx + (zd - ztip), zd),
        (-fx, ztip),
        (-fx, z0 + ch_b),
    ]
    base = prism_y(base_prof_xz, -hy, hy) ^ rr(2.0 * fx, L, 2.0, z0 - 0.5, zd + 0.5)
    end_ch = (
        prism_x([(hy + 0.1, z0 - 0.1), (hy - ch_b, z0 - 0.1), (hy + 0.1, z0 + ch_b)], -fx - 1.0, fx + 1.0)
        + prism_x([(-hy - 0.1, z0 - 0.1), (-hy + ch_b, z0 - 0.1), (-hy - 0.1, z0 + ch_b)], -fx - 1.0, fx + 1.0)
    )
    skid_cuts = [box(gx - 2.0, gx + 2.0, -hy + 4.0, hy - 4.0, z0 - 0.1, z0 + 0.4) for gx in (-24.0, 0.0, 24.0)]
    base = base - end_ch - union_all(skid_cuts)

    # Full-length continuous 45-deg dovetail tracks (set back 0.4 mm from +/-hy to avoid coplanar end slivers)
    cx0, cx1 = P["track_c_x_mm"]
    ox0, ox1 = P["track_o_x_mm"]
    rx0, rx1 = P["side_rib_x_mm"]
    dt_dx = zdt - zd

    track_c = sym_x(
        prism_y([(cx0, zd - 0.2), (cx1, zd - 0.2), (cx1, zt - 1.0), (cx1 - 1.0, zt), (cx0 + 1.0, zt), (cx0, zt - 1.0)], -hy + 0.4, hy - 0.4)
    )
    track_o_rib = sym_x(
        prism_y(
            [(ox0 + dt_dx, zd - 0.2), (rx1 - dt_dx, zd - 0.2), (rx1 - dt_dx, zd), (rx1, zdt),
             (rx1, zt - 2.4), (rx1 - 2.4, zt), (ox0 + 1.0, zt), (ox0, zt - 1.0), (ox0, zdt), (ox0 + dt_dx, zd)],
            -hy + 0.4,
            hy - 0.4,
        )
    )
    cmw = P["centre_mark_width_mm"] / 2.0
    cmh = P["centre_mark_height_mm"]
    c_mark = sym_x(
        box(cx0 + 1.3, cx1 - 1.3, -cmw, cmw, zt - 0.2, zt + cmh)
        + box(ox0 + 1.3, rx1 - 2.7, -cmw, cmw, zt - 0.2, zt + cmh)
    )

    pw = P["pocket_width_y_mm"] / 2.0
    pocket_cuts = []
    for sy in (-1, 1):
        yc = sy * P["pocket_c_y_mm"]
        p_c = [(yc - pw + 0.6, zpf), (yc + pw - 0.6, zpf), (yc + pw, zpf + 0.6), (yc + pw, zt - 0.6),
               (yc + pw + 0.6, zt + 0.1), (yc - pw - 0.6, zt + 0.1), (yc - pw, zt - 0.6), (yc - pw, zpf + 0.6)]
        pocket_cuts.append(sym_x(prism_x(p_c, cx0 - 0.2, cx1 + 0.2)))

        yo = sy * P["pocket_o_y_mm"]
        p_o = [(yo - pw + 0.6, zpf), (yo + pw - 0.6, zpf), (yo + pw, zpf + 0.6), (yo + pw, zt - 0.6),
               (yo + pw + 0.6, zt + 0.1), (yo - pw - 0.6, zt + 0.1), (yo - pw, zt - 0.6), (yo - pw, zpf + 0.6)]
        pocket_cuts.append(sym_x(prism_x(p_o, ox0 - 0.2, ox1)))

    end_ch_t = []
    for sy in (-1, 1):
        ye = sy * (hy - 0.4)
        for xe, si in ((cx0, +1), (cx1, -1), (ox0, +1), (rx1, -1)):
            tri = [(xe - si * 0.2, ye + sy * 0.2), (xe + si * 0.9, ye + sy * 0.2), (xe - si * 0.2, ye - sy * 0.9)]
            end_ch_t.append(sym_x(prism_z(tri, zd - 0.5, zt + 0.5)))

    tracks_only = union_all([track_c, track_o_rib, c_mark]) - union_all(pocket_cuts + end_ch_t)
    return base + tracks_only


# =====================================================================
# 3. FULL-DOVETAIL CAPTIVE GRIP (15 mm ANTI-PINCH NOSE -> BIG TRAVEL!)
# =====================================================================
def build_grip() -> Manifold:
    y_tail = P["grip_tail_y_mm"]            # -42.5
    y_nose = P["stop_nose_local_y_mm"]      # +21.0
    y_c0 = P["crimp_front_local_y_mm"]      # -6.0
    y_c1 = P["crimp_back_local_y_mm"]       # +6.0
    y_bay0 = P["grip_bay_center_y_mm"] - P["grip_bay_width_y_mm"] / 2.0  # -34.5
    y_bay1 = P["grip_bay_center_y_mm"] + P["grip_bay_width_y_mm"] / 2.0  # -21.5

    z0 = P["grip_bottom_z_mm"]              # 12.6
    z_fl = P["grip_flare_z0_mm"]            # 20.2
    z_dk = P["grip_deck_top_z_mm"]          # 25.0
    z_cr = P["crimp_top_z_mm"]              # 35.0
    hx_ch = P["grip_outer_neck_x_mm"][1]    # 40.4
    hx_top = P["crimp_width_mm"] / 2.0      # 44.0

    body_prof_xz = [
        (-hx_ch + 0.4, z0),
        (hx_ch - 0.4, z0),
        (hx_ch, z0 + 0.4),
        (hx_ch, z_fl),
        (hx_top, z_fl + (hx_top - hx_ch)),
        (hx_top, z_dk - 0.8),
        (hx_top - 0.8, z_dk),
        (-hx_top + 0.8, z_dk),
        (-hx_top, z_dk - 0.8),
        (-hx_top, z_fl + (hx_top - hx_ch)),
        (-hx_ch, z_fl),
        (-hx_ch, z0 + 0.4),
    ]
    body = prism_y(body_prof_xz, y_tail, y_nose)
    plan_clip = rrect(2 * hx_top, y_nose - y_tail, 2.0, n=12, cx=0.0, cy=0.5 * (y_tail + y_nose)).extrude(z_dk - z0 + 2.0).translate([0.0, 0.0, z0 - 1.0])
    body = body ^ plan_clip

    nc = P["stop_nose_chamfer_mm"]
    nose_ch = prism_x([(y_nose - nc, z_dk + 0.5), (y_nose + 0.5, z_dk + 0.5), (y_nose + 0.5, z_dk - nc)], -hx_top - 1.0, hx_top + 1.0)
    end_bed_ch = (
        prism_x([(y_tail - 0.2, z0 - 0.1), (y_tail + 0.4, z0 - 0.1), (y_tail - 0.2, z0 + 0.5)], -hx_top, hx_top)
        + prism_x([(y_nose + 0.2, z0 - 0.1), (y_nose - 0.4, z0 - 0.1), (y_nose + 0.2, z0 + 0.5)], -hx_top, hx_top)
    )
    body = body - nose_ch - end_bed_ch

    # Continuous 45-deg dovetail grooves + 45-deg vaulted zero-sag ceilings (solid nose ahead of local Y = +5.0!)
    # Check at Reach 90 (hp=54): sled end +57 -> local Y = +3.0! So grooves stop cleanly at y_slot_end = +4.5 ->
    # Front 16.5 mm of stop nose (+4.5..+21.0) is 100% SOLID down to bed Z=12.6 (and doubles as Reach-90 inboard stop!)
    y_slot_end = 4.5
    cw = P["grip_central_web_half_x_mm"]
    il0, il1 = P["grip_inner_leg_x_mm"]
    on0, on1 = P["grip_outer_neck_x_mm"]

    inner_groove = [
        (cw - 0.35, z0 - 0.2), (il0 + 0.35, z0 - 0.2), (il0 + 0.35, z0 + 0.6), (il0, z0 + 0.6),
        (il0, 19.2), (il0 - 3.2, 22.4), (cw + 3.2, 22.4), (cw, 19.2), (cw, z0 + 0.6), (cw - 0.35, z0 + 0.6),
    ]
    outer_groove = [
        (il1 + 1.25, z0 - 0.2), (on0 - 1.25, z0 - 0.2), (on0 - 1.25, z0 + 0.35), (on0, 14.2),
        (on0, 17.8), (on0 - 5.0, 22.8), (il1 + 3.6, 22.8), (il1, 19.2), (il1, 14.2), (il1 + 1.25, z0 + 0.35),
    ]
    grooves = sym_x(prism_y(inner_groove, y_tail - 1.0, y_slot_end) + prism_y(outer_groove, y_tail - 1.0, y_slot_end))
    body = body - grooves

    bx = P["grip_bay_half_x_mm"]
    bay_upper = box(-bx, bx, y_bay0, y_bay1, P["sled_track_top_z_mm"] - 0.05, z_dk + 1.0)
    bay_mouth = prism_x([(y_bay0 - 0.6, z_dk + 0.2), (y_bay1 + 0.6, z_dk + 0.2), (y_bay1, z_dk - 0.6), (y_bay0, z_dk - 0.6)], -bx - 0.6, bx + 0.6)
    detent_cuts = sym_x(prism_y([(bx - 0.1, 21.1), (bx + 0.35, 22.5), (bx - 0.1, 23.9)], y_bay0 + 1.0, y_bay1 - 1.0))
    body = body - bay_upper - bay_mouth - detent_cuts

    # Solid 88 x 12 x 10 mm Crimp Bar
    crimp_yz = fillet_pts([(y_c0, z_dk - 0.5), (y_c1, z_dk - 0.5), (y_c1, z_cr), (y_c0, z_cr)], [0, 0, P["crimp_top_radius_mm"], P["crimp_top_radius_mm"]], n=12)
    crimp_plan = rrect(2 * hx_top, y_c1 - y_c0, P["crimp_plan_radius_mm"], n=12, cx=0.0, cy=0.5 * (y_c0 + y_c1)).extrude(z_cr - z_dk + 2.0).translate([0.0, 0.0, z_dk - 1.0])
    crimp = (prism_x(crimp_yz, -hx_top, hx_top) ^ crimp_plan) - sym_x(prism_y([(hx_top - 2.0, z_cr + 0.5), (hx_top + 0.5, z_cr + 0.5), (hx_top + 0.5, z_cr - 2.0)], y_c0 - 1.0, y_c1 + 1.0))
    rf = P["crimp_root_fillet_mm"]
    root_fil = prism_x([(y_c0 - rf, z_dk - 0.1), (y_c0 + 0.5, z_dk - 0.1), (y_c0 + 0.5, z_dk + rf)], -hx_top + 3.0, hx_top - 3.0)

    palm_arrow = prism_z([(0.0, 15.5), (-3.5, 10.0), (3.5, 10.0)], z_dk - 0.6, z_dk + 0.5)
    return union_all([body, crimp, root_fil]) - palm_arrow


# =====================================================================
# 4. 4-WAY REVERSIBLE FLAT-PRINTED SOLID LOCK KEY
# =====================================================================
def build_lock_key() -> Manifold:
    sx = P["key_shank_half_x_mm"]
    yb = P["key_body_y_mm"] / 2.0
    yl = P["key_lug_y_mm"]
    y_flush = +yb
    y_lug0 = y_flush - yl

    z_sh0 = P["sled_track_top_z_mm"] + 0.2  # 20.0
    z_sh1 = P["grip_deck_top_z_mm"]         # 25.0
    lz = P["key_lug_z_mm"]                  # 4.6
    z_c0 = z_sh0 - lz                       # 15.4
    z_o1 = z_sh1 + lz                       # 29.6

    cx0, cx1 = P["key_c_lug_x_mm"]
    ox0, ox1 = P["key_o_lug_x_mm"]
    bd = P["key_detent_bump_mm"]
    shank = prism_y(
        [(-sx, z_sh0), (sx, z_sh0), (sx, 21.5), (sx + bd, 22.5), (sx, 23.5), (sx, z_sh1),
         (-sx, z_sh1), (-sx, 23.5), (-sx - bd, 22.5), (-sx, 21.5)],
        -yb,
        +yb,
    )
    c_lugs = sym_x(prism_y([(cx0 + 0.8, z_c0), (cx1 - 0.8, z_c0), (cx1, z_c0 + 0.8), (cx1, z_sh0 + 0.5), (cx0, z_sh0 + 0.5), (cx0, z_c0 + 0.8)], y_lug0, y_flush))
    o_lugs = sym_x(prism_y([(ox0, z_sh1 - 0.5), (ox1, z_sh1 - 0.5), (ox1, z_o1 - 0.8), (ox1 - 0.8, z_o1), (ox0 + 0.8, z_o1), (ox0, z_o1 - 0.8)], y_lug0, y_flush))

    ch = P["key_edge_chamfer_mm"]
    y_cuts = [
        prism_x([(y_lug0 - 0.1, z_c0 - 0.1), (y_lug0 + ch, z_c0 - 0.1), (y_lug0 - 0.1, z_c0 + ch)], -sx - 1.0, sx + 1.0),
        prism_x([(y_flush + 0.1, z_c0 - 0.1), (y_flush - ch, z_c0 - 0.1), (y_flush + 0.1, z_c0 + ch)], -sx - 1.0, sx + 1.0),
        prism_x([(y_lug0 - 0.1, z_o1 + 0.1), (y_lug0 + ch, z_o1 + 0.1), (y_lug0 - 0.1, z_o1 - ch)], -sx - 1.0, sx + 1.0),
        prism_x([(y_flush + 0.1, z_o1 + 0.1), (y_flush - ch, z_o1 + 0.1), (y_flush + 0.1, z_o1 - ch)], -sx - 1.0, sx + 1.0),
        prism_x([(-yb - 0.1, z_sh0 - 0.1), (-yb + ch, z_sh0 - 0.1), (-yb - 0.1, z_sh0 + ch)], -sx - 1.0, sx + 1.0),
        prism_x([(-yb - 0.1, z_sh1 + 0.1), (-yb + ch, z_sh1 + 0.1), (-yb - 0.1, z_sh1 - ch)], -sx - 1.0, sx + 1.0),
    ]
    ind = box(-6.0, 6.0, y_flush - 0.8, y_flush + 0.1, z_sh1 - 0.8, z_sh1 + 0.2) + box(-6.0, 6.0, y_flush - 0.8, y_flush + 0.1, z_sh0 - 0.2, z_sh0 + 0.8)
    return union_all([shank, c_lugs, o_lugs]) - union_all(y_cuts + [ind])


def pose_key_for_reach(key_canonical: Manifold, reach: int, sign: int = +1) -> Manifold:
    spec = REACH_KEY_SPEC[reach]
    k = key_canonical
    z_mid = 0.5 * (P["sled_track_top_z_mm"] + 0.2 + P["grip_deck_top_z_mm"])
    if spec["flip_x"]:
        k = k.translate([0.0, 0.0, -z_mid]).rotate([0.0, 180.0, 0.0]).translate([0.0, 0.0, z_mid])
    if spec["rot_z180"]:
        k = k.rotate([0.0, 0.0, 180.0])
    k = k.translate([0.0, spec["hp"] + P["grip_bay_center_y_mm"], 0.0])
    return end_mirror(k, sign)


def pose_grip_for_reach(grip_canonical: Manifold, reach: int, sign: int = +1) -> Manifold:
    return end_mirror(grip_canonical.translate([0.0, REACH_KEY_SPEC[reach]["hp"], 0.0]), sign)


def to_print_orientation(m: Manifold, kind: str) -> Manifold:
    p = m
    if kind == "key":
        p = m.rotate([-90.0, 0.0, 0.0])  # flush Y-face flat on bed (ZERO overhangs!)
    b = np.asarray(p.bounding_box()).reshape(2, 3)
    return p.translate([-round(float(b[:, 0].mean())), -round(float(b[:, 1].mean())), -float(b[0, 2])])


def audit_stl_file(path: Path, is_print: bool = False) -> dict:
    raw = path.read_bytes()
    mesh = trimesh.load_mesh(path, process=True)
    tris = len(mesh.faces)
    man = Manifold(Mesh(vert_properties=np.asarray(mesh.vertices, dtype=np.float32), tri_verts=np.asarray(mesh.faces, dtype=np.uint32)))
    areas = mesh.area_faces
    b = mesh.bounds
    size = (b[1] - b[0]).tolist()
    info = dict(
        file=str(path.relative_to(ROOT)).replace("\\", "/"),
        sha256=hashlib.sha256(raw).hexdigest(),
        bytes=len(raw),
        binary_size_exact=(len(raw) == 84 + 50 * tris),
        triangles=tris,
        watertight=bool(mesh.is_watertight),
        winding_consistent=bool(mesh.is_winding_consistent),
        components=len(mesh.split(only_watertight=False)),
        zero_area_faces=int((areas <= 1e-10).sum()),
        manifold_status=str(man.status()),
        volume_cm3=round(float(mesh.volume) / 1000.0, 3),
        mass_petg_solid_g=round(float(mesh.volume) / 1000.0 * 1.27, 2),
        bounds_mm=[[round(float(v), 3) for v in b[0]], [round(float(v), 3) for v in b[1]]],
        size_mm=[round(float(v), 3) for v in size],
    )
    if is_print:
        nz = mesh.face_normals[:, 2]
        z_max_tri = mesh.triangles[:, :, 2].max(axis=1)
        bed_mask = (nz < -0.99) & (z_max_tri < 0.05)
        info["bed_contact_mm2"] = round(float(areas[bed_mask].sum()), 2)
        info["z_min_mm"] = round(float(b[0][2]), 4)
        steep_oh = (nz < -0.725) & (nz >= -0.98) & (z_max_tri >= 0.05)
        info["steep_overhang_gt46deg_mm2"] = round(float(areas[steep_oh].sum()), 2)
        info["fits_256_bed_with_5mm_margin"] = bool(size[0] <= 246.0 and size[1] <= 246.0 and size[2] <= 245.0)
        from shapely.geometry import Polygon
        from shapely.ops import unary_union
        islands = 0
        prev_sec = None
        for zp in np.arange(0.1, float(b[1][2]), 0.4):
            sl = mesh.section(plane_origin=[0, 0, float(zp)], plane_normal=[0, 0, 1])
            if sl is None:
                continue
            polys = [Polygon(e[:, :2]).buffer(0) for e in sl.discrete if len(e) >= 3]
            polys = [pg for pg in polys if pg.area > 0.5]
            if prev_sec is not None and polys:
                pu = unary_union(prev_sec).buffer(0.6)
                for pg in polys:
                    if not pg.intersects(pu):
                        islands += 1
            prev_sec = polys
        info["floating_islands"] = islands
    return info


def main():
    asm_dir = ROOT / "assembly"
    prt_dir = ROOT / "print"
    for d in (asm_dir, prt_dir):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)

    print("Building v22 bolt-together CAD solids (2 identical frame halves + M6 hardware)...")
    frame_a, frame_b = build_frame_halves()
    frame_print = to_print_orientation(frame_b + brim_ears_half(), "frame")
    frame_print_no_ears = to_print_orientation(frame_b, "frame")
    hardware = build_hardware()
    sled_asm = build_sled()
    grip_b_canon = build_grip()
    key_b_canon = build_lock_key()

    def_reach = 85
    grip_a_asm = pose_grip_for_reach(grip_b_canon, def_reach, sign=-1)
    grip_b_asm = pose_grip_for_reach(grip_b_canon, def_reach, sign=+1)
    key_a_asm = pose_key_for_reach(key_b_canon, def_reach, sign=-1)
    key_b_asm = pose_key_for_reach(key_b_canon, def_reach, sign=+1)

    parts_spec = [
        dict(
            name="frame_half_a",
            label="Frame Half A (print 1 of 2, identical)",
            description="Player A frame half (234 x 146 x 40 mm). Identical part to Half B, turned 180°. One side has a counterbored M6 screw hole and an alignment tongue, the other a drop-in washer + nut slot and the tongue socket. Sculpted 13 mm thumb braces, 45° palm ramp, continuous 45° guide lips.",
            color="#1f5e5d",
            motion="frame_a",
            asm=frame_a,
            prt=frame_print,
            prt_no_ears=frame_print_no_ears,
            plate=1,
        ),
        dict(
            name="frame_half_b",
            label="Frame Half B (print 2 of 2, identical)",
            description="Player B frame half (234 x 146 x 40 mm). The same STL as Half A. Two M6 x 30 screws each pass through one half into a captive nut in the other and clamp the seam faces together.",
            color="#2b7370",
            motion="frame_b",
            asm=frame_b,
            prt=frame_print,
            prt_no_ears=frame_print_no_ears,
            plate=2,
        ),
        dict(
            name="monolithic_sled",
            label="Monolithic Captured Sled (114 mm)",
            description="114 mm monolithic sled with 100% continuous 45° side flanges, 6 mm unbroken floor, continuous 45° dovetail rails, and only 2 staggered pockets per half (C & O). Slides across the bolted seam; insert it before the two halves are screwed together.",
            color="#4a5f66",
            motion="sled",
            asm=sled_asm,
            prt=to_print_orientation(sled_asm, "sled"),
            plate=3,
        ),
        dict(
            name="captive_grip_a",
            label="Captive Grip A",
            description="Player A full-length 45° dovetail grip (immune to K-21 upward fly-off) with 88 mm rounded crimp bar, 15 mm anti-pinch stop nose (giving 53.6–83.6 mm total battle travel!), 45° vaulted zero-sag channels, and single top key bay.",
            color="#c88830",
            motion="hold_a",
            asm=grip_a_asm,
            prt=to_print_orientation(grip_b_canon, "grip"),
            plate=3,
        ),
        dict(
            name="captive_grip_b",
            label="Captive Grip B",
            description="Player B full-length 45° dovetail grip (identical geometry to Grip A, mirrored 180°). Drops into closed frame cleanly regardless of Player A's reach setting (90, 85, 80, or 75 mm!).",
            color="#3a73b8",
            motion="hold_b",
            asm=grip_b_asm,
            prt=to_print_orientation(grip_b_canon, "grip"),
            plate=3,
        ),
        dict(
            name="reach_lock_key_a",
            label="4-Way Lock Key A",
            description="Solid flat-printed PETG shear block (12.4 mm body, 7.4 mm flush offset lugs) for Player A. Flip/rotate for 90 / 85 / 80 / 75 mm reach with zero ghost settings and 100% in-plane XY bending strength.",
            color="#e2a84b",
            motion="key_a",
            asm=key_a_asm,
            prt=to_print_orientation(key_b_canon, "key"),
            plate=3,
        ),
        dict(
            name="reach_lock_key_b",
            label="4-Way Lock Key B",
            description="Solid flat-printed PETG shear block for Player B (identical geometry to Key A). Protruding inactive lug acts as an ergonomic finger-pull handle safely below and behind the crimp bar.",
            color="#6ca0e0",
            motion="key_b",
            asm=key_b_asm,
            prt=to_print_orientation(key_b_canon, "key"),
            plate=3,
        ),
    ]

    print("Exporting assembly and print STLs...")
    stl_audits = {"assembly": {}, "print": {}}
    model_parts = []
    for sp in parts_spec:
        asm_path = asm_dir / f"{sp['name']}.stl"
        prt_path = prt_dir / f"{sp['name']}.stl"
        export_stl(sp["asm"], str(asm_path))
        export_stl(sp["prt"], str(prt_path))
        if "prt_no_ears" in sp:
            export_stl(sp["prt_no_ears"], str(prt_dir / f"{sp['name']}_no_ears.stl"))
        stl_audits["assembly"][sp["name"]] = audit_stl_file(asm_path, is_print=False)
        stl_audits["print"][sp["name"]] = audit_stl_file(prt_path, is_print=True)
        model_parts.append(
            dict(
                name=sp["name"],
                label=sp["label"],
                description=sp["description"],
                color=sp["color"],
                motion=sp["motion"],
                plate=sp["plate"],
                assembly_stl=f"assembly/{sp['name']}.stl",
                print_stl=f"print/{sp['name']}.stl",
                volume_cm3=stl_audits["assembly"][sp["name"]]["volume_cm3"],
                mass_petg_solid_g=stl_audits["assembly"][sp["name"]]["mass_petg_solid_g"],
                print_size_mm=stl_audits["print"][sp["name"]]["size_mm"],
            )
        )

    hw_dir = ROOT / "hardware"
    if hw_dir.exists():
        shutil.rmtree(hw_dir)
    hw_dir.mkdir(parents=True)
    hw_meta = dict(
        screw=("M6 x 30 Socket-Head Cap Screw", "#c9ced6"),
        washer=("M6 Flat Washer (under head)", "#9aa2ad"),
        nutwasher=("M6 Flat Washer (in front of nut)", "#9aa2ad"),
        nut=("M6 Nyloc Nut", "#aeb5bf"),
    )
    model_hardware = []
    for h in hardware:
        export_stl(h["solid"], str(hw_dir / f"m6_{h['name']}.stl"))
        model_hardware.append(dict(
            name=f"m6_{h['name']}", label=f"{hw_meta[h['kind']][0]} #{h['name'].split('_')[1]}", color=hw_meta[h["kind"]][1], kind=h["kind"],
            motion=h["motion"], insert_dir_y=h["insert_dir_y"], assembly_stl=f"hardware/m6_{h['name']}.stl",
        ))

    # Seam test coupon: just the two mating seam bosses of one half (about 1 h, 45 g) to check screw, washer, nut and
    # tongue fit before printing the full halves. The two blocks mate when one is turned 180 deg.
    xi, xo = P["seam_boss_x_mm"]
    cy0, cy1 = -P["tongue_len_mm"] - 1.0, P["seam_boss_y_mm"] + 1.0
    blk_head = frame_b ^ box(xi - 0.6, xo + 1.0, cy0, cy1, -1.0, P["seam_boss_top_z_mm"] + 1.0)
    blk_nut = frame_b ^ box(-xo - 1.0, -xi + 0.6, cy0, cy1, -1.0, P["seam_boss_top_z_mm"] + 1.0)
    coupon = blk_head.translate([-(xi - 0.6) + 3.0, 0.0, 0.0]) + blk_nut.translate([(xi - 0.6) - 3.0, 0.0, 0.0])
    coupon_path = prt_dir / "seam_test_coupon.stl"
    export_stl(to_print_orientation(coupon, "frame"), str(coupon_path))
    coupon_audit = audit_stl_file(coupon_path, is_print=True)
    print("  coupon:", {k: coupon_audit[k] for k in ("watertight","components","steep_overhang_gt46deg_mm2","floating_islands","size_mm","volume_cm3")})
    assert coupon_audit["watertight"] and coupon_audit["components"] == 2 and coupon_audit["steep_overhang_gt46deg_mm2"] < 5.0 and coupon_audit["floating_islands"] == 0
    coupon_fit = overlap(blk_head, blk_nut.rotate([0.0, 0.0, 180.0]))
    assert coupon_fit < 1e-4, f"coupon blocks do not mate: {coupon_fit}"

    print("Running exhaustive STL, clearance, bolted-seam, 16-config, and anti-ghost verification...")
    checks = {"passed": True, "stl_audits": stl_audits, "clearances_mm": {}, "seam": {}, "matrix_16_configs": [], "anti_ghost": {}, "drop_in_all_4_reaches": []}

    for grp in ("assembly", "print"):
        for name, a in stl_audits[grp].items():
            assert a["binary_size_exact"], f"{grp}/{name} bad STL size"
            assert a["watertight"], f"{grp}/{name} NOT watertight"
            assert a["winding_consistent"], f"{grp}/{name} winding inconsistent"
            assert a["components"] == 1, f"{grp}/{name} components={a['components']}"
            assert a["zero_area_faces"] == 0, f"{grp}/{name} zero-area faces"
            assert a["manifold_status"].replace(" ", "").lower().endswith("noerror"), f"{grp}/{name} manifold error"
            if grp == "print":
                assert a["z_min_mm"] == 0.0, f"print/{name} z_min={a['z_min_mm']}"
                assert a["floating_islands"] == 0, f"print/{name} floating_islands={a['floating_islands']}"
                assert a["steep_overhang_gt46deg_mm2"] < 5.0, f"print/{name} steep_oh={a['steep_overhang_gt46deg_mm2']}"
                assert a["fits_256_bed_with_5mm_margin"], f"print/{name} size={a['size_mm']}"

    frame_full = frame_a + frame_b
    c = checks["clearances_mm"]
    c["seam_a_to_b_seated_overlap_mm3"] = round(overlap(frame_a, frame_b), 6)
    c["seam_tongue_x_play"] = free_travel(frame_a, frame_b, [1, 0, 0], 2.0)
    c["seam_tongue_z_play_a_up"] = free_travel(frame_a, frame_b, [0, 0, 1], 2.0)
    c["seam_tongue_z_play_a_down"] = free_travel(frame_a, frame_b, [0, 0, -1], 2.0)
    c["seam_faces_gap_when_bolted_y"] = free_travel(frame_a, frame_b, [0, 1, 0], 2.0)
    c["sled_to_frame_x_pos"] = free_travel(sled_asm, frame_full, [1, 0, 0], 2.0)
    c["sled_to_frame_z_down"] = free_travel(sled_asm, frame_full, [0, 0, -1], 2.0)
    c["sled_to_frame_z_up"] = free_travel(sled_asm, frame_full, [0, 0, 1], 2.0)
    c["grip_b_to_sled_x_pos"] = free_travel(grip_b_asm, sled_asm, [1, 0, 0], 2.0)
    c["grip_b_to_sled_z_down"] = free_travel(grip_b_asm, sled_asm, [0, 0, -1], 2.0)
    c["grip_b_to_sled_z_up_dovetail_capture"] = free_travel(grip_b_asm, sled_asm, [0, 0, 1], 3.0)
    c["grip_b_to_frame_x_pos"] = free_travel(grip_b_asm, frame_full, [1, 0, 0], 3.0)
    c["key_b_to_grip_y_pos"] = free_travel(key_b_asm, grip_b_asm, [0, 1, 0], 2.0)
    c["key_b_to_grip_y_neg"] = free_travel(key_b_asm, grip_b_asm, [0, -1, 0], 2.0)
    c["key_b_to_sled_y_pos"] = free_travel(key_b_asm, sled_asm, [0, 1, 0], 2.0)
    c["key_b_to_sled_y_neg"] = free_travel(key_b_asm, sled_asm, [0, -1, 0], 2.0)
    c["key_b_to_sled_z_down"] = free_travel(key_b_asm, sled_asm, [0, 0, -1], 2.0)
    print("  Measured clearances (mm):", json.dumps(c, indent=2))
    assert c["seam_a_to_b_seated_overlap_mm3"] < 1e-4
    assert 0.20 <= c["seam_tongue_x_play"] <= 0.30
    assert 0.28 <= c["seam_tongue_z_play_a_up"] <= 0.42 and 0.28 <= c["seam_tongue_z_play_a_down"] <= 0.42
    assert c["seam_faces_gap_when_bolted_y"] <= 0.01, "boss pads must touch when the screws are tight"
    assert c["sled_to_frame_x_pos"] >= 0.45 and c["sled_to_frame_z_down"] >= 0.35
    assert 0.35 <= c["sled_to_frame_z_up"] <= 0.70
    assert c["grip_b_to_sled_x_pos"] >= 0.35 and 0.45 <= c["grip_b_to_sled_z_up_dovetail_capture"] <= 0.85
    assert c["key_b_to_grip_y_pos"] >= 0.25 and c["key_b_to_sled_y_pos"] >= 0.25

    # Assembly: bare sled parked inside Half B, Half A slides in along Y on the table until the pads touch
    sled_parked = sled_asm.translate([0.0, P["palm_front_y_mm"] - P["sled_length_mm"] / 2.0 - 0.1, 0.0])
    slide_ov = max(overlap(frame_a.translate([0.0, -float(dy), 0.0]), frame_b + sled_parked) for dy in np.linspace(0.0, 20.0, 41))
    assert slide_ov < 1e-4, f"Half A collided while sliding onto Half B over the parked sled: {slide_ov}"

    # Hardware: every screw / washer / nut sits in clearance, screws insert along their axis, nuts drop in from the top
    hw = {h["name"]: h["solid"] for h in hardware}
    hw_all = union_all(list(hw.values()))
    hw_seated = {k: round(overlap(v, frame_full), 6) for k, v in hw.items()}
    assert max(hw_seated.values()) < 1e-4, f"Hardware interferes with the frame: {hw_seated}"
    seat = P["bolt_head_seat_y_mm"]
    screw_ins = nut_drop = tool_ov = 0.0
    nut_spin, nut_pull = 1e9, 0.0
    for i, bx in enumerate(P["bolt_x_mm"], start=1):
        screw_ins = max(screw_ins, max(overlap((hw[f"screw_{i}"] + hw[f"washer_{i}"]).translate([0.0, float(dy), 0.0]), frame_full) for dy in np.linspace(0.0, 44.0, 45)))
        for part in (f"nut_{i}", f"nutwasher_{i}"):
            nut_drop = max(nut_drop, max(overlap(hw[part].translate([0.0, 0.0, float(dz)]), frame_full) for dz in np.linspace(0.0, 16.0, 33)))
        # Room behind the counterbore for the screw plus a hex key: nothing of the frame on the screw axis for 55 mm
        tool_ov = max(tool_ov, overlap(cyl_y(11.0, seat + 0.5, seat + 55.0, bx, P["bolt_z_mm"], seg=32), frame_full))
        # Nut cannot spin in its slot (one hex key is enough); washer + nut cannot pull through the wall
        spun = hw[f"nut_{i}"].translate([-bx, 0.0, -P["bolt_z_mm"]]).rotate([0.0, 30.0, 0.0]).translate([bx, 0.0, P["bolt_z_mm"]])
        nut_spin = min(nut_spin, overlap(spun, frame_full))
        nut_pull = max(nut_pull, free_travel(hw[f"nutwasher_{i}"], frame_full, [0, 1, 0], 2.0))
    assert screw_ins < 1e-4 and nut_drop < 1e-4, f"Hardware insertion blocked: screw={screw_ins}, nut/washer={nut_drop}"
    assert tool_ov < 1e-4, f"Hex-key access lane blocked: {tool_ov}"
    assert nut_spin > 1.0 and nut_pull <= 0.01, f"Nut not captive: spin={nut_spin}, pull={nut_pull}"
    # The sled still bridges the seam at every playing position (as in v21)
    wa90 = win_travel(54.0)
    lock_center = overlap(frame_a.translate([0.0, 0.0, 5.0]), sled_asm)
    lock_win90 = overlap(frame_a.translate([0.0, 0.0, 5.0]), sled_asm.translate([0.0, +wa90, 0.0]))
    hw_vs_moving = max(
        overlap(hw_all, (sled_asm + grip_a_asm + grip_b_asm + key_a_asm + key_b_asm).translate([0.0, float(dy), 0.0]))
        for dy in (-wa90, 0.0, +wa90)
    )
    assert hw_vs_moving < 1e-6
    # Seam pad contact area (both bosses, measured 0.05 mm behind the seam plane)
    pad = frame_b ^ box(-140.0, 140.0, 0.0, 0.1, -1.0, 60.0)
    pad_area = float(pad.volume()) / 0.1
    checks["seam"] = dict(
        identical_halves=True,
        screws="2 x M6 x 30 socket-head cap (ISO 4762)", nuts="2 x M6 nyloc (DIN 985) or plain hex", washers="4 x M6 flat (2 under heads, 2 in front of nuts)",
        screw_x_positions_mm=[-x for x in reversed(P["bolt_x_mm"])] + P["bolt_x_mm"],
        test_coupon=dict(file="print/seam_test_coupon.stl", size_mm=coupon_audit["size_mm"], volume_cm3=coupon_audit["volume_cm3"], blocks_mate_overlap_mm3=round(coupon_fit, 6)),
        thread_past_nut_mm=round(P["bolt_thread_past_nut_mm"], 2),
        seam_pad_contact_area_mm2=round(pad_area, 1),
        bare_sled_park_clearance_mm=round(P["sled_park_clearance_mm"], 3),
        slide_together_max_overlap_mm3=round(slide_ov, 6),
        hardware_seated_overlap_mm3=hw_seated,
        screw_insertion_max_overlap_mm3=round(screw_ins, 6),
        nut_drop_in_max_overlap_mm3=round(nut_drop, 6),
        hex_key_lane_55mm_overlap_mm3=round(tool_ov, 6),
        nut_anti_rotation_interference_mm3=round(nut_spin, 2),
        sled_bridge_at_center_mm3=round(lock_center, 1),
        sled_bridge_at_reach90_win_mm3=round(lock_win90, 1),
    )
    print("  Bolted seam:", json.dumps(checks["seam"], indent=2))

    # All 16 (4 x 4) Reach Configs (48 poses)
    for ra in P["reach_mm"]:
        ra_i = int(ra)
        ga = pose_grip_for_reach(grip_b_canon, ra_i, sign=-1)
        ka = pose_key_for_reach(key_b_canon, ra_i, sign=-1)
        wa = win_travel(REACH_KEY_SPEC[ra_i]["hp"])
        for rb in P["reach_mm"]:
            rb_i = int(rb)
            gb = pose_grip_for_reach(grip_b_canon, rb_i, sign=+1)
            kb = pose_key_for_reach(key_b_canon, rb_i, sign=+1)
            wb = win_travel(REACH_KEY_SPEC[rb_i]["hp"])
            row = dict(reach_a=ra_i, reach_b=rb_i, win_a_mm=round(wa, 3), win_b_mm=round(wb, 3), total_travel_mm=round(wa + wb, 3), max_overlap_mm3=0.0)
            for dy in (0.0, -(wa - 0.05), +(wb - 0.05)):
                bodies = [frame_a, frame_b, sled_asm.translate([0, dy, 0]), ga.translate([0, dy, 0]), gb.translate([0, dy, 0]), ka.translate([0, dy, 0]), kb.translate([0, dy, 0])]
                for i in range(len(bodies)):
                    for j in range(i + 1, len(bodies)):
                        row["max_overlap_mm3"] = max(row["max_overlap_mm3"], round(overlap(bodies[i], bodies[j]), 6))
            assert row["max_overlap_mm3"] < 1e-3, f"Collision in {ra_i}/{rb_i}: {row}"
            checks["matrix_16_configs"].append(row)
    print(f"  All 16 reach configs (48 poses) verified: max_overlap = {max(r['max_overlap_mm3'] for r in checks['matrix_16_configs']):.6f} mm3")

    # Anti-ghost scan (every 1.0 mm across entire sled half)
    valid_found, ghost_found = [], []
    z_mid = 0.5 * (P["sled_track_top_z_mm"] + 0.2 + P["grip_deck_top_z_mm"])
    for r_cfg in (90, 85, 80, 75):
        sp = REACH_KEY_SPEC[r_cfg]
        k0 = key_b_canon
        if sp["flip_x"]:
            k0 = k0.translate([0, 0, -z_mid]).rotate([0, 180, 0]).translate([0, 0, z_mid])
        if sp["rot_z180"]:
            k0 = k0.rotate([0, 0, 180])
        for hp_t in range(48, 76):
            ov = overlap(k0.translate([0.0, hp_t + P["grip_bay_center_y_mm"], 0.0]), sled_asm)
            if ov < 1e-3:
                if abs(hp_t - sp["hp"]) < 0.01:
                    valid_found.append((r_cfg, hp_t))
                else:
                    ghost_found.append((r_cfg, hp_t, ov))
    assert len(valid_found) == 4 and len(ghost_found) == 0, f"Ghost settings: {ghost_found}"
    checks["anti_ghost"] = dict(valid_drop_ins=valid_found, ghost_drop_ins=ghost_found)
    print("  Anti-ghost check:", checks["anti_ghost"])

    # Verify Grip B drops straight into closed frame at ALL 4 settings of Grip A (90, 85, 80, AND 75!)
    for ra_i in (90, 85, 80, 75):
        wa = win_travel(REACH_KEY_SPEC[ra_i]["hp"])
        sled_a = sled_asm.translate([0.0, -wa, 0.0])
        sled_b_tip = P["sled_length_mm"] / 2.0 - wa
        drop_y = (sled_b_tip + 5.0) - P["grip_tail_y_mm"]
        dov = max(overlap(grip_b_canon.translate([0.0, drop_y, float(dz)]), frame_full + sled_a) for dz in np.linspace(0.0, 25.0, 26))
        sov = max(overlap(grip_b_canon.translate([0.0, float(yt), 0.0]), frame_full + sled_a) for yt in np.linspace(54.0 - wa, drop_y, 18))
        assert dov < 1e-4 and sov < 1e-4, f"Grip B drop/slide failed when A at {ra_i}: {dov}, {sov}"
        checks["drop_in_all_4_reaches"].append(dict(grip_a_reach=ra_i, drop_overlap_mm3=round(dov, 6), slide_overlap_mm3=round(sov, 6)))
    print("  Grip B drop-in & slide-on verified for ALL 4 settings of Grip A (90/85/80/75)!")

    model_json = dict(
        version=P["version"],
        title="Crimp Battle v22 — Bolt-Together Edition (2 x M6 Screws, Identical Frame Halves)",
        parameters=P,
        reach_key_spec=REACH_KEY_SPEC,
        hold_positions_mm=P["hold_positions_mm"],
        hold_defaults=P["hold_defaults"],
        reach_mm=P["reach_mm"],
        win_travel_by_reach_mm=P["win_travel_by_reach_mm"],
        travel_each_mm=round(P["travel_each_mm"], 3),
        travel_total_mm=round(P["travel_total_mm"], 3),
        dimensions_mm=[P["frame_overall_width_mm"], P["frame_length_mm"], P["frame_max_height_mm"]],
        parts=model_parts,
        hardware=model_hardware,
        bill_of_hardware=[
            dict(qty=2, item="M6 x 30 mm socket-head cap screw", standard="ISO 4762 / DIN 912", note="M6 x 35 also fits; any M6 machine screw with a head up to 12 mm works"),
            dict(qty=2, item="M6 nyloc nut", standard="ISO 10511 / DIN 985", note="plain M6 hex nuts (DIN 934) also fit, but need re-snugging"),
            dict(qty=4, item="M6 flat washer", standard="ISO 7089 / DIN 125", note="12 mm outside diameter; 2 under the screw heads, 2 in the grooves in front of the nuts"),
        ],
        tools=["5 mm hex key"],
    )
    (ROOT / "model.json").write_text(json.dumps(model_json, indent=2), encoding="utf-8")
    (ROOT / "checks.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
    print("\nSUCCESS! All v22 CAD exports and measured checks PASSED!")


if __name__ == "__main__":
    main()
