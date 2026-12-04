"""Grip lock (tail hook, two teeth, notched rib) at all four settings, both players. Exported STLs only."""
import numpy as np
from common import *
from manifold3d import Manifold

a, b, sl, ga, gb = parts()
frame = a + b
PIVOT_LOCAL = -40.0
RAIL_TOP = P['dovetail_top_z_mm']
RIB_TOP = P['index_rib_top_z_mm']
TEETH = list(zip(P['index_teeth_local_y_mm'], P['index_tooth_heights_mm']))   # (-20, 2.0), (-30, 1.0)


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


rows = []
for sign, letter, g0 in ((-1, 'a', ga), (1, 'b', gb)):
    for hp in HOLDS:
        g = grip_at(g0, sign, hp, letter)
        r = dict(player=letter, setting_mm=hp, reach_mm=133 - (hp - 7))
        r['seated_overlap_mm3'] = dict(sled=ov(g, sl), frame=ov(g, frame))
        # free play, grip unloaded
        r['play_up_before_hook_catches_mm'] = first_contact(lambda d: ov(g.translate([0, 0, d]), sl), 0, 4)
        r['play_down_mm'] = first_contact(lambda d: ov(g.translate([0, 0, -d]), sl), 0, 2)
        r['play_outward_mm'] = first_contact(lambda d: ov(g.translate([0, sign * d, 0]), sl), 0, 2)
        r['play_inward_mm'] = first_contact(lambda d: ov(g.translate([0, -sign * d, 0]), sl), 0, 2)
        r['play_x_mm'] = first_contact(lambda d: ov(g.translate([d, 0, 0]), sl), 0, 2)
        # release tilt about the hook, front up (v18's pivot): scan
        piv = (0, sign * (hp + PIVOT_LOCAL), RAIL_TOP)
        tilt = lambda t: rot_about(g, 'x', sign * t, piv)
        r['max_front_up_tilt_before_it_binds_deg'] = first_contact(lambda t: ov(tilt(t), sl + frame), 0, 25, tol=0.01)
        # smallest tilt at which the grip can stand on the lands between notches (teeth out of the rib)
        clear = [t for t in np.arange(0, 12.01, 0.1) if ov(tilt(float(t)).translate([0, sign * 2.5, 0]), sl) <= EPS]
        r['min_tilt_to_slide_deg'] = round(float(clear[0]), 2) if clear else None
        if clear:
            tt = float(clear[0])
            r['front_lift_at_min_tilt_mm'] = dict(at_crimp_centre=round(40 * math.sin(math.radians(tt)), 2),
                                                  at_terminal_face=round(47 * math.sin(math.radians(tt)), 2))
        # yaw play of the seated grip on the sled (rocking in plan)
        r['yaw_play_deg'] = first_contact(lambda t: ov(rot_about(g, 'z', t, (0, sign * (hp - 19), 0)), sl), 0, 5, tol=0.005)

        # ---- loaded pose: pull at the crimp, outward. Teeth bear, the couple rocks the tail up.
        # The rock is done with the teeth backed 0.12 mm off the notch wall so that only the vertical
        # contacts decide the angles; the grip is pushed back onto the wall afterwards. Angles are capped
        # at 3 degrees: past that the hook lips have jumped clean over the rails and overlap reads zero.
        out = r['play_outward_mm'] - 0.12
        g1 = g.translate([0, sign * out, 0])
        # stage 1: rock about the tall tooth's tip (it sits on the notch floor) until the underside
        # lands on the sled
        p1 = (0, sign * (hp - 19 + out), P['index_notch_floor_z_mm'])   # outward edge of the tall tooth's tip
        rock1 = lambda t: rot_about(g1, 'x', -sign * t, p1)
        t1 = first_contact(lambda t: ov(rock1(t), sl), 0, 3, tol=0.002)
        g2 = rock1(t1 or 0.0)
        # stage 2: rock about the sled's end edge (top of the deck) until the hook lips catch the rails
        p2 = (0, sign * SLED_HALF, P['sled_deck_top_z_mm'])
        rock2 = lambda t: rot_about(g2, 'x', -sign * t, p2)
        t2 = first_contact(lambda t: ov(rock2(t), sl), 0, 3, tol=0.002)
        g3 = rock2(t2 or 0.0)
        r['tail_lift_at_hook_end_mm'] = round(
            27 * math.tan(math.radians(t1 or 0)) + (SLED_HALF - hp + 46) * math.tan(math.radians(t2 or 0)), 3)
        total = (t1 or 0) + (t2 or 0)
        r['loaded_rock'] = dict(stage1_about_tooth_tip_deg=t1, stage2_about_sled_end_deg=t2, total_deg=round(total, 3))
        # tooth engagement left: push further outward and read the blocking volume per mm
        free = first_contact(lambda d: ov(g3.translate([0, sign * d, 0]), sl), 0, 2, tol=0.002) or 0.0
        blocked = ov(g3.translate([0, sign * (free + 0.3), 0]), sl) / 0.3
        free0 = r['play_outward_mm']
        blocked0 = ov(g.translate([0, sign * (free0 + 0.3), 0]), sl) / 0.3
        r['tooth_bearing_area_mm2'] = dict(seated=round(blocked0, 1), loaded_and_rocked=round(blocked, 1),
                                           remaining_fraction=round(blocked / blocked0, 2) if blocked0 else None)
        # the same number from geometry: tooth tip heights after the rock
        tips = []
        for ly, h in TEETH:
            y0 = sign * (hp + ly)
            pt = np.array([0.0, y0, RIB_TOP - h])
            # apply the same rigid moves to the tip midpoint
            def mv(p, deg, pv):
                th = math.radians(deg)
                d = p - np.array(pv)
                return np.array(pv) + np.array([d[0], d[1] * math.cos(th) - d[2] * math.sin(th), d[1] * math.sin(th) + d[2] * math.cos(th)])
            q = pt + np.array([0, sign * out, 0])
            q = mv(q, -sign * (t1 or 0), p1)  # same two rocks as the mesh
            q = mv(q, -sign * (t2 or 0), p2)
            tips.append(dict(tooth_local_y=ly, nominal_depth_mm=h, depth_after_rock_mm=round(RIB_TOP - float(q[2]), 3)))
        r['tooth_depth_in_rib'] = tips
        rows.append(r)

# ---- contact at the win stop: grip face on the palm wall, per setting (seated grip, sled at its stop)
stops = []
for sign, letter, g0 in ((-1, 'a', ga), (1, 'b', gb)):
    for hp in HOLDS:
        travel = PALM_FRONT - (hp + 7.0)
        g = grip_at(g0, sign, hp, letter).translate([0, sign * travel, 0])
        s = sl.translate([0, sign * travel, 0])
        patch = (g.translate([0, sign * 0.1, 0]) ^ frame)
        vol = float(patch.volume())
        bb = np.asarray(patch.bounding_box()).reshape(2, 3) if vol > 0 else None
        stops.append(dict(player=letter, setting_mm=hp, win_travel_mm=round(travel, 3),
                          at_stop_overlap_mm3=ov(g, frame), contact_area_mm2=round(vol / 0.1, 1),
                          contact_z_mm=[round(float(bb[0, 2]), 2), round(float(bb[1, 2]), 2)] if bb is not None else None,
                          sled_gap_to_backup_stop_mm=round(STOP_INNER - (travel + SLED_HALF), 3),
                          sled_at_stop_overlap_mm3=ov(s, frame)))

# ---- print-relevant: do the grip teeth start in mid-air in the stated print orientation (underside down)?
isl = []
for h in (12.0, 13.5, 14.5, 15.5):
    piece = gb ^ box(-200, 200, -200, 200, 0, h)
    comps = piece.decompose()
    info = []
    for c in comps:
        cb = np.asarray(c.bounding_box()).reshape(2, 3)
        info.append(dict(min_z=round(float(cb[0, 2]), 3), size=[round(float(v), 2) for v in (cb[1] - cb[0])]))
    isl.append(dict(below_z_mm=h, height_above_bed_mm=round(h - 11.2, 2), separate_pieces=len(comps), pieces=info))
save('grip', dict(settings=rows, win_stop_contact=stops, grip_underside_islands=isl))
