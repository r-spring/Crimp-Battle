"""Crimp Battle v22 — Bolt-Together Edition (mm).

The v21 game with a bolted frame. The printed hook-and-socket seam is replaced by a butt joint
that uses ordinary hardware-store fasteners:

  2 x M5 x 30 mm Allen bolts (socket-head cap screws, ISO 4762 / DIN 912)
  2 x M5 nyloc nuts (ISO 10511 / DIN 985); plain M5 hex nuts (ISO 4032 / DIN 934) also fit
  4 x M5 flat washers (ISO 7089 / DIN 125): one under each bolt head, one under each nut

The two frame halves are now ONE identical part printed twice (each half is the other rotated
180 deg about Z). The bolts lie hidden inside the side rails, so nothing stands out at the joint: one rail
of every half has a trough for the bolt and the Allen key on its underside, the other a slot for the nut. The bolt runs
through closed holes from the trough to the nut. Two tongues and two sockets under the channel floor line the halves up.

How it is held: forearm on the table, palm on the 45-deg block, four fingertips over the crimp bar, thumb pad on the
wrist side of the wing. cad/hand_fit.py poses a jointed hand on this CAD to see which hands suit which reach setting.
  Reach = rear (wrist) edge of the palm block to the pulling face of the crimp bar.
How it is won: nothing stops the slide on its way. It runs until the nose of the winner's grip meets the wall of that
player's own palm block. The game is as short as it can be: two grips set to XL touch each other on the centre line.

Fits any 256 x 256 x 256 mm printer in 3 plates, zero supports:
  Plate 1: Frame Half (189 x 145 x 40 mm)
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
    hull_pts,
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
    # Printed walls and infill per part; the strength figures in verify_math.py count on these
    print_walls_infill=dict(frame=[5, 0.25], sled=[6, 0.40], grip=[12, 0.40], key=[12, 0.40]),
    layer_height_mm=0.2,
    # Two-piece frame, 189 mm across the thumb wings, 274 mm assembled
    frame_length_mm=274.0,           # Y in [-137.0, +137.0]: short enough that two XL grips touch on the centre line
    frame_main_width_mm=122.0,       # |X| <= 61.0 -> 14.5 mm solid lower walls
    frame_max_height_mm=40.0,        # Exact 200 layers; 1.0 mm above the 39.0 crimp bar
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
    palm_nominal_slope_mm=30.0,      # The palm lies against this slope with the wrist down at the table; run = rise = 21.2 mm
    palm_crest_radius_mm=4.0,
    palm_wrist_radius_mm=6.0,
    # Thumb wings: curved wall off each rear corner, swept forward, with a diagonal brace behind it. The forearm lies on
    # the table, so the thumb lies beside the palm block, low against the wrist-facing side of the wall.
    # Seen from above this is the v21 wing at 60 %, shrunk toward the corner where it leaves the palm block, so the face
    # the thumb presses on has stayed where it was (within 2 mm). The height is not scaled: the thumb needs all of it.
    thumb_scale=0.60,
    thumb_full_out_mm=56.0,          # At 100 %: how far the wing stands out from the side of the frame,
    thumb_full_width_mm=13.0,        # the width of the wall and of the brace,
    thumb_full_sweep_mm=16.0,        # how much further forward the tip is than the palm block's rear edge,
    thumb_full_root_y_mm=[44.0, 66.0],  # and where the brace meets the rail, from the rear edge
    thumb_wall_height_mm=17.0,
    thumb_wall_edge_radius_mm=3.0,   # 3 mm rolled top edge, square at the bed
    thumb_brace_root_height_mm=18.0,
    thumb_fillet_radius_mm=4.0,
    # Bolted butt seam: 2 x M5 x 30 bolts lie hidden in the side rails, one per side, and pull the rail ends of the two
    # identical halves face to face. Washer and nut drop into a slot from below. The bolt is laid into a trough on the other
    # half and pushed through closed holes in both rail ends. Nothing stands out past the rails.
    seam_pad_inner_x_mm=47.2,        # The rail ends touch from here outward, 0.70 mm off the channel: they never pinch the sled;
    seam_pad_lip_xz_mm=[42.5, 14.2], # above the guide lip from here
    seam_face_relief_mm=0.25,        # The rest of the seam faces stands back 0.25/half
    seam_bed_chamfer_mm=0.8,
    seam_edge_chamfer_mm=0.6,        # Top and outer edges of the seam: the joint shows as one fine groove
    seam_mouth_relief_mm=0.6,
    bolt_thread="M5",                # M5 leaves twice the plastic beside the nut that M6 would: a stiff nyloc nut cannot crack the rail
    bolt_nominal_d_mm=5.0,
    bolt_length_mm=30.0,             # Under-head length; M5 x 35 also fits
    bolt_x_mm=[53.0],                # One bolt per side; the wall outside the nut is 3.8 mm thick, to the channel it is 2.3 mm
    bolt_z_mm=6.55,                  # Height of the bolt axis at the seam
    bolt_tilt_deg=6.0,               # The head lies lower than the nut, so the long arm of the Allen key can swing under the frame
    bolt_hole_d_mm=5.6,              # Closed hole through both rail ends
    bolt_head_seat_y_mm=10.0,        # Head washer seats 10 mm back from the seam, measured along the bolt like all lengths below
    bolt_head_d_mm=8.5,
    bolt_head_h_mm=5.0,
    bolt_hex_key_mm=4.0,
    bolt_hex_depth_mm=2.5,
    washer_od_mm=10.0,
    washer_id_mm=5.3,
    washer_t_mm=1.0,
    washer_slot_y_mm=1.5,            # Groove right behind the nut-side wall: the washers spread the load into the PETG
    washer_slot_x_mm=10.4,
    nut_af_mm=8.0,                   # M5 hex nut across flats
    nut_t_mm=5.0,                    # Nyloc DIN 985 = 5.0 (modelled); DIN 934 = 4.0 and ISO 4032 = 4.7 also fit
    nut_wall_y_mm=10.0,              # Solid wall between the seam and the nut-side washer
    nut_slot_y_mm=5.4,
    nut_slot_x_mm=8.35,              # Two flats against the sides of the slot: the nut cannot turn
    bolt_end_pocket_y_mm=25.5,       # Hole for the bolt tip behind the nut (30 or 35 mm bolts)
    trough_w_mm=10.4,                # The bolt lies in here with its washer on; then the short arm of the 4 mm Allen key,
    trough_end_y_mm=54.0,            # 20 to 29 mm long, also with the bolt only just reaching the nut
    key_swing_y_mm=[28.0, 54.6],     # Long arm: swings in a hollow under the rail that widens at 45 deg
    key_swing_x_mm=[43.0, 60.0],     # its width at the bed; 1 mm of rail stays on the outside
    pocket_bed_chamfer_mm=0.4,
    pocket_roof_clear_mm=0.25,       # At least this much between the hardware and the short bridges above it
    tongue_x_mm=[38.0, 22.0],        # Alignment tongues under the channel floor: one on each side of every half, next to a socket
    tongue_w_mm=6.0,
    tongue_shoulder_z_mm=0.7,        # Vertical sides to Z 0.7, then a 45-deg gable to Z 3.7
    tongue_len_mm=8.0,
    tongue_fit_mm=0.25,              # Clearance per face in the socket
    tongue_tip_clear_mm=0.6,
    # Centre arrows: the sled is centred when its arrowheads meet the arrows on the frame, tip to tip. They stand 2 mm
    # proud with bevelled edges, so they show and can be felt in the colour of the part. Each tip rises at 45 deg: the
    # grips pass over the frame arrows during a pull. The sled arrows fit between two grips at L (10 mm apart). A grip at XL
    # covers its half of them; its own edge is then the centre line.
    arrow_height_mm=2.0,
    arrow_bevel_mm=0.6,
    arrow_frame_tip_x_mm=42.3,       # The tip carries on the 45-deg chamfer of the rail, right at the edge of the channel
    arrow_frame_head_mm=[9.5, 6.5],  # Length, half width
    arrow_frame_shaft_mm=[6.4, 2.8], # Ends 0.8 mm before the bevel along the outside of the rail
    arrow_sled_tip_x_mm=33.8,        # On the outer tracks, pointing out
    arrow_sled_head_mm=[10.0, 4.5],
    arrow_sled_bar_x_mm=[5.0, 12.4], # Bar across the centre tracks: the shaft of the double arrow
    arrow_sled_bar_half_y_mm=1.8,
    pad_pocket_diameter_mm=16.0,
    pad_pocket_depth_mm=0.8,
    brim_ear_diameter_mm=12.0,
    brim_ear_height_mm=0.2,
    # Monolithic Sled (continuous 45-deg side flanges, no bayonet cutouts)
    sled_length_mm=114.0,            # Y in [-57.0, +57.0]: at least 42 mm of dovetail under the grip, even at reach 75
    sled_bottom_z_mm=6.4,
    sled_bed_chamfer_mm=0.4,
    sled_deck_top_z_mm=12.4,         # 6.0 mm solid unbroken floor
    sled_dovetail_top_z_mm=14.4,     # 2.0 x 45-deg dovetail undercut (12.4..14.4)
    sled_pocket_floor_z_mm=15.0,     # 2.6 mm unbroken base above deck -> all 8 dovetail flanks stay whole
    sled_track_top_z_mm=19.8,        # 7.4 mm tall tracks, 4.8 mm pocket depth
    sled_body_width_mm=81.6,         # |X| = 40.8
    sled_flange_outer_x_mm=45.8,     # 0.70 mm/side clearance to 46.5 lower channel
    sled_flange_tip_top_z_mm=8.6,    # Continuous 2.2 mm vertical outer edge + 45-deg bevel to (42.0, 12.4)
    track_c_x_mm=[2.2, 15.2],        # Twin center spine ribs: 2 x 13.0 = 26.0 mm
    track_o_x_mm=[19.0, 30.8],       # Outer lock tracks: 2 x 11.8 = 23.6 mm
    side_rib_x_mm=[30.8, 36.4],      # Unbroken outer side ribs: 2 x 5.6 = 11.2 mm
    pocket_c_y_mm=22.0,              # Center pocket (XL & M): 31 mm outboard wall
    pocket_o_y_mm=27.0,              # Outer pocket (L & S): 26 mm outboard wall
    pocket_width_y_mm=8.0,           # 7.4 mm lug + 0.30 mm/face PETG clearance
    # Captive Full-Dovetail Grip (1 key bay)
    grip_bottom_z_mm=12.6,           # Print bed plane
    grip_bed_chamfer_mm=0.4,
    grip_flare_z0_mm=20.2,           # Clears Z=20.0 frame guide top
    grip_deck_top_z_mm=25.0,
    crimp_top_z_mm=39.0,             # 14 mm finger ledge: the whole fingertip pad bears on it
    crimp_width_mm=88.0,             # |X| <= 44.0; four fingers of a 95th-percentile man need about 86 mm
    crimp_front_local_y_mm=-6.0,     # Pulling face; reach is measured to here
    crimp_depth_mm=10.0,             # local Y in [-6.0, +4.0]
    crimp_height_mm=14.0,
    crimp_plan_radius_mm=3.0,
    crimp_top_radius_mm=3.0,
    crimp_root_fillet_mm=1.5,
    # The 15 mm nose of the v21 grip: it meets the wall of the palm block at the win and keeps the bar 17 mm off it
    grip_nose_y_mm=21.0,
    grip_nose_chamfer_mm=3.0,
    grip_groove_end_y_mm=5.5,        # Solid from here to the nose; at XL the sled reaches 4.0
    grip_tail_y_mm=-53.0,            # local Y in [-53.0, +21.0] -> 74.0 mm long, 8.0 mm wall behind the key
    grip_tail_chamfer_mm=1.0,        # Two XL grips leave a small V-groove where they meet: the centre line
    grip_bay_center_y_mm=-36.0,      # local Y in [-45.0, -27.0]
    grip_bay_width_y_mm=18.0,
    grip_bay_half_x_mm=31.2,
    grip_central_web_half_x_mm=1.8,
    grip_inner_leg_x_mm=[15.6, 18.6],
    grip_outer_neck_x_mm=[36.8, 40.4],
    # 4-Way Reversible Flat-Printed Solid Lock Key
    key_body_y_mm=17.4,
    key_lug_y_mm=7.4,
    key_lug_offset_mm=5.0,           # Flipping the key moves the grip one size (5 mm); turning it moves two sizes
    key_lug_z_mm=4.6,                # Z 15.4..20.0 (0.4 mm floor clearance above 15.0)
    key_body_z_mm=5.0,               # Z 20.0..25.0 inside Grip bay
    key_c_lug_x_mm=[2.6, 14.8],      # 24.4 mm
    key_o_lug_x_mm=[19.4, 30.4],     # 22.0 mm
    key_shank_half_x_mm=30.8,
    key_detent_bump_mm=0.20,
    key_edge_chamfer_mm=0.4,
    # Sizes: reach is measured from the rear (wrist) edge of the palm block to the pulling face of the bar. S leaves a pull of
    # 27 mm to the wall. From there the bar moves out 5 mm for every 10 mm of hand, which holds every hand the same way.
    # hand_fit.py checks the sizes with a jointed 3D hand.
    size_names=["XL", "L", "M", "S"],
    reach_mm=[90.0, 85.0, 80.0, 75.0],
    hold_positions_mm=[53.0, 58.0, 63.0, 68.0],
    longest_hand_mm=[200.0, 190.0, 180.0, 170.0],  # Wrist crease to middle fingertip; one size covers the hands up to here
    shortest_hand_mm=160.0,              # Shorter hands play at S too, but the bar slips from their fingers sooner
    hold_defaults=dict(a=58.0, b=58.0),  # Default L / L (reach 85)
)

# Derived parameters (never duplicated!)
_ang = math.radians(P["palm_pitch_deg"])
P["palm_rear_y_mm"] = P["frame_length_mm"] / 2.0                 # 137.0
P["palm_depth_mm"] = P["palm_nominal_slope_mm"] * math.cos(_ang)  # 21.2: rear (wrist) edge to front wall; reach is measured from the rear edge
P["palm_front_y_mm"] = P["palm_rear_y_mm"] - P["palm_depth_mm"]  # 115.8: the wall the winner's grip lands on
P["thumb_outer_x_mm"] = P["frame_main_width_mm"] / 2.0 + P["thumb_scale"] * P["thumb_full_out_mm"]  # 94.6
P["thumb_wall_thickness_mm"] = P["thumb_scale"] * P["thumb_full_width_mm"]                          # 7.8
P["frame_overall_width_mm"] = 2.0 * P["thumb_outer_x_mm"]                                           # 189.2
# Stack-up along the bolt, from the seam
P["bolt_tip_y_mm"] = P["bolt_length_mm"] - P["washer_t_mm"] - P["bolt_head_seat_y_mm"]                      # 19.0 with washer
P["bolt_thread_past_nut_mm"] = P["bolt_tip_y_mm"] - (P["nut_wall_y_mm"] + P["washer_t_mm"] + P["nut_t_mm"])  # 3.0 mm
assert P["bolt_thread_past_nut_mm"] >= 2.0, "bolt too short to fully engage a nyloc nut"
assert P["bolt_length_mm"] + 5.0 - P["bolt_head_seat_y_mm"] <= P["bolt_end_pocket_y_mm"], "bolt tip bottoms out"
# Height of the 45-deg slope line at the front wall (before the crest is rounded) and at the rear edge
P["palm_virtual_apex_z_mm"] = P["frame_max_height_mm"] + P["palm_crest_radius_mm"] * (1.0 / math.tan(_ang / 2.0) - 1.0)
P["palm_rear_top_z_mm"] = P["palm_virtual_apex_z_mm"] - P["palm_nominal_slope_mm"] * math.sin(_ang)
P["crimp_back_local_y_mm"] = P["crimp_front_local_y_mm"] + P["crimp_depth_mm"]  # +4.0
P["grip_length_mm"] = P["grip_nose_y_mm"] - P["grip_tail_y_mm"]  # 74.0

for _r, _hp in zip(P["reach_mm"], P["hold_positions_mm"]):
    assert abs(P["palm_rear_y_mm"] - (_hp + P["crimp_front_local_y_mm"]) - _r) < 1e-9, "reach does not match its hold position"


def win_travel(hp: float) -> float:
    """How far the slide runs from the centre until this player's grip meets the wall of the palm block."""
    return P["palm_front_y_mm"] - (hp + P["grip_nose_y_mm"])


P["win_travel_by_reach_mm"] = {str(int(r)): round(win_travel(hp), 3) for r, hp in zip(P["reach_mm"], P["hold_positions_mm"])}
P["finger_gap_at_win_mm"] = P["grip_nose_y_mm"] - P["crimp_back_local_y_mm"]  # 17.0: back of the bar to the palm wall
P["sled_park_clearance_mm"] = P["palm_front_y_mm"] - P["sled_length_mm"]      # 1.8: the bare sled pushed to the wall is clear of the seam
assert min(P["hold_positions_mm"]) + P["grip_tail_y_mm"] == 0.0, "two XL grips must touch on the centre line"
assert P["sled_park_clearance_mm"] >= 1.5
P["size_by_reach"] = {str(int(r)): n for r, n in zip(P["reach_mm"], P["size_names"])}

# Two pockets x two key rotations = four settings. hp = pocket - bay centre - lug offset
_off = P["key_lug_offset_mm"]
REACH_KEY_SPEC = {
    90: dict(track="C", pocket_y=P["pocket_c_y_mm"], flip_x=False, rot_z180=False, offset=+_off),
    85: dict(track="O", pocket_y=P["pocket_o_y_mm"], flip_x=True, rot_z180=False, offset=+_off),
    80: dict(track="C", pocket_y=P["pocket_c_y_mm"], flip_x=False, rot_z180=True, offset=-_off),
    75: dict(track="O", pocket_y=P["pocket_o_y_mm"], flip_x=True, rot_z180=True, offset=-_off),
}
REACHES = tuple(REACH_KEY_SPEC)
for _r, _sp in REACH_KEY_SPEC.items():
    _sp["hp"] = _sp["pocket_y"] - P["grip_bay_center_y_mm"] - _sp["offset"]
    _sp["size"] = P["size_by_reach"][str(_r)]
assert [_sp["hp"] for _sp in REACH_KEY_SPEC.values()] == P["hold_positions_mm"], "pockets / key do not give the listed reaches"
assert P["sled_length_mm"] / 2.0 - (max(P["hold_positions_mm"]) + P["grip_tail_y_mm"]) >= 35.0, "too little dovetail under the grip at the shortest reach"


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
# 1. TWO-PIECE FRAME: PALM BLOCKS, THUMB WINGS
# =====================================================================
def palm_profile(n: int = 14) -> list:
    """Palm block outline as (s, z), s = distance forward of the rear (wrist) edge."""
    depth = P["palm_depth_mm"]
    return fillet_pts([(0.0, 0.0), (depth, 0.0), (depth, P["palm_virtual_apex_z_mm"]), (0.0, P["palm_rear_top_z_mm"])],
                      [0.0, 0.0, P["palm_crest_radius_mm"], P["palm_wrist_radius_mm"]], n=n)


def thumb_scaled(out, forward) -> np.ndarray:
    """Points of the full-size wing (mm out from the side of the frame, mm forward of its rear edge) in (x, y) at the size it is made."""
    return np.stack([P["frame_main_width_mm"] / 2.0 + P["thumb_scale"] * np.asarray(out), P["palm_rear_y_mm"] - P["thumb_scale"] * np.asarray(forward)], axis=-1)


def thumb_wall_line(n: int = 28) -> np.ndarray:
    """Centreline of the +X, +Y thumb wall in (x, y), from inside the palm block to the tip. Also read by verify_math.py."""
    t = np.linspace(0.0, 1.0, n + 1)
    r = P["thumb_full_width_mm"] / 2.0
    return thumb_scaled(-9.0 + (P["thumb_full_out_mm"] - r + 9.0) * t, r + P["thumb_full_sweep_mm"] * t ** 1.85)


def thumb_brace_line(n: int = 20) -> np.ndarray:
    """Centreline of the brace, from the rail to the wall tip, arched outward."""
    u, r = np.linspace(0.0, 1.0, n + 1)[:, None], P["thumb_full_width_mm"] / 2.0
    tip = thumb_scaled(P["thumb_full_out_mm"] - r - 2.0, r + P["thumb_full_sweep_mm"] + 1.5)
    return (1 - u) ** 2 * thumb_scaled(-3.0, 56.0) + 2 * (1 - u) * u * thumb_scaled(23.0, 45.0) + u ** 2 * tip


def text_cs(label: str, cap_mm: float) -> CrossSection:
    """Bold capitals centred on the origin (letters without enclosed holes)."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath

    loops = [np.asarray(q)[:-1] for q in TextPath((0, 0), label, size=10, prop=FontProperties(family="DejaVu Sans", weight="bold")).to_polygons()]
    pts = np.concatenate(loops)
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    k = cap_mm / (hi[1] - lo[1])
    return CrossSection.batch_boolean([poly((q - 0.5 * (lo + hi)) * k) for q in loops], OpType.Add)


def build_thumb_wing() -> Manifold:
    """+X, +Y thumb wing: curved wall and brace with one rolled top edge, plus an 18 mm root block where the brace meets the rail."""
    hy, hx, hgt = P["palm_rear_y_mm"], P["frame_main_width_mm"] / 2.0, P["thumb_wall_height_mm"]

    def band(line: np.ndarray, width: float) -> tuple:
        """Both edges of a strip along a centreline."""
        tang = np.array([line[min(len(line) - 1, i + 1)] - line[max(0, i - 1)] for i in range(len(line))])
        tang /= np.linalg.norm(tang, axis=1)[:, None]
        side = np.stack([-tang[:, 1], tang[:, 0]], axis=1) * width / 2.0
        return line + side, line - side

    mid, r = thumb_wall_line(), P["thumb_wall_thickness_mm"] / 2.0
    ang = math.atan2(*(mid[-1] - mid[-2])[::-1])
    cap = [mid[-1] + r * np.array([math.cos(a), math.sin(a)]) for a in ang + math.pi / 2.0 - math.pi * np.arange(1, 16) / 16.0]
    rear, front = band(mid, 2.0 * r)
    left, right = band(thumb_brace_line(), 2.0 * r)
    plan = CrossSection.batch_boolean([poly([*rear, *cap, *front[::-1]]), poly([*left, *right[::-1]])], OpType.Add)
    plan = plan.offset(2.0, JoinType.Round, 2.0, 24).offset(-2.0, JoinType.Round, 2.0, 24).simplify(0.01)      # rounds the inside corners where the two meet
    plan = plan ^ poly([(46.0, hy - 78.0), (P["thumb_outer_x_mm"], hy - 78.0), (P["thumb_outer_x_mm"], hy), (46.0, hy)])
    # True circular-arc roll-over along the top edge, 0.2 mm per layer
    r_top, layer = P["thumb_wall_edge_radius_mm"], 0.2
    bits = [plan.extrude(hgt - r_top + 0.01)]
    for i in range(int(round(r_top / layer))):
        zm = (i + 0.5) * layer
        off = plan.offset(-(r_top - math.sqrt(r_top * r_top - zm * zm)), JoinType.Round, 2.0, 20).simplify(1e-5)
        bits.append(off.extrude(layer + 0.01).translate([0.0, 0.0, hgt - r_top + i * layer]))
    # Root block on the rail, and fillets in the corners where the block and the wall meet the rail
    root_h, fr, (x1, y0), (_, y1) = P["thumb_brace_root_height_mm"], P["thumb_fillet_radius_mm"], *(thumb_scaled(11.0, s) for s in P["thumb_full_root_y_mm"][::-1])
    bits.append(rounded_block(52.0, x1, y0, y1, -2.5, root_h, 2.5, seg=24) ^ box(50.0, x1 + 2.0, y0 - 2.0, y1 + 2.0, 0.0, root_h + 2.0))
    for cy, dy, top in ((y0, -1, root_h - 2.5), (y1, +1, root_h - 2.5), (hy - 2.0 * r, -1, hgt - r_top)):
        bits.append(box(hx - 0.5, hx + fr, min(cy, cy + dy * fr), max(cy, cy + dy * fr), 0.0, top) - cyl(2.0 * fr, top + 2.0, -1.0, hx + fr, cy + dy * fr, seg=24))
    return union_all(bits)


def build_full_frame_body() -> Manifold:
    W = P["frame_main_width_mm"]    # 122.0
    L = P["frame_length_mm"]        # 274.0
    R = P["frame_corner_radius_mm"]
    hx = W / 2.0                    # 61.0
    hy = L / 2.0                    # 137.0
    xl = P["channel_lower_width_mm"] / 2.0  # 46.5
    xu = P["channel_upper_width_mm"] / 2.0  # 41.3
    zf = P["floor_thickness_mm"]            # 6.0
    zl0 = P["guide_lip_z0_mm"]              # 8.6
    zl1 = P["guide_lip_z1_mm"]              # 13.8
    zt = P["guide_top_z_mm"]                # 20.0
    p_fy = P["palm_front_y_mm"]             # 115.8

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

    # 45-deg palm blocks (30 mm nominal slope, R4 crest at Z 40, R6 wrist edge)
    palm_prof = [(hy - ps, pz) for ps, pz in palm_profile()]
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

    end_b = palm_one + sym_x(build_thumb_wing())
    ends = end_b + end_mirror(end_b, -1)

    m = union_all([base_floor, walls, floor_fillet, ends])

    # Debossed reach marks on both rails: a tick at the pulling face of the bar and the size letter, upright for that player
    mark_cuts = []
    for name, hp in zip(P["size_names"], P["hold_positions_mm"]):
        yt = hp + P["crimp_front_local_y_mm"]      # 47, 52, 57, 62
        letters = text_cs(name, 4.0).rotate(180.0)  # Player B reads from +Y
        for sx in (-1, 1):
            tick = box(sx * 45.2 - 2.0, sx * 45.2 + 2.0, yt - 0.4, yt + 0.4, zt - 0.6, zt + 0.5)
            mark = tick + letters.translate([sx * 53.2, yt]).extrude(1.1).translate([0.0, 0.0, zt - 0.6])
            mark_cuts += [mark, end_mirror(mark, -1)]

    # 4 silicone anti-slip pad pockets under solid palm blocks (D=16, 0.8 mm deep)
    pad_y = hy - 14.0
    pads = [
        cyl(P["pad_pocket_diameter_mm"], P["pad_pocket_depth_mm"] + 0.1, -0.1, sx * 44.0, sy * pad_y, seg=32)
        for sx in (-1, 1)
        for sy in (-1, 1)
    ]
    m = m - union_all(mark_cuts + pads)
    return m


def along_bolt(solid: Manifold) -> Manifold:
    """From bolt coordinates (axis = Y, seam at 0, head toward +Y) to its place in the +X rail."""
    return solid.rotate([-P["bolt_tilt_deg"], 0.0, 0.0]).translate([P["bolt_x_mm"][0], 0.0, P["bolt_z_mm"]])


def bolt_axis_z(y: float) -> float:
    """Height of the bolt axis y mm from the seam, measured along the bolt."""
    return P["bolt_z_mm"] - math.sin(math.radians(P["bolt_tilt_deg"])) * y


def on_layer(z: float) -> float:
    """The next whole printed layer at or above z: roofs that end between two layers print ragged."""
    h = P["layer_height_mm"]
    return h * math.ceil(z / h - 1e-6)


def bolt_slot(w: float, y0: float, y1: float, side: float | None = None, roof_z: float | None = None) -> Manifold:
    """Slot along the bolt, open at the bottom. Its ends stand square to the bolt; its roof is level and prints without
    support: round over the bolt (or straight up to `side` above it), then 45 deg up to a ridge, or up to a short level
    bridge at `roof_z`. With a lead-in chamfer at the bed."""
    r, ch, x = w / 2.0, P["pocket_bed_chamfer_mm"], P["bolt_x_mm"][0]
    tilt, axis = math.radians(P["bolt_tilt_deg"]), bolt_axis_z(min(y0, y1))                 # the bolt at its highest in this slot
    if side is None:
        half, peak = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0.0, math.pi / 4.0, 9)], r * math.sqrt(2.0)
    else:
        half, peak = [(r, side)], side + r
    if roof_z is None:
        axis = on_layer(axis + peak) - peak
    flat = peak if roof_z is None else roof_z - axis
    half += [(0.0, peak)] if flat >= peak else [(peak - flat, flat)]
    outline = [(x + r, -30.0)] + [(x + q, axis + z) for q, z in half] + [(x - q, axis + z) for q, z in half[::-1] if q > 0.0] + [(x - r, -30.0)]
    slot = along_bolt(box(-w, w, y0, y1, -60.0, 60.0)) ^ prism_y(outline, -200.0, 200.0)
    b0, b1 = (y / math.cos(tilt) - P["bolt_z_mm"] * math.tan(tilt) for y in (y0, y1))       # where it meets the bed
    mouth = hull_pts([(x + sx * (r + g), b + sy * g, z) for sx in (-1, 1) for b, sy in ((b0, -1), (b1, 1)) for g, z in ((0.0, ch), (ch + 0.1, -0.1))])
    return slot + mouth


def bolt_hole(y0: float, y1: float) -> Manifold:
    """Closed hole for the shank: round below, 45 deg up to a level ridge above."""
    d = P["bolt_hole_d_mm"]
    return along_bolt(cyl_y(d, y0, y1, seg=48)) + (bolt_slot(d, y0, y1) ^ along_bolt(box(-d, d, y0 - 1.0, y1 + 1.0, 0.0, 60.0)))


def bolt_pockets() -> Manifold:
    """Everything cut for the bolt in the +X rail: bolt and Allen key on the +Y side of the seam, nut on the -Y side."""
    seat, wall, wy, ny = P["bolt_head_seat_y_mm"], P["nut_wall_y_mm"], P["washer_slot_y_mm"], P["nut_slot_y_mm"]
    w, rw, up, corner = P["trough_w_mm"], P["washer_od_mm"] / 2.0, P["pocket_roof_clear_mm"], P["nut_af_mm"] / 2.0 / math.cos(math.pi / 6.0)
    roof = on_layer(bolt_axis_z(seat) + rw + up)
    nut_roof = on_layer(bolt_axis_z(-wall - wy - ny) + corner + up)                                   # one bridge over the nut and its washer
    bits = [
        bolt_hole(0.0, seat + 0.1),
        bolt_hole(-wall - 0.1, 0.0),
        bolt_hole(-P["bolt_end_pocket_y_mm"], -wall - wy - ny + 0.1),
        bolt_slot(w, seat, P["trough_end_y_mm"], roof_z=roof),
        bolt_slot(P["washer_slot_x_mm"], -wall - wy, -wall, roof_z=nut_roof),
        bolt_slot(P["nut_slot_x_mm"], -wall - wy - ny, -wall - wy + 0.1, side=corner / 2.0 + 0.1, roof_z=nut_roof),
    ]
    # Hollow for the long arm of the key: 45 deg up from the bed on the inside, steeper on the outside, under the roof of the trough
    (x0, x1), x, axis = P["key_swing_x_mm"], P["bolt_x_mm"][0], bolt_axis_z(seat)
    flat = w / math.sqrt(2.0) - (roof - axis)                                                         # half width of the bridge over the trough
    top = min(roof, x - flat - x0)
    bits.append(prism_y([(x0 - 0.2, -0.2), (x1, -0.2), (x1, 0.0), (x + w / 2.0, axis + w / 2.0 * (math.sqrt(2.0) - 1.0)), (x + flat, roof), (x0 + top, top)], *P["key_swing_y_mm"]))
    return union_all(bits)


def house_xz(xc: float, grow: float = 0.0, z0: float = 0.0) -> list:
    """Tongue cross-section (X, Z): short vertical sides, 45-deg gable roof. `grow` offsets every face except the bed."""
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
    """1-layer (0.2 mm) hold-down ears at the wing tips, the outer corners of the seam and the palm block corners."""
    d = P["brim_ear_diameter_mm"]
    h = P["brim_ear_height_mm"]
    hy = P["palm_rear_y_mm"]
    tip = thumb_wall_line()[-1]
    spots = [(P["thumb_outer_x_mm"] - d / 2.0, float(tip[1]) + 3.0), (P["frame_main_width_mm"] / 2.0 + 3.0, -2.5), (57.0, hy - 2.0)]
    return union_all([cyl(d, h, 0.0, sx * ex, ey, seg=32) for ex, ey in spots for sx in (-1, 1)])


def raised(outline: list, z: float) -> Manifold:
    """Convex outline standing arrow_height_mm proud of a surface at height z, with a bevelled top edge (and 1 mm sunk into it)."""
    plan, h, b = poly(outline), P["arrow_height_mm"], P["arrow_bevel_mm"]
    foot, top = (np.concatenate([np.asarray(q) for q in cs.to_polygons()]) for cs in (plan, plan.offset(-b, JoinType.Miter, 4.0)))
    return hull_pts([(x, y, z0) for q, z0 in ((foot, z - 1.0), (foot, z + h - b), (top, z + h)) for x, y in q])


def arrow_tip(x: float, z: float, out: int) -> Manifold:
    """What an arrow with its tip at x may fill: the tip rises at 45 deg from the surface at height z."""
    return prism_y([(x, z - 2.0), (x, z), (x - out * 9.0, z + 9.0), (x - out * 60.0, z + 9.0), (x - out * 60.0, z - 2.0)], -20.0, 20.0)


def frame_arrow() -> Manifold:
    """The +X centre arrow on the frame, pointing at the sled. The seam runs along its axis."""
    x, z = P["arrow_frame_tip_x_mm"], P["guide_top_z_mm"]
    (head, wide), (shaft, half) = P["arrow_frame_head_mm"], P["arrow_frame_shaft_mm"]
    arrow = raised([(x, -0.8), (x + head, -wide), (x + head, wide), (x, 0.8)], z) + raised([(x + head - 4.0, -half), (x + head + shaft, -half), (x + head + shaft, half), (x + head - 4.0, half)], z)
    return arrow ^ arrow_tip(x, z, -1)


def sled_arrow() -> Manifold:
    """The +X half of the double arrow across the sled."""
    x, z, (head, wide) = P["arrow_sled_tip_x_mm"], P["sled_track_top_z_mm"], P["arrow_sled_head_mm"]
    (x0, x1), half = P["arrow_sled_bar_x_mm"], P["arrow_sled_bar_half_y_mm"]
    tip = raised([(x, -0.8), (x, 0.8), (x - head, wide), (x - head, -wide)], z) ^ arrow_tip(x, z, +1)
    return tip + raised([(x0, -half), (x1, -half), (x1, half), (x0, half)], z)


def build_frame_half(arrows: bool = True) -> Manifold:
    """One frame half in its assembled pose on the +Y side of the seam (Y >= 0).

    Under the +X rail: the trough for the bolt and the Allen key. Under the -X rail: the slot for the nut.
    The mating half is this same solid rotated 180 deg about Z, so head meets nut and every tongue meets a socket.
    """
    xi, hx, xu = P["seam_pad_inner_x_mm"], P["frame_main_width_mm"] / 2.0, P["channel_upper_width_mm"] / 2.0     # 47.2, 61.0, 41.3
    rel, zt, co = P["seam_face_relief_mm"], P["guide_top_z_mm"], P["frame_outer_top_chamfer_mm"]
    lip_x, lip_z = P["seam_pad_lip_xz_mm"]
    pads = sym_x(box(xi, 140.0, 0.0, 200.0, -1.0, 60.0) + prism_x([(0.0, lip_z), (rel, lip_z - rel), (200.0, lip_z - rel), (200.0, 60.0), (0.0, 60.0)], lip_x, xi + 0.01))
    m = build_full_frame_body() ^ (box(-xi - 0.01, xi + 0.01, rel, 200.0, -1.0, 60.0) + pads)

    # Elephant-foot relief along the bed edge of the seam faces, and a fine bevel over the top and outer edge of the rail ends
    cb, ce = P["seam_bed_chamfer_mm"], P["seam_edge_chamfer_mm"]
    edge = poly([(0.0, -9.0), (hx, -9.0), (hx, zt - co), (hx - co, zt), (0.0, zt)])
    inset = [np.concatenate([np.asarray(q) for q in cs.to_polygons()]) for cs in (edge.offset(-ce - 0.1, JoinType.Miter, 4.0), edge)]
    bevel = box(xu, hx + 1.0, -0.1, ce, -0.5, zt + 1.0) - hull_pts([(x, y, z) for q, y in zip(inset, (-0.1, ce)) for x, z in q])
    cuts = [
        prism_x([(rel - 0.1, -0.1), (rel + cb, -0.1), (rel - 0.1, cb)], -xi - 0.01, xi + 0.01),
        sym_x(prism_x([(-0.1, -0.1), (cb, -0.1), (-0.1, cb)], xi, hx + 1.0)),
        sym_x(bevel),
        seam_mouth(),
        bolt_pockets(),
        bolt_pockets().rotate([0.0, 0.0, 180.0]),
    ]
    # Tongues stand on one side of the seam where the mating half has its sockets: grown by the fit, with a bed-edge relief
    fit, tl = P["tongue_fit_mm"], P["tongue_len_mm"]
    sock_len, hw = tl + P["tongue_tip_clear_mm"], P["tongue_w_mm"] / 2.0 + fit
    tongues = []
    for tx in (P["tongue_x_mm"][0], -P["tongue_x_mm"][1]):
        cuts.append(prism_y(house_xz(-tx, grow=fit, z0=-0.1), -1.0, sock_len))
        cuts.append(prism_y([(-tx - hw - 0.5, -0.1), (-tx + hw + 0.5, -0.1), (-tx + hw, 0.5), (-tx - hw, 0.5)], -1.0, sock_len))
        # Full section for 6.8 mm, tapered 1 mm over the last 1.2 mm as a lead-in
        tongues.append(Manifold.batch_hull([prism_y(house_xz(tx), -(tl - 1.2), 0.5), prism_y(house_xz(tx, grow=-1.0), -tl, -(tl - 0.1))]))
    m = (m - union_all(cuts)) + union_all(tongues)
    if arrows:
        # Half of each centre arrow, 0.3 mm short of the seam plane: the slit between the halves is the centre line
        m = m + sym_x(frame_arrow() ^ box(0.0, 200.0, 0.3, 50.0, 0.0, 60.0))
    return m


def build_frame_halves() -> tuple[Manifold, Manifold]:
    """Half B is the canonical half (Y >= 0). Half A is the SAME part rotated 180 deg about Z."""
    half_b = build_frame_half()
    return half_b.rotate([0.0, 0.0, 180.0]), half_b


def build_hardware() -> list[dict]:
    """Display / interference solids for the hardware (not printed).
    Bolt 1 has its head in Half B at +X and its nut in Half A; bolt 2 is the 180-deg copy."""
    seat, wall, wt = P["bolt_head_seat_y_mm"], -P["nut_wall_y_mm"], P["washer_t_mm"]
    hh, d, hexagon = P["bolt_head_h_mm"], P["bolt_nominal_d_mm"], 1.0 / math.cos(math.pi / 6.0)
    # Hexagons with two flats upright: the nut lies flat against the sides of its slot
    hex_y = lambda af, y0, y1: cyl_y(af * hexagon, y0, y1, seg=6).rotate([0.0, 30.0, 0.0])
    screw = (
        cyl_y(P["bolt_head_d_mm"], seat + wt, seat + wt + hh, seg=40)
        - hex_y(P["bolt_hex_key_mm"], seat + wt + hh - P["bolt_hex_depth_mm"], seat + wt + hh + 0.1)
        + cyl_y(d, -P["bolt_tip_y_mm"], seat + wt + 0.01, seg=32)
    )
    ring = lambda y0, y1: cyl_y(P["washer_od_mm"], y0, y1, seg=40) - cyl_y(P["washer_id_mm"], y0 - 0.1, y1 + 0.1, seg=32)
    nut = hex_y(P["nut_af_mm"], wall - wt - P["nut_t_mm"], wall - wt) - cyl_y(d + 0.02, wall - wt - P["nut_t_mm"] - 0.1, wall - wt + 0.1, seg=32)
    tilt, out = math.radians(P["bolt_tilt_deg"]), []
    for kind, solid, in_b in (("screw", screw, True), ("washer", ring(seat, seat + wt), True), ("nutwasher", ring(wall - wt, wall), False), ("nut", nut, False)):
        solid = along_bolt(solid)
        for i, turn, sign in ((1, 0.0, 1.0), (2, 180.0, -1.0)):
            out.append(dict(name=f"{kind}_{i}", kind=kind, solid=solid.rotate([0.0, 0.0, turn]), x=sign * P["bolt_x_mm"][0],
                            motion="frame_b" if in_b == (i == 1) else "frame_a", pull_out_dir=[0.0, round(-sign * math.sin(tilt), 5), round(-math.cos(tilt), 5)]))
    return out


# =====================================================================
# 2. MONOLITHIC CAPTURED SLED (CONTINUOUS 45-DEG FLANGES)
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
        prism_y(
            [(cx0 + dt_dx, zd - 0.2), (cx1 - dt_dx, zd - 0.2), (cx1 - dt_dx, zd), (cx1, zdt),
             (cx1, zt - 1.0), (cx1 - 1.0, zt), (cx0 + 1.0, zt), (cx0, zt - 1.0), (cx0, zdt), (cx0 + dt_dx, zd)],
            -hy + 0.4,
            hy - 0.4,
        )
    )
    track_o_rib = sym_x(
        prism_y(
            [(ox0 + dt_dx, zd - 0.2), (rx1 - dt_dx, zd - 0.2), (rx1 - dt_dx, zd), (rx1, zdt),
             (rx1, zt - 2.4), (rx1 - 2.4, zt), (ox0 + 1.0, zt), (ox0, zt - 1.0), (ox0, zdt), (ox0 + dt_dx, zd)],
            -hy + 0.4,
            hy - 0.4,
        )
    )
    c_mark = sym_x(sled_arrow())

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
# 3. FULL-DOVETAIL CAPTIVE GRIP
# =====================================================================
def build_grip() -> Manifold:
    y_tail = P["grip_tail_y_mm"]            # -53.0
    y_nose = P["grip_nose_y_mm"]            # +21.0
    y_c0 = P["crimp_front_local_y_mm"]      # -6.0
    y_c1 = P["crimp_back_local_y_mm"]       # +4.0
    y_bay0 = P["grip_bay_center_y_mm"] - P["grip_bay_width_y_mm"] / 2.0  # -45.0
    y_bay1 = P["grip_bay_center_y_mm"] + P["grip_bay_width_y_mm"] / 2.0  # -27.0

    z0 = P["grip_bottom_z_mm"]              # 12.6
    z_fl = P["grip_flare_z0_mm"]            # 20.2
    z_dk = P["grip_deck_top_z_mm"]          # 25.0
    z_cr = P["crimp_top_z_mm"]              # 39.0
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

    nc = P["grip_nose_chamfer_mm"]
    nose_ch = prism_x([(y_nose - nc - 0.5, z_dk + 0.5), (y_nose + 0.5, z_dk + 0.5), (y_nose + 0.5, z_dk - nc - 0.5)], -hx_top - 1.0, hx_top + 1.0)
    tc = P["grip_tail_chamfer_mm"]
    tail_ch = prism_x([(y_tail - 0.5, z_dk + 0.5), (y_tail - 0.5, z_dk - tc - 0.5), (y_tail + tc + 0.5, z_dk + 0.5)], -hx_top - 1.0, hx_top + 1.0)
    end_bed_ch = (
        prism_x([(y_tail - 0.2, z0 - 0.1), (y_tail + 0.4, z0 - 0.1), (y_tail - 0.2, z0 + 0.5)], -hx_top, hx_top)
        + prism_x([(y_nose + 0.2, z0 - 0.1), (y_nose - 0.4, z0 - 0.1), (y_nose + 0.2, z0 + 0.5)], -hx_top, hx_top)
    )
    body = body - nose_ch - tail_ch - end_bed_ch

    # 45-deg dovetail grooves + 45-deg vaulted zero-sag ceilings, open at the tail, where the grip slides onto the sled. Every
    # web between two tracks hooks under both of them, so an upward or tilting pull stretches it straight instead of bending it.
    # The nose is solid: it takes the blow when the slide lands on the palm wall.
    y_slot_end = P["grip_groove_end_y_mm"]
    cw = P["grip_central_web_half_x_mm"]
    il0, il1 = P["grip_inner_leg_x_mm"]
    on0, on1 = P["grip_outer_neck_x_mm"]

    inner_groove = [
        (cw + 1.25, z0 - 0.2), (il0 - 1.25, z0 - 0.2), (il0 - 1.25, z0 + 0.35), (il0, 14.2),
        (il0, 19.2), (il0 - 3.2, 22.4), (cw + 3.2, 22.4), (cw, 19.2), (cw, 14.2), (cw + 1.25, z0 + 0.35),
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

    # Solid 88 x 10 x 14 mm crimp bar
    crimp_yz = fillet_pts([(y_c0, z_dk - 0.5), (y_c1, z_dk - 0.5), (y_c1, z_cr), (y_c0, z_cr)], [0, 0, P["crimp_top_radius_mm"], P["crimp_top_radius_mm"]], n=12)
    crimp_plan = rrect(2 * hx_top, y_c1 - y_c0, P["crimp_plan_radius_mm"], n=12, cx=0.0, cy=0.5 * (y_c0 + y_c1)).extrude(z_cr - z_dk + 2.0).translate([0.0, 0.0, z_dk - 1.0])
    crimp = (prism_x(crimp_yz, -hx_top, hx_top) ^ crimp_plan) - sym_x(prism_y([(hx_top - 2.0, z_cr + 0.5), (hx_top + 0.5, z_cr + 0.5), (hx_top + 0.5, z_cr - 2.0)], y_c0 - 1.0, y_c1 + 1.0))
    rf = P["crimp_root_fillet_mm"]
    root_fil = prism_x([(y_c0 - rf, z_dk - 0.1), (y_c0 + 0.5, z_dk - 0.1), (y_c0 + 0.5, z_dk + rf)], -hx_top + 3.0, hx_top - 3.0)

    # Arrow on the rear wall: points at the player's own palm
    palm_arrow = prism_z([(0.0, -46.4), (-3.0, -50.8), (3.0, -50.8)], z_dk - 0.6, z_dk + 0.5)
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

    print("Building v22 bolt-together CAD solids (2 identical frame halves + M5 hardware)...")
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
            description="Player A frame half (189 x 145 x 40 mm). Identical part to Half B, turned 180°. Both bolts are hidden: one rail has a trough for the bolt and the Allen key on its underside, the other a slot for the nut. Two small tongues and two sockets line the halves up. 45° palm block, thumb wings, size letters on the rails, and half of each center arrow (raised 2 mm) at the seam. The inside wall of the palm block is where the winner's grip lands.",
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
            description="Player B frame half (189 x 145 x 40 mm). The same STL as Half A. Two M5 x 30 Allen bolts lie inside the side rails, one per side. They go in from the underside and pull the two halves face to face.",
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
            description="114 mm monolithic sled with continuous 45° side flanges, 6 mm unbroken floor, 45° dovetail flanks on both sides of all four rails, and 2 staggered pockets per half (C & O). Two arrowheads, raised 2 mm, meet the arrows on the frame when it is centered. Nothing stops it on its way to either wall. Insert it before the two halves are bolted together.",
            color="#4a5f66",
            motion="sled",
            asm=sled_asm,
            prt=to_print_orientation(sled_asm, "sled"),
            plate=3,
        ),
        dict(
            name="captive_grip_a",
            label="Captive Grip A",
            description="Player A full-length 45° dovetail grip (cannot lift off the sled) with an 88 mm wide, 14 mm tall crimp bar, 21 mm of clear deck for the fingertips behind it, and a single top key bay. The solid 15 mm nose lands on the palm block wall at the win and keeps the bar 17 mm away from it.",
            color="#c88830",
            motion="hold_a",
            asm=grip_a_asm,
            prt=to_print_orientation(grip_b_canon, "grip"),
            plate=3,
        ),
        dict(
            name="captive_grip_b",
            label="Captive Grip B",
            description="Player B full-length 45° dovetail grip (identical geometry to Grip A, turned 180°). Drops into the closed frame whatever Player A's size is. When both players use XL, the two grips touch each other on the center line.",
            color="#3a73b8",
            motion="hold_b",
            asm=grip_b_asm,
            prt=to_print_orientation(grip_b_canon, "grip"),
            plate=3,
        ),
        dict(
            name="reach_lock_key_a",
            label="4-Way Lock Key A",
            description="Solid flat-printed PETG shear block (17.4 mm body, 7.4 mm flush offset lugs) for Player A. Flip or turn it for reach 90 / 85 / 80 / 75 mm (XL / L / M / S). It cannot seat anywhere else, and its layers run along the load.",
            color="#e2a84b",
            motion="key_a",
            asm=key_a_asm,
            prt=to_print_orientation(key_b_canon, "key"),
            plate=3,
        ),
        dict(
            name="reach_lock_key_b",
            label="4-Way Lock Key B",
            description="Solid flat-printed PETG shear block for Player B (identical geometry to Key A). The unused lugs stick up as a handle, 21 mm or more behind the crimp bar.",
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
        screw=("M5 x 30 Allen Bolt", "#c9ced6"),
        washer=("M5 Flat Washer (under head)", "#9aa2ad"),
        nutwasher=("M5 Flat Washer (in front of nut)", "#9aa2ad"),
        nut=("M5 Nyloc Nut", "#aeb5bf"),
    )
    model_hardware = []
    for h in hardware:
        export_stl(h["solid"], str(hw_dir / f"m5_{h['name']}.stl"))
        model_hardware.append(dict(
            name=f"m5_{h['name']}", label=f"{hw_meta[h['kind']][0]} #{h['name'].split('_')[1]}", color=hw_meta[h["kind"]][1], kind=h["kind"],
            motion=h["motion"], pull_out_dir=h["pull_out_dir"], assembly_stl=f"hardware/m5_{h['name']}.stl",
        ))

    # Seam test coupon: just the two rail ends of one half, to check bolt, washers, nut, Allen key and tongue fit before
    # printing the full halves. The two blocks mate when one is turned 180 deg.
    plain_half, x_in = build_frame_half(arrows=False), P["tongue_x_mm"][0] - 5.0
    cut = box(x_in, P["frame_main_width_mm"] / 2.0 + 1.0, -P["tongue_len_mm"] - 1.0, P["bolt_end_pocket_y_mm"] + 3.0, -1.0, P["guide_top_z_mm"] + 1.0)
    blk_head, blk_nut = plain_half ^ cut, plain_half ^ cut.mirror([1.0, 0.0, 0.0])
    coupon = blk_head.translate([-x_in + 3.0, 0.0, 0.0]) + blk_nut.translate([x_in - 3.0, 0.0, 0.0])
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
    assert c["seam_faces_gap_when_bolted_y"] <= 0.01, "the rail ends must touch when the bolts are tight"
    assert c["sled_to_frame_x_pos"] >= 0.45 and c["sled_to_frame_z_down"] >= 0.35
    assert 0.35 <= c["sled_to_frame_z_up"] <= 0.70
    assert c["grip_b_to_sled_x_pos"] >= 0.35 and 0.45 <= c["grip_b_to_sled_z_up_dovetail_capture"] <= 0.85
    assert c["key_b_to_grip_y_pos"] >= 0.25 and c["key_b_to_sled_y_pos"] >= 0.25

    # Assembly: the bare sled pushed against the wall of Half B leaves the seam free. Half A then slides on along Y on the
    # table until the pads touch. It also passes over a sled that still sticks out.
    travel = {r: win_travel(REACH_KEY_SPEC[r]["hp"]) for r in REACHES}
    T = max(travel.values())
    park = P["palm_front_y_mm"] - P["sled_length_mm"] / 2.0
    parked = sled_asm.translate([0.0, park - 0.02, 0.0])
    sled_to_wall = free_travel(sled_asm, frame_full, [0, 1, 0], 80.0)
    slide_ov = max(overlap(frame_a.translate([0.0, -float(dy), 0.0]), frame_b + q) for q in (parked, sled_asm) for dy in np.linspace(0.0, 70.0, 57))
    assert abs(sled_to_wall - park) < 0.02 and parked.bounding_box()[1] >= 1.5, (sled_to_wall, parked.bounding_box()[1])
    assert slide_ov < 1e-4, f"Half A collided while sliding onto Half B: {slide_ov}"

    # End of the pull: at every size the slide runs free until the nose of the grip lands flat on the palm wall
    landing = {}
    for r in REACHES:
        g = pose_grip_for_reach(grip_b_canon, r)
        flat = overlap(g.translate([0.0, travel[r] + 0.1, 0.0]), frame_full) / 0.1
        landing[REACH_KEY_SPEC[r]["size"]] = dict(pull_mm=free_travel(g, frame_full, [0, 1, 0], 80.0), contact_area_mm2=round(flat, 0),
                                                  bar_to_palm_wall_mm=round(P["palm_front_y_mm"] - (REACH_KEY_SPEC[r]["hp"] + P["crimp_back_local_y_mm"] + travel[r]), 2))
        assert abs(landing[REACH_KEY_SPEC[r]["size"]]["pull_mm"] - travel[r]) < 0.02 and flat > 500.0, landing
        assert abs(landing[REACH_KEY_SPEC[r]["size"]]["bar_to_palm_wall_mm"] - P["finger_gap_at_win_mm"]) < 0.01, landing
    # In the middle: two XL grips touch on the centre line, every size below XL leaves 5 mm more on its side
    xl_a, xl_b = (pose_grip_for_reach(grip_b_canon, 90, sign=q) for q in (-1, +1))
    middle = dict(gap_xl_xl_mm=free_travel(xl_a, xl_b, [0, 1, 0], 5.0), contact_area_mm2=round(overlap(xl_a.translate([0.0, 0.1, 0.0]), xl_b) / 0.1, 0),
                  grip_edge_to_center_line_mm={REACH_KEY_SPEC[r]["size"]: round(float(pose_grip_for_reach(grip_b_canon, r).bounding_box()[1]), 3) for r in REACHES})
    assert middle["gap_xl_xl_mm"] <= 0.01 and middle["contact_area_mm2"] > 250.0 and abs(middle["grip_edge_to_center_line_mm"]["XL"]) < 1e-3, middle
    checks["slide"] = dict(lands_on_palm_wall=landing, sled_alone_to_palm_wall_mm=sled_to_wall, grips_in_the_middle=middle)
    print("  Slide:", json.dumps(checks["slide"]))

    # Centre arrows, measured on the finished parts: tips opposite each other, clear of the grips, in full view unless a grip sits at XL
    def plan_of(solid: Manifold, z: float) -> np.ndarray:
        rings = [np.asarray(r) for r in solid.slice(z).to_polygons()]
        return np.concatenate([r for r in rings if abs(r[:, 1]).max() < 10.0])
    on_frame = plan_of(frame_full, P["guide_top_z_mm"] + 0.5 * P["arrow_height_mm"])
    on_sled = plan_of(sled_asm, P["sled_track_top_z_mm"] + 0.5 * P["arrow_height_mm"])
    tips = {}
    for side in (-1, 1):
        f, q = on_frame[side * on_frame[:, 0] > 0], on_sled[side * on_sled[:, 0] > 0]
        f_tip, s_tip = abs(f[:, 0]).min(), abs(q[:, 0]).max()
        y_f, y_s = f[abs(f[:, 0]) < f_tip + 0.01][:, 1], q[abs(q[:, 0]) > s_tip - 0.01][:, 1]
        tips[side] = (f_tip, s_tip, 0.5 * (y_f.min() + y_f.max()), 0.5 * (y_s.min() + y_s.max()))
    off = max(abs(t[2] - t[3]) for t in tips.values())
    high = [round(float((m ^ box(x0, x1, -9.5, 9.5, z, 60.0)).bounding_box()[5]) - z, 3)
            for m, x0, x1, z in ((frame_full, 41.0, 75.0, P["guide_top_z_mm"]), (sled_asm, 16.0, 37.0, P["sled_track_top_z_mm"]), (sled_asm, 0.0, 16.0, P["sled_track_top_z_mm"]))]
    # Grips at every place of the whole stroke, resting on the frame as low and as far to the side as the play lets them
    side_play = min(c["sled_to_frame_x_pos"] + c["grip_b_to_sled_x_pos"], c["grip_b_to_frame_x_pos"])
    drop = c["sled_to_frame_z_down"] + c["grip_b_to_sled_z_down"]
    ys = np.arange(min(P["hold_positions_mm"]) - T, 10.0 - P["grip_tail_y_mm"], 3.0)
    pressed = max(overlap(grip_b_canon.translate([dx, float(y), -drop]), frame_full) for dx in (-side_play, 0.0, side_play) for y in ys)
    room = min(free_travel(grip_b_canon.translate([dx, float(y), -drop]), frame_full ^ box(-100.0, 100.0, -9.5, 9.5, P["guide_top_z_mm"] + 0.01, 60.0), [0, 0, -1], 3.0) for dx in (-side_play, side_play) for y in ys[::2])
    # At XL a grip covers half of the sled arrows without touching them, and its solid nose stops it 1.5 mm further in
    too_far = free_travel(xl_b, sled_asm, [0, -1, 0], 10.0)
    across = max(overlap(xl_b.translate([dx, -float(y), 0.01 - c["grip_b_to_sled_z_down"]]), sled_asm) for dx in (-0.35, 0.0, 0.35) for y in np.linspace(0.0, too_far, 4))
    free_y = sorted(P["hold_positions_mm"])[1] + P["grip_tail_y_mm"]
    checks["center_arrows"] = dict(tip_offset_when_centered_mm=round(off, 4), raised_mm=dict(frame=high[0], sled_heads=high[1], sled_bar=high[2]),
                                   gap_between_tips_at_half_height_mm=round(float(tips[1][0] - tips[1][1]), 2),
                                   grip_play_mm=dict(sideways=round(side_play, 2), down=round(drop, 2)), grip_overlap_when_pressed_down_mm3=round(pressed, 6),
                                   room_left_over_frame_arrows_when_pressed_down_mm=round(room, 2), grip_overlap_with_sled_arrows_at_xl_mm3=round(across, 6), xl_grip_stops_past_its_mark_mm=too_far,
                                   grip_edge_to_center_line_at_l_mm=free_y, sled_arrow_half_width_mm=P["arrow_sled_head_mm"][1])
    print("  Centre arrows:", json.dumps(checks["center_arrows"]))
    assert off < 0.01 and high == [P["arrow_height_mm"]] * 3 and pressed < 1e-4 and room >= 0.3 and across < 1e-4 and free_y >= P["arrow_sled_head_mm"][1] + 0.4 and 1.0 <= too_far <= 2.0, checks["center_arrows"]

    # Hardware: everything sits in clearance. Washer and nut drop into their slot from below; the bolt is laid into the trough
    # with its washer on and pushed home through the closed holes
    hw = {h["name"]: h["solid"] for h in hardware}
    hw_all = union_all(list(hw.values()))
    hw_seated = {k: round(overlap(v, frame_full), 6) for k, v in hw.items()}
    assert max(hw_seated.values()) < 1e-4, f"Hardware interferes with the frame: {hw_seated}"
    tilt, bx, bz = math.radians(P["bolt_tilt_deg"]), P["bolt_x_mm"][0], P["bolt_z_mm"]
    axis, down = np.array([0.0, math.cos(tilt), -math.sin(tilt)]), np.array(hardware[0]["pull_out_dir"])
    rail = frame_full ^ box(bx - 30.0, bx + 30.0, -45.0, 110.0, -1.0, 30.0)
    moved = lambda solid, back, out: solid.translate([float(v) for v in axis * back + down * out])
    nut_in = max(overlap(moved(hw["nut_1"] + hw["nutwasher_1"], -0.02, q), rail) for q in np.linspace(0.0, 26.0, 40))
    laid, bolt_set = P["bolt_length_mm"] - P["washer_t_mm"] + 0.5, hw["screw_1"] + hw["washer_1"]                    # tip 0.5 mm short of the hole
    bolt_in = max([overlap(moved(bolt_set, laid, q), rail) for q in np.linspace(0.0, 26.0, 40)] + [overlap(moved(bolt_set, 0.02 + q, 0.0), rail) for q in np.linspace(0.0, laid, 40)])
    # Allen key: short arm in the bolt, long arm swung to both sides of straight down, with the bolt tight and with its tip just at the nut
    key_swing, key_in, first_turn = {}, 0.0, P["bolt_tip_y_mm"] - P["nut_wall_y_mm"] - P["washer_t_mm"]
    tip = P["bolt_head_seat_y_mm"] + P["washer_t_mm"] + P["bolt_head_h_mm"] - P["bolt_hex_depth_mm"]
    for std, (short, long_arm) in {"DIN 911 (25 x 70)": (25.0, 70.0), "ISO 2936 (29 x 74)": (29.0, 74.0), "short (20 x 60)": (20.0, 60.0)}.items():
        d_key, clear = P["bolt_hex_key_mm"] * 1.155, P["bolt_hex_depth_mm"] + 0.2
        for back in (0.0, first_turn):
            y0 = tip + back
            hexkey = lambda a, out=0.0: along_bolt((cyl_y(d_key, y0 + out, y0 + out + short, seg=24) + box(-d_key / 2.0, d_key / 2.0, y0 + out + short - d_key, y0 + out + short, -long_arm, 0.0)).rotate([0.0, float(a), 0.0]))
            lo, hi = (next(a for a in range(0, 100 * q, 2 * q) if overlap(hexkey(a) + hexkey(a, clear), rail) > 1e-3) - 2 * q for q in (-1, 1))
            key_swing[std] = min(key_swing.get(std, 180.0), float(hi - lo))
            key_in = max(key_in, max(overlap(moved(hexkey(0.5 * (lo + hi), clear), 0.0, q), rail) for q in np.linspace(0.0, 26.0, 14)))
    # A ball-end key goes in with its long arm, leaning 20 to 25 deg off the bolt, and can then turn all the way round
    ball_end = max(overlap(along_bolt((cyl_y(d_key, 0.0, 70.0, seg=24) + box(-d_key / 2.0, d_key / 2.0, 70.0 - d_key, 70.0, 0.0, 25.0).rotate([0.0, float(a), 0.0]))
                                      .rotate([-float(lean), 0.0, 0.0]).translate([0.0, tip + back, 0.0])), frame_full) for lean in (20, 25) for back in (0.0, first_turn) for a in range(0, 360, 15))
    # Nut cannot spin in its slot (one Allen key is enough); washer and nut cannot pull through the wall
    turned = hw["nut_1"].translate([-bx, 0.0, -bz]).rotate([math.degrees(tilt), 0.0, 0.0]).rotate([0.0, 30.0, 0.0]).rotate([-math.degrees(tilt), 0.0, 0.0]).translate([bx, 0.0, bz])
    nut_spin, nut_pull = overlap(turned, frame_full), free_travel(hw["nutwasher_1"], frame_full, axis, 2.0)
    rests_on = min(overlap(moved(hw[n], q, 0.0), frame_full) / 0.1 for n, q in (("washer_1", -0.1), ("nutwasher_1", 0.1)))
    assert max(nut_in, bolt_in, key_in) < 1e-3, f"Nut, bolt or Allen key does not go in: {nut_in}, {bolt_in}, {key_in}"
    assert min(key_swing.values()) >= 75.0 and ball_end < 1e-3, f"Allen key cannot swing far enough: {key_swing}, {ball_end}"
    assert nut_spin > 1.0 and nut_pull <= 0.01, f"Nut not captive: spin={nut_spin}, pull={nut_pull}"
    in_middle = frame_full ^ box(-200.0, 200.0, -70.0, 70.0, -1.0, 60.0)
    assert abs(in_middle.bounding_box()[3] - P["frame_main_width_mm"] / 2.0) < 1e-3, "something stands out past the rails at the seam"
    assert all(h["solid"].bounding_box()[2] >= 0.25 for h in hardware), "hardware reaches the table"
    # The sled still bridges the seam at every playing position
    lock_center = overlap(frame_a.translate([0.0, 0.0, 5.0]), sled_asm)
    lock_win = overlap(frame_a.translate([0.0, 0.0, 5.0]), sled_asm.translate([0.0, +T, 0.0]))
    assert lock_win > 500.0
    hw_vs_moving = max(
        overlap(hw_all, (sled_asm + grip_a_asm + grip_b_asm + key_a_asm + key_b_asm).translate([0.0, float(dy), 0.0]))
        for dy in (-travel[def_reach], 0.0, +travel[def_reach])
    )
    assert hw_vs_moving < 1e-6
    # Seam pad contact area (both rails, measured 0.05 mm behind the seam plane)
    pad = frame_b ^ box(-140.0, 140.0, 0.0, 0.1, -1.0, 60.0)
    pad_area = float(pad.volume()) / 0.1
    checks["seam"] = dict(
        identical_halves=True,
        bolts="2 x M5 x 30 Allen bolt (ISO 4762), hidden in the side rails", nuts="2 x M5 nyloc (DIN 985) or plain hex", washers="4 x M5 flat (one under each head, one under each nut)",
        bolt_x_positions_mm=[-P["bolt_x_mm"][0], P["bolt_x_mm"][0]],
        test_coupon=dict(file="print/seam_test_coupon.stl", size_mm=coupon_audit["size_mm"], volume_cm3=coupon_audit["volume_cm3"], blocks_mate_overlap_mm3=round(coupon_fit, 6)),
        thread_past_nut_mm=round(P["bolt_thread_past_nut_mm"], 2),
        frame_width_at_seam_mm=round(float(in_middle.bounding_box()[3] - in_middle.bounding_box()[0]), 2),
        seam_pad_contact_area_mm2=round(pad_area, 1),
        parked_sled_clear_of_seam_mm=round(float(parked.bounding_box()[1]), 2),
        slide_together_max_overlap_mm3=round(slide_ov, 6),
        hardware_seated_overlap_mm3=hw_seated,
        nut_and_washer_drop_in_from_below_overlap_mm3=round(nut_in, 6),
        bolt_with_washer_lies_in_trough_and_slides_home_overlap_mm3=round(bolt_in, 6),
        allen_key_goes_in_from_below_overlap_mm3=round(key_in, 6),
        allen_key_short_arm_in_bolt_free_swing_deg=key_swing,
        ball_end_key_leaning_20_to_25_deg_full_turn_overlap_mm3=round(ball_end, 6),
        nut_anti_rotation_interference_mm3=round(nut_spin, 2),
        washer_rests_on_mm2=round(rests_on, 1),
        sled_bridge_at_center_mm3=round(lock_center, 1),
        sled_bridge_at_longest_pull_mm3=round(lock_win, 1),
        sled_left_in_other_half_at_longest_pull_mm=round(P["sled_length_mm"] / 2.0 - T, 1),
    )
    print("  Bolted seam:", json.dumps(checks["seam"], indent=2))

    # All 16 (4 x 4) Reach Configs (48 poses)
    for ra in P["reach_mm"]:
        ra_i = int(ra)
        ga = pose_grip_for_reach(grip_b_canon, ra_i, sign=-1)
        ka = pose_key_for_reach(key_b_canon, ra_i, sign=-1)
        for rb in P["reach_mm"]:
            rb_i = int(rb)
            gb = pose_grip_for_reach(grip_b_canon, rb_i, sign=+1)
            kb = pose_key_for_reach(key_b_canon, rb_i, sign=+1)
            row = dict(reach_a=ra_i, reach_b=rb_i, win_a_mm=round(travel[ra_i], 2), win_b_mm=round(travel[rb_i], 2), total_travel_mm=round(travel[ra_i] + travel[rb_i], 2), max_overlap_mm3=0.0)
            for dy in (0.0, -(travel[ra_i] - 0.05), +(travel[rb_i] - 0.05)):
                bodies = [frame_a, frame_b, sled_asm.translate([0, dy, 0]), ga.translate([0, dy, 0]), gb.translate([0, dy, 0]), ka.translate([0, dy, 0]), kb.translate([0, dy, 0])]
                for i in range(len(bodies)):
                    for j in range(i + 1, len(bodies)):
                        row["max_overlap_mm3"] = max(row["max_overlap_mm3"], round(overlap(bodies[i], bodies[j]), 6))
            assert row["max_overlap_mm3"] < 1e-3, f"Collision in {ra_i}/{rb_i}: {row}"
            checks["matrix_16_configs"].append(row)
    print(f"  All 16 reach configs (48 poses) verified: max_overlap = {max(r['max_overlap_mm3'] for r in checks['matrix_16_configs']):.6f} mm3")

    # Anti-ghost scan: every 1.0 mm from where the other grip is in the way for as long as the active lug is over the sled. Slid further out, the key drops in
    # beyond the sled end and locks nothing, so that position is recorded for the "tug the bar before you play" step.
    valid_found, ghost_found, off_end = [], [], {}
    z_mid = 0.5 * (P["sled_track_top_z_mm"] + 0.2 + P["grip_deck_top_z_mm"])
    for r_cfg in REACHES:
        sp = REACH_KEY_SPEC[r_cfg]
        k0 = key_b_canon
        if sp["flip_x"]:
            k0 = k0.translate([0, 0, -z_mid]).rotate([0, 180, 0]).translate([0, 0, z_mid])
        if sp["rot_z180"]:
            k0 = k0.rotate([0, 0, 180])
        off_end[str(r_cfg)] = round(P["sled_length_mm"] / 2.0 - P["grip_bay_center_y_mm"] - sp["offset"] + P["key_lug_y_mm"] / 2.0, 1)
        for hp_t in range(math.floor(-2.0 * P["grip_tail_y_mm"] - max(P["hold_positions_mm"])), math.floor(off_end[str(r_cfg)]) + 1):
            ov = overlap(k0.translate([0.0, hp_t + P["grip_bay_center_y_mm"], 0.0]), sled_asm)
            if ov < 1e-3:
                if abs(hp_t - sp["hp"]) < 0.01:
                    valid_found.append((r_cfg, hp_t))
                else:
                    ghost_found.append((r_cfg, hp_t, ov))
    assert len(valid_found) == 4 and len(ghost_found) == 0, f"Ghost settings: {ghost_found}"
    smallest_gap = min(off_end.values()) - max(P["hold_positions_mm"])
    checks["anti_ghost"] = dict(valid_drop_ins=valid_found, ghost_drop_ins=ghost_found, key_misses_sled_beyond_hold_position_mm=off_end,
                                bar_beyond_smallest_mark_when_key_misses_mm=round(smallest_gap, 1))
    print("  Anti-ghost check:", checks["anti_ghost"])

    # Grip B drops into the closed frame with Grip A already mounted: the slide is pushed against A's wall first. The room left
    # at B's end is smallest when A plays at S.
    for ra_i in REACHES:
        back = 0.05 - travel[ra_i]
        rest = frame_full + sled_asm.translate([0.0, back, 0.0]) + pose_grip_for_reach(grip_b_canon, ra_i, sign=-1).translate([0.0, back, 0.0])
        spare = P["palm_front_y_mm"] - (P["sled_length_mm"] / 2.0 + back) - P["grip_length_mm"]
        drop_y = P["palm_front_y_mm"] - 0.5 * spare - P["grip_nose_y_mm"]
        dov = max(overlap(grip_b_canon.translate([0.0, drop_y, float(dz)]), rest) for dz in np.linspace(0.0, 30.0, 31))
        sov = max(overlap(grip_b_canon.translate([0.0, float(yt), 0.0]), rest) for yt in np.linspace(min(P["hold_positions_mm"]) + back, drop_y, 18))
        assert dov < 1e-4 and sov < 1e-4 and spare >= 8.0, f"Grip B drop/slide failed when A at {ra_i}: {dov}, {sov}, {spare}"
        checks["drop_in_all_4_reaches"].append(dict(grip_a_reach=ra_i, spare_length_mm=round(spare, 1), drop_overlap_mm3=round(dov, 6), slide_overlap_mm3=round(sov, 6)))
    print(f"  Grip B drop-in & slide-on verified for all 4 settings of Grip A {REACHES}")

    model_json = dict(
        version=P["version"],
        title="Crimp Battle v22 — Bolt-Together Edition (2 x M5 Allen Bolts, Identical Frame Halves)",
        parameters=P,
        reach_key_spec=REACH_KEY_SPEC,
        hold_positions_mm=P["hold_positions_mm"],
        hold_defaults=P["hold_defaults"],
        reach_mm=P["reach_mm"],
        size_by_reach=P["size_by_reach"],
        win_travel_by_reach_mm=P["win_travel_by_reach_mm"],
        finger_gap_at_win_mm=P["finger_gap_at_win_mm"],
        dimensions_mm=[P["frame_overall_width_mm"], P["frame_length_mm"], P["frame_max_height_mm"]],
        parts=model_parts,
        hardware=model_hardware,
        bill_of_hardware=[
            dict(qty=2, item="M5 x 30 mm Allen bolt (socket-head cap screw)", standard="ISO 4762 / DIN 912", note="M5 x 35 also fits; the round head is 8.5 mm across"),
            dict(qty=2, item="M5 nyloc nut", standard="ISO 10511 / DIN 985", note="8 mm across flats, 5 mm thick; plain M5 hex nuts (DIN 934) also fit, but need re-snugging"),
            dict(qty=4, item="M5 flat washer", standard="ISO 7089 / DIN 125", note="10 mm outside diameter; one under each bolt head, one under each nut"),
        ],
        tools=["4 mm Allen key"],
    )
    (ROOT / "model.json").write_text(json.dumps(model_json, indent=2), encoding="utf-8")
    (ROOT / "checks.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
    print("\nSUCCESS! All v22 CAD exports and measured checks PASSED!")


if __name__ == "__main__":
    main()
