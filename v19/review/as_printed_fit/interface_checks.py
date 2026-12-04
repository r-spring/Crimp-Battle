"""Clearance or interference on every mating and sliding face of v18, as printed in PETG.

Each number is a probe: one part (cropped to the face in question) is pushed along the face normal
until it bites into the other part. Positive = free travel = clearance. Negative = the as-printed
parts already overlap there by that much. None = nothing met within the probe's reach.

Scenarios: cad (the untouched v18 assembly STLs, as the control), sliced, nominal, worst
(see asprinted.SCENARIOS).

Usage: python interface_checks.py [v18 folder] [output folder]
"""
import json
import math
import sys
import time
from pathlib import Path

import asprinted as ap
from fitlib import FLANK_DEG, box, crop, overlap_info, probe, union, ymax, ymin

SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ap.V18
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
NX, NY, NZ = (-1, 0, 0), (0, -1, 0), (0, 0, -1)


def seam_checks(A, B):
    """Frame half B against frame half A at the seam. Zones: foot = first 0.4 mm above the bed."""
    r = {}
    An, Bn = crop(A, y=(-25, 9)), crop(B, y=(-2, 25))
    tooth_zone = union([box(48.3, 67.7, -6, 10, -1, 30), box(-67.7, -48.3, -6, 10, -1, 30)])
    Ab, Bb = An - tooth_zone, Bn - tooth_zone
    # Zone limits sit off the 0.2 mm layer planes so a crop never keeps a zero-thickness flake.
    zones = dict(foot=(-0.5, 0.41), body=(0.45, 25.0))
    c, s = math.cos(math.radians(FLANK_DEG)), math.sin(math.radians(FLANK_DEG))

    def flanks(Bpart, shift, tag):
        # Flank only: the tooth tip and the socket end wall are cropped away (y < 5.9), so a probe
        # that has to back the tooth out of an overlap is not stopped by the tip.
        for side, sname in ((1, 'posX'), (-1, 'negX')):
            cx = side * 58.0
            for flank in ('outer', 'inner'):
                sx = side if flank == 'outer' else -side
                for zn, zr in zones.items():
                    mv = crop(An, x=(cx, cx + sx * 10.5), y=(0.6, 5.9), z=zr)
                    fx = crop(Bpart, x=(cx - 12.5, cx + 12.5), y=(-3, 5.9 + shift), z=zr)
                    r[f'tooth_{sname}_{flank}_flank_{zn}{tag}'] = probe(mv, fx, (sx * c, -s, 0), limit=1.5)

    for zn, zr in zones.items():
        r[f'butt_face_{zn}'] = probe(crop(Bb, z=zr), crop(Ab, z=zr), NY, limit=1.5)
    flanks(Bn, 0.0, '')
    for side, sname in ((1, 'posX'), (-1, 'negX')):
        cx = side * 58.0
        for zn, zr in zones.items():
            mv = crop(An, x=(cx - 5.5, cx + 5.5), y=(3, 9), z=zr)
            fx = crop(Bn, x=(cx - 9, cx + 9), y=(3, 14), z=zr)
            r[f'tooth_{sname}_tip_{zn}'] = probe(mv, fx, Y, limit=1.5)
    # The butt faces are the compression stop: if they overlap, they simply hold the halves apart.
    held = max(0.0, -(r['butt_face_foot'] or 0.0), -(r['butt_face_body'] or 0.0))
    held_body = max(0.0, -(r['butt_face_body'] or 0.0))
    r['halves_held_apart_by_butt_faces_mm'] = round(held, 3)
    r['halves_held_apart_if_feet_are_relieved_mm'] = round(held_body, 3)
    r['overlap_at_cad_position'] = overlap_info(An, Bn)
    Bh = Bn.translate([0, held, 0])
    r['overlap_when_held_apart_by_butt_faces'] = overlap_info(An, Bh)
    flanks(Bh, held, '_held_apart')
    Bhb = Bn.translate([0, held_body, 0])
    if held_body != held:
        flanks(Bhb, held_body, '_held_apart_feet_relieved')
    body = zones['body']
    r['overlap_body_layers_when_feet_are_relieved'] = overlap_info(crop(An, z=body), crop(Bhb, z=body))
    if r['overlap_body_layers_when_feet_are_relieved']['volume_mm3'] <= 1e-3:
        mv, fx = crop(Bhb, z=body), crop(An, z=body)
        r['seam_can_open_before_teeth_bite_feet_relieved'] = probe(mv, fx, Y, limit=2.0)
        r['sideways_play_posX_feet_relieved'] = probe(mv, fx, X, limit=2.0)
        r['sideways_play_negX_feet_relieved'] = probe(mv, fx, NX, limit=2.0)
    if r['overlap_when_held_apart_by_butt_faces']['volume_mm3'] <= 1e-3:
        r['seam_can_open_before_teeth_bite'] = probe(Bh, An, Y, limit=2.0)
        r['sideways_play_posX'] = probe(Bh, An, X, limit=2.0)
        r['sideways_play_negX'] = probe(Bh, An, NX, limit=2.0)
    return r


def sled_checks(A, B, S):
    """Sled centred in the closed channel, then parked against the backup stop of half B."""
    r = {}
    # Sled foot = its first 0.4 mm (assembled z 5.4 to 5.8). Limits sit off the layer planes.
    foot, body = (5.0, 5.81), (5.85, 9.45)
    # The seam boss (x 46 to 70, |y| < 18, build.py lines 59 and 136 to 139) stands 0.369 mm into
    # the lower channel, so the flange is probed there and away from it.
    for where, yr in (('at_seam_boss', (2.0, 15.5)), ('away_from_boss', (22.0, 52.0))):
        Sx = crop(S, x=(38, 50), y=yr)
        Bx = crop(B, x=(38, 60), y=(yr[0] - 1.5, yr[1] + 1.5), z=(0, 20))
        r[f'flange_side_to_wall_{where}_foot'] = probe(crop(Sx, z=foot), Bx, X)
        r[f'flange_side_to_wall_{where}_body'] = probe(crop(Sx, z=body), Bx, X)
    Sx = crop(S, x=(38, 50), y=(8, 52))
    Bx = crop(B, x=(38, 60), y=(2, 60), z=(0, 20))
    r['deck_side_to_guide_lip_face'] = probe(crop(Sx, z=(9.45, 11.3)), Bx, X)
    Sm = crop(S, x=(-44, 44), y=(5, 50))
    Bm = crop(B, x=(-50, 50), y=(1, 60), z=(0, 20))
    r['flange_top_to_guide_lip_underside'] = probe(Sm, Bm, Z)
    r['sled_underside_to_floor'] = probe(Sm, Bm, NZ)
    Se = crop(S, x=(-44, 44), y=(40, 56))
    Bs = crop(B, x=(-50, 50), y=(100, 125), z=(0, 20))
    r['travel_to_backup_stop_foot'] = probe(crop(Se, z=foot), Bs, Y, start=54.0, limit=2.5)
    r['travel_to_backup_stop_body'] = probe(crop(Se, z=(5.85, 12.0)), Bs, Y, start=54.0, limit=2.5)
    park = min(v for v in (r['travel_to_backup_stop_foot'], r['travel_to_backup_stop_body']) if v is not None)
    r['park_travel'] = park
    # Where the inner end of the parked sled sits relative to the seam plane y = 0 (sled parked in
    # half B, so its inner end is its -Y end). Positive = clear of the seam plane.
    r['parked_sled_inner_end_to_seam_plane_foot'] = round(ymin(crop(S, z=foot)) + park, 3)
    r['parked_sled_inner_end_to_seam_plane_body'] = round(ymin(crop(S, z=(5.85, 12.0))) + park, 3)
    # How far half A's floor edge stands proud of the seam plane (it is the part that is lowered).
    r['other_half_floor_edge_past_seam_plane_foot'] = round(ymax(crop(A, x=(-45, 45), z=(-0.5, 0.41))), 3)
    r['other_half_floor_edge_past_seam_plane_body'] = round(ymax(crop(A, x=(-45, 45), z=(0.45, 6.0))), 3)
    return r


def grip_checks(G0, S, B):
    """Grip B (exported at the 85 mm reach, hold centre 55) on the centred sled."""
    r = {}
    hp = 55.0
    Sh = crop(S, y=(-6, 60))
    G = G0
    y1, y2 = hp - 20.0, hp - 30.0
    rib = crop(Sh, x=(-16, 16), z=(10.5, 15.5))
    r['tooth1_bottom_to_notch_floor'] = probe(crop(G, x=(-14.5, 14.5), y=(y1 - 0.5, y1 + 0.5), z=(12.0, 15.9)), rib, NZ)
    r['tooth2_bottom_to_notch_floor'] = probe(crop(G, x=(-14.5, 14.5), y=(y2 - 0.5, y2 + 0.5), z=(12.0, 15.9)), rib, NZ)
    for nm, yc, zr in (('tooth1', y1, (13.4, 14.9)), ('tooth2', y2, (14.4, 14.9))):
        fx = crop(Sh, x=(-16, 16), y=(yc - 3.4, yc + 3.4), z=(13.2, 15.2))
        r[f'{nm}_outer_face_to_notch_wall'] = probe(crop(G, x=(-14.5, 14.5), y=(yc, yc + 1.8), z=zr), fx, Y)
        r[f'{nm}_inner_face_to_notch_wall'] = probe(crop(G, x=(-14.5, 14.5), y=(yc - 1.8, yc), z=zr), fx, NY)
    r['underside_to_deck'] = probe(crop(G, x=(34.5, 41.5), y=(46.5, 54.5), z=(11.0, 11.9)),
                                   crop(S, x=(33, 42), y=(46, 55.5), z=(9.0, 11.05)), NZ)
    fx = crop(Sh, x=(5, 16.5), z=(10.5, 15.5))
    # Grip foot = its first 0.4 mm (assembled z 11.2 to 11.6).
    for zn, zr in (('foot', (11.0, 11.61)), ('body', (11.65, 12.5))):
        r[f'channel_wall_to_rib_side_{zn}'] = probe(crop(G, x=(14.2, 19), y=(12, 52), z=zr), fx, NX)
    fx = crop(Sh, x=(20, 38), z=(12.9, 15.8))
    r['groove_inner_wall_to_rail_side'] = probe(crop(G, x=(18, 22.9), y=(12, 52), z=(13.2, 15.4)), fx, X)
    r['groove_outer_wall_to_rail_side'] = probe(crop(G, x=(35.1, 39.5), y=(12, 52), z=(13.2, 15.4)), fx, NX)
    r['hook_lip_lift_before_catch'] = probe(crop(G, x=(20, 38), y=(hp - 46.5, hp - 33.6), z=(11.0, 12.05)),
                                            crop(Sh, x=(20, 38), z=(10.5, 13.4)), Z, limit=2.5)
    r['groove_roof_to_rail_top'] = probe(crop(G, x=(23, 35), y=(14, 50), z=(15.9, 17.2)),
                                         crop(Sh, x=(21, 37), z=(13.0, 15.9)), NZ)
    r['channel_roof_to_rib_top'] = probe(crop(G, x=(-14, 14), y=(hp - 17, hp - 2), z=(15.3, 16.6)),
                                         crop(Sh, x=(-16, 16), z=(13.0, 15.3)), NZ)
    G50 = G0.translate([0, -5, 0])
    r['tail_to_centre_bridge_at_90mm_reach'] = probe(crop(G50, x=(36.6, 41), y=(4, 12)),
                                                     crop(S, x=(36.4, 42), y=(-5, 4.8), z=(10.5, 19.5)), NY, limit=2.0)
    Bp = crop(B, x=(-45, 45), y=(100, 125), z=(4, 34))
    for zn, zr in (('foot', (11.0, 11.61)), ('body', (11.65, 30.0))):
        r[f'travel_to_palm_wall_{zn}'] = probe(crop(G, y=(hp + 3, hp + 8), z=zr), Bp, Y, start=48.5, limit=2.5)
    r['grip_side_to_guide_lip'] = probe(crop(G, x=(36, 42)), crop(B, x=(38, 50), y=(5, 70), z=(8, 17)), X, limit=2.5)
    for h in (50, 55, 60, 65):
        r[f'seated_overlap_hold_{h}'] = overlap_info(G0.translate([0, h - 55.0, 0]), Sh)
    return r


def run(name, parts):
    t0 = time.monotonic()
    A, B, S = parts['compact_frame_a'], parts['compact_frame_b'], parts['low_captured_sled']
    out = dict(seam=seam_checks(A, B), sled=sled_checks(A, B, S), grip_b=grip_checks(parts['adjustable_crimp_b'], S, B))
    # Grip A is grip B turned half a turn; its as-printed copy is checked by turning the whole
    # assembly half a turn, so the same probes apply.
    turn = {k: v.rotate([0, 0, 180]) for k, v in parts.items()}
    out['grip_a'] = grip_checks(turn['adjustable_crimp_a'], turn['low_captured_sled'], turn['compact_frame_a'])
    out['seconds'] = round(time.monotonic() - t0, 1)
    print(f'{name}: {out["seconds"]} s', flush=True)
    return out


def main():
    results = {'cad': run('cad', ap.build_cad(SRC))}
    for scen in ap.SCENARIOS:
        solids, infos = ap.build_all(SRC, scen)
        results[scen] = run(scen, solids)
        results[scen]['parameters'] = ap.SCENARIOS[scen]
        results[scen]['build'] = infos
    (OUT / 'interface_results.json').write_text(json.dumps(results, indent=1), encoding='utf-8')
    scen = list(results)
    short = {'nominal_no_foot': 'nom-nofoot', 'worst_no_foot': 'wst-nofoot'}
    for group in ('seam', 'sled', 'grip_b', 'grip_a'):
        print(f'\n== {group:52s}' + '  '.join(f'{short.get(s, s):>10s}' for s in scen))
        keys = list(results['cad'][group])
        keys += [k for s in scen for k in results[s][group] if k not in keys and not keys.append(k)]
        for key in dict.fromkeys(keys):
            vals = [results[s][group].get(key) for s in scen]
            mm3 = any(isinstance(v, dict) for v in vals)
            txt = ['{:10.3f}'.format(v) if isinstance(v, (int, float)) else
                   ('{:10.3f}'.format(v['volume_mm3']) if isinstance(v, dict) else '         -') for v in vals]
            print(f'{key:55s}' + '  '.join(txt) + ('   mm3 overlap' if mm3 else ''))


if __name__ == '__main__':
    main()
