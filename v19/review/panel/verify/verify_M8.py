"""Measure skeptic M8 (Crimp Battle v19 panel): clusters K-49, K-50, K-51, K-52.

Written from scratch. Reads v18 only (never writes there, never runs v18's build in place):
  v18/assembly/*.stl, v18/checks.json, v18/model.json, v18/cad/{build,cadlib,threads}.py

Usage:
  python verify_M8.py <v18 folder> <scratch folder> [builds] [k49] [k49gap] [k50] [k51] [k52]
With no section names every section runs. Results go to <scratch>/results.json (merged per section)
and a text summary to stdout. The 'builds' section writes two edited copies of build.py under
<scratch>/mut1/cad and <scratch>/mut2/cad and runs them there (the edits are the EDITS table below).

Conventions: X across, Y along the pull (A at -Y, B at +Y), Z up, millimetres, mm3 for overlap.
'overlap' is the volume of the boolean intersection of two solids rebuilt from the exported STLs.
"""
import json
import math
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold, Mesh

V18 = Path(sys.argv[1]).resolve()
WORK = Path(sys.argv[2]).resolve()
SECTIONS = sys.argv[3:] or ['builds', 'k49', 'k49gap', 'k50', 'k51', 'k52']
assert 'wt' in WORK.parts and 'verify_M8' in WORK.parts, 'scratch folder must be the verify_M8 scratch in the worktree'

PARTS = dict(A='compact_frame_a', B='compact_frame_b', S='low_captured_sled',
             GA='adjustable_crimp_a', GB='adjustable_crimp_b')
SET = [50, 55, 60, 65]          # grip settings (hold centres); reach 90, 85, 80, 75
EPS = 1e-6                      # mm3: an overlap above this counts as contact when bisecting an onset
CLEAN = 0.01                    # mm3: v18's own "no interference" limit (build.py:632)

# The exact edits made to copies of v18/cad/build.py (old text must occur exactly once).
CRIMP_OLD = "profile=fillet_pts([(-7,18.5),(7,18.5),(7,28.8),(-7,28.8)],[.5,.5,2,2],n=12)"   # build.py:199
EDITS = {
    # mut1: (a) seam boss inner face 46.0 -> 45.9, so the sled flange clears it by 0.031 instead of 0.131;
    #       (b) finger face of the crimp from local y -7 to -5, so every reach is 2 mm shorter.
    'mut1': [("seam_boss_x_mm=[46.0,70.0]", "seam_boss_x_mm=[45.9,70.0]"),                    # build.py:59
             (CRIMP_OLD, "profile=fillet_pts([(-5,18.5),(7,18.5),(7,28.8),(-5,28.8)],[.5,.5,2,2],n=12)")],
    # mut2: crimp top 28.8 -> 27.8, so the ledge is 9 mm and the crimp sits 6 mm under the palm crest.
    'mut2': [(CRIMP_OLD, "profile=fillet_pts([(-7,18.5),(7,18.5),(7,27.8),(-7,27.8)],[.5,.5,2,2],n=12)")],
}


# ----------------------------------------------------------------------------- helpers
def load_set(folder):
    """The five assembly STLs as trimesh objects and as Manifold solids (checked non-empty)."""
    tm, mf = {}, {}
    for key, name in PARTS.items():
        t = trimesh.load_mesh(folder / 'assembly' / f'{name}.stl', process=True)
        m = Manifold(Mesh(np.asarray(t.vertices, dtype=np.float32), np.asarray(t.faces, dtype=np.uint32)))
        assert str(m.status()) == 'Error.NoError', (name, str(m.status()))
        assert (not m.is_empty()) and abs(m.volume() - float(t.volume)) < 0.01, (name, m.volume(), float(t.volume))
        tm[key], mf[key] = t, m
    return tm, mf


def ov(a, b):
    return max(0.0, float((a ^ b).volume()))


def tx(m, x): return m.translate([float(x), 0.0, 0.0])
def ty(m, y): return m.translate([0.0, float(y), 0.0])
def tz(m, z): return m.translate([0.0, 0.0, float(z)])
def cube(x0, x1, y0, y1, z0, z1): return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def onset(f, lo, hi, tol=1e-6):
    """Bisection for where f (an overlap volume, 0 below the onset) first exceeds EPS.
    Returns (last free value, first blocked value); they differ by at most tol."""
    assert f(lo) <= EPS, ('not free at the lower bound', lo, f(lo))
    assert f(hi) > EPS, ('not blocked at the upper bound', hi, f(hi))
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        if f(mid) > EPS:
            hi = mid
        else:
            lo = mid
    return lo, hi


def series(vals, grid):
    """Summary of an overlap series over a grid."""
    vals = np.asarray(vals, dtype=float)
    blocked = np.nonzero(vals > CLEAN)[0]
    i = int(np.argmax(vals))
    return dict(samples=int(len(vals)), max_overlap_mm3=float(vals.max()), at=float(grid[i]),
                first_blocked_at=(float(grid[blocked[0]]) if len(blocked) else None),
                last_blocked_at=(float(grid[blocked[-1]]) if len(blocked) else None),
                blocked_samples=int(len(blocked)))


def r4(x): return None if x is None else round(float(x), 4)


def save(section, data):
    WORK.mkdir(parents=True, exist_ok=True)
    path = WORK / 'results.json'
    allres = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    allres[section] = data
    path.write_text(json.dumps(allres, indent=1), encoding='utf-8')


# ----------------------------------------------------------------------------- K-49
def sec_k49(tm, M):
    A, B, S, GA0, GB0 = M['A'], M['B'], M['S'], M['GA'], M['GB']
    half = {1: B, -1: A}
    hname = {1: 'B', -1: 'A'}
    sled_half = float(tm['S'].bounds[1, 1])                      # 55.0, measured
    face_off = {1: float(tm['GB'].bounds[1, 1]) - 55.0, -1: -float(tm['GA'].bounds[0, 1]) - 55.0}   # 7.0

    def grip(side, hp):                                          # side +1 = grip B, -1 = grip A
        return ty(GB0 if side > 0 else GA0, side * (hp - 55.0))

    zgrid = np.round(np.arange(0.0, 40.0 + 1e-9, 0.25), 4)       # 161 lifts, 0 to 40 mm
    out = {}
    for s in (1, -1):                                            # s = +1: sled parks in half B; -1: in half A
        N, F = half[s], half[-s]                                 # N: the half the sled parks in; F: the other
        r = dict(park_half=hname[s], other_half=hname[-s])
        # --- park travel of the bare sled (its end on the backup stop of N), found on the meshes
        T, _ = onset(lambda t: ov(ty(S, s * t), N), 54.0, 57.0)
        r['park_travel_mm'] = T
        r['parked_sled_end_to_seam_plane_mm'] = T - sled_half
        Sp = ty(S, s * T)

        # --- (1) as written: both grips on, sled pushed toward park in N
        tcs = {}
        rows = []
        claim_first = {50: 55.0, 55: 50.0, 60: 45.0, 65: 40.0}
        for hp in SET:
            Gn = grip(s, hp)
            tc, _ = onset(lambda t: ov(ty(Gn, s * t), N), 20.0, 70.0)        # parking-side grip meets N
            tcs[hp] = tc
            rows.append(dict(setting=hp, grip_contact_travel_mm=tc, short_of_park_mm=T - tc,
                             overlap_one_sample_before_claimed_mm3=ov(ty(Gn, s * (claim_first[hp] - 0.25)), N),
                             overlap_at_claimed_first_blocked_sample_mm3=ov(ty(Gn, s * claim_first[hp]), N),
                             claimed_first_blocked_sample_mm=claim_first[hp],
                             at_park_grip_vs_park_half_mm3=ov(ty(Gn, s * T), N),
                             at_park_grip_vs_other_half_mm3=ov(ty(Gn, s * T), F),
                             at_park_sled_vs_park_half_mm3=ov(Sp, N),
                             at_park_sled_vs_other_half_mm3=ov(Sp, F)))
        r['as_written_push_to_park'] = rows

        # --- (2) as written: sled stopped by its parking-side grip, the other half lifted or lowered
        rows = []
        for hp_n in SET:
            tc = tcs[hp_n]
            Sx = ty(S, s * tc)
            sv = np.array([ov(tz(F, z), Sx) for z in zgrid])
            zs, _ = onset(lambda z: ov(tz(F, z), Sx), 0.0, 5.0)
            for hp_f in SET:
                Gf = ty(grip(-s, hp_f), s * tc)
                gv = np.array([ov(tz(F, z), Gf) for z in zgrid])
                tot = sv + gv
                st = series(tot, zgrid)
                top = None
                if st['blocked_samples']:
                    f = lambda u: ov(tz(F, 40.0 - u), Sx) + ov(tz(F, 40.0 - u), Gf)
                    u_free, _ = onset(f, 0.0, 40.0 - st['at'])
                    top = 40.0 - u_free
                rows.append(dict(parking_side_setting=hp_n, far_side_setting=hp_f,
                                 sled_left_in_other_half_mm=sled_half - tc,
                                 far_grip_past_seam_plane_mm=(hp_f + face_off[-s]) - tc,
                                 sled_contact_lift_mm=zs, first_blocked_sample_mm=st['first_blocked_at'],
                                 highest_contact_lift_mm=top, worst_overlap_mm3=st['max_overlap_mm3'],
                                 worst_at_lift_mm=st['at'], worst_grip_only_mm3=float(gv.max()),
                                 worst_sled_only_mm3=float(sv.max()), overlap_at_seated_mm3=float(tot[0]),
                                 samples=st['samples']))
        r['as_written_other_half_lifted_or_lowered'] = rows

        # --- (3) one grip left on: grip on the parking side removed, sled parked in N, far grip stays
        halves_N_up = series([ov(tz(N, z), F) for z in zgrid], zgrid)        # N lifted off F, nothing else
        halves_F_up = series([ov(tz(F, z), N) for z in zgrid], zgrid)        # F lifted off N, nothing else
        sled_N_up = series([ov(tz(Sp, z), F) for z in zgrid], zgrid)         # parked sled carried up with N
        sled_F_up = series([ov(tz(F, z), Sp) for z in zgrid], zgrid)         # F lifted past the parked sled
        tgrid = np.append(np.round(np.arange(-60.0, T, 0.25), 4), T)         # sled travel toward park
        tpos = tgrid[tgrid >= 0.0]
        sled_slide_N = series([ov(ty(S, s * t), N) for t in tgrid], tgrid)
        sled_slide_F = series([ov(ty(S, s * t), F) for t in tpos], tpos)
        r['one_grip_common'] = dict(
            halves_alone_park_half_lifted=halves_N_up, halves_alone_other_half_lifted=halves_F_up,
            parked_sled_vs_other_half_while_park_half_lifted=sled_N_up,
            other_half_lifted_vs_parked_sled=sled_F_up,
            sled_slide_minus60_to_park_vs_park_half=sled_slide_N, sled_slide_centre_to_park_vs_other_half=sled_slide_F,
            parked_sled_min_gap_to_other_half_mm=float(Sp.min_gap(F, 5.0)))
        rows = []
        for hp_f in SET:
            G = grip(-s, hp_f)
            Gp = ty(G, s * T)
            static = dict(grip_vs_sled=ov(G, S), grip_vs_park_half=ov(Gp, N), grip_vs_other_half=ov(Gp, F))
            lift_ok = series([ov(tz(Gp, z), F) for z in zgrid], zgrid)       # N + sled + far grip lifted, F fixed
            lift_bad = series([ov(tz(F, z), Gp) for z in zgrid], zgrid)      # F lifted, N + sled + far grip fixed
            zb, _ = onset(lambda z: ov(tz(F, z), Gp), 0.0, 20.0)
            slide_N = series([ov(ty(G, s * t), N) for t in tgrid], tgrid)
            slide_F = series([ov(ty(G, s * t), F) for t in tpos], tpos)
            rows.append(dict(far_side_setting=hp_f, far_grip_past_seam_plane_mm=(hp_f + face_off[-s]) - T,
                             static=static, grip_min_gap_to_other_half_mm=float(Gp.min_gap(F, 10.0)),
                             lift_park_half_with_sled_and_grip=lift_ok,
                             lift_other_half_instead=lift_bad, other_half_contact_lift_mm=zb,
                             grip_slide_minus60_to_park_vs_park_half=slide_N,
                             grip_slide_centre_to_park_vs_other_half=slide_F))
        r['one_grip_left_on'] = rows
        # totals for the one-grip path (park half lifted): every sample, every body
        n_samples = (halves_N_up['samples'] + sled_N_up['samples'] + sled_slide_N['samples'] + sled_slide_F['samples']
                     + sum(x['lift_park_half_with_sled_and_grip']['samples']
                           + x['grip_slide_minus60_to_park_vs_park_half']['samples']
                           + x['grip_slide_centre_to_park_vs_other_half']['samples'] for x in rows))
        worst = max([halves_N_up['max_overlap_mm3'], sled_N_up['max_overlap_mm3'], sled_slide_N['max_overlap_mm3'],
                     sled_slide_F['max_overlap_mm3']]
                    + [x['lift_park_half_with_sled_and_grip']['max_overlap_mm3'] for x in rows]
                    + [x['grip_slide_minus60_to_park_vs_park_half']['max_overlap_mm3'] for x in rows]
                    + [x['grip_slide_centre_to_park_vs_other_half']['max_overlap_mm3'] for x in rows]
                    + [max(x['static'].values()) for x in rows])
        r['one_grip_path_total'] = dict(samples=int(n_samples), worst_overlap_mm3=float(worst))
        out['park_in_' + hname[s]] = r
    return out


def sec_k49gap(tm, M):
    """Smallest distance from the parked sled and from the grip left on to the other half, at every
    lift of the one-grip path (the half that holds the sled lifted 0 to 40 mm in 0.25 mm steps).
    A distance above the 0.25 mm step at every sample also rules out a contact between samples."""
    A, B, S, GA0, GB0 = M['A'], M['B'], M['S'], M['GA'], M['GB']
    half = {1: B, -1: A}
    hname = {1: 'B', -1: 'A'}
    zgrid = np.round(np.arange(0.0, 40.0 + 1e-9, 0.25), 4)
    out = {}
    for s in (1, -1):
        N, F = half[s], half[-s]
        T, _ = onset(lambda t: ov(ty(S, s * t), N), 54.0, 57.0)
        Sp = ty(S, s * T)
        sg = np.array([tz(Sp, z).min_gap(F, 5.0) for z in zgrid])
        r = dict(sled=dict(smallest_mm=float(sg.min()), at_lift_mm=float(zgrid[int(sg.argmin())]), samples=int(len(sg))))
        for hp_f in SET:
            Gp = ty(ty(GA0 if s > 0 else GB0, -s * (hp_f - 55.0)), s * T)
            gg = np.array([tz(Gp, z).min_gap(F, 5.0) for z in zgrid])
            r[f'grip_at_{hp_f}'] = dict(smallest_mm=float(gg.min()), at_lift_mm=float(zgrid[int(gg.argmin())]), samples=int(len(gg)))
        out['park_in_' + hname[s]] = r
    return out


# ----------------------------------------------------------------------------- K-50
def sec_k50(tm, M, checks):
    A, B, S = M['A'], M['B'], M['S']
    out = {}
    groups = ['collision_tests', 'continuous_sweep_tests', 'fastener_and_adjustment_paths', 'fixed_part_intersections']
    total = 0
    rows_out = {}
    for g in groups:
        rows = checks[g]
        total += len(rows)
        rows_out[g] = dict(rows=len(rows), exactly_zero=sum(1 for x in rows if x['overlap_mm3'] == 0.0),
                           max_overlap_mm3=max(x['overlap_mm3'] for x in rows),
                           fields=sorted({k for x in rows for k in x}),
                           kinds=dict(Counter(x.get('kind', 'fixed pair') for x in rows)))
    out['interference_rows'] = rows_out
    out['interference_rows_total'] = total
    # every key anywhere in checks.json whose name says gap, clearance, distance or play
    hits = set()

    def names_a_gap(key):
        tokens = key.lower().split('_')
        return any(t.startswith(('gap', 'clearance', 'distance')) or t == 'play' for t in tokens)

    def walk(node, trail):
        if isinstance(node, dict):
            for k, v in node.items():
                if names_a_gap(k):
                    hits.add('/'.join(trail + [k]))
                walk(v, trail + [k])
        elif isinstance(node, list):
            for v in node:
                walk(v, trail)
    walk(checks, [])
    out['keys_naming_a_gap_or_clearance_anywhere'] = sorted(hits)

    frame_far_A = A ^ cube(-200, 200, -200, -20.5, -5, 60)      # half A without its seam boss region
    frame_far_B = B ^ cube(-200, 200, 20.5, 200, -5, 60)
    both = lambda m: ov(m, A) + ov(m, B)
    far = lambda m: ov(m, frame_far_A) + ov(m, frame_far_B)
    out['sled_centred'] = dict(
        min_gap_to_half_A_mm=float(S.min_gap(A, 3.0)), min_gap_to_half_B_mm=float(S.min_gap(B, 3.0)),
        sideways_play_plus_x_mm=onset(lambda x: both(tx(S, x)), 0.0, 1.5)[0],
        sideways_play_minus_x_mm=onset(lambda x: both(tx(S, -x)), 0.0, 1.5)[0],
        sideways_play_frame_beyond_20p5mm_of_seam_mm=onset(lambda x: far(tx(S, x)), 0.0, 1.5)[0],
        drop_to_floor_mm=onset(lambda z: both(tz(S, -z)), 0.0, 1.5)[0],
        rise_to_lips_mm=onset(lambda z: both(tz(S, z)), 0.0, 1.5)[0],
        overlap_with_frame_mm3=both(S))
    # seam tooth of half A inside the socket of half B: isolate the part of A beyond the seam plane
    tooth = A ^ cube(-200, 200, 0.5, 50, -5, 60)
    va, vb = tm['A'].vertices, tm['B'].vertices
    tipA = va[(np.abs(va[:, 1] - va[:, 1].max()) < 1e-4) & (va[:, 0] > 58)]          # tooth tip corner (+x tooth, +x flank)
    seamA = va[(np.abs(va[:, 1]) < 1e-4) & (va[:, 0] > 60) & (va[:, 0] < 66)]          # same flank where it crosses Y = 0
    seamB = vb[(np.abs(vb[:, 1]) < 1e-4) & (vb[:, 0] > 60) & (vb[:, 0] < 66.15)]       # socket flank at Y = 0
    tipB = vb[(vb[:, 0] > 66.05) & (vb[:, 0] < 66.5) & (vb[:, 1] > 5) & (vb[:, 1] < 7)]  # socket tip corner
    xa_tip, ya_tip = float(tipA[:, 0].max()), float(tipA[:, 1].max())
    xa_seam = float(np.unique(np.round(seamA[:, 0], 4))[0]) if len(seamA) else None
    xb_seam = float(np.unique(np.round(seamB[:, 0], 4))[0]) if len(seamB) else None
    xb_tip, yb_tip = float(tipB[:, 0].max()), float(tipB[:, 1].max())
    ks = (xb_tip - xb_seam) / yb_tip                                # socket flank: dx per mm of Y
    ka = (xa_tip - xa_seam) / ya_tip                                # tooth flank: dx per mm of Y
    lateral = xb_seam + ks * ya_tip - xa_tip                        # x gap at the tooth's tip corner
    out['seam_tooth'] = dict(
        min_gap_tooth_to_half_B_mm=float(tooth.min_gap(B, 3.0)),
        tooth_tip_corner_xy=[xa_tip, ya_tip], tooth_flank_x_at_seam=xa_seam,
        socket_tip_corner_xy=[xb_tip, yb_tip], socket_flank_x_at_seam=xb_seam,
        tooth_flank_slope=ka, socket_flank_slope=ks,
        x_gap_at_seam_mm=xb_seam - xa_seam, x_gap_at_tooth_tip_corner_mm=lateral,
        normal_gap_at_tooth_tip_corner_mm=lateral * math.cos(math.atan(ks)),
        closed_form_pull_apart_slack_mm=ya_tip - (xa_tip - xb_seam) / ks,
        bisected_pull_apart_slack_mm=onset(lambda d: ov(ty(A, -d), B), 0.0, 1.0)[0],
        bisected_sideways_play_plus_x_mm=onset(lambda x: ov(tx(A, x), B), 0.0, 1.0)[0],
        bisected_sideways_play_minus_x_mm=onset(lambda x: ov(tx(A, -x), B), 0.0, 1.0)[0],
        seated_overlap_mm3=ov(A, B), seam_face_min_gap_mm=float(A.min_gap(B, 3.0)))
    sled_half = float(tm['S'].bounds[1, 1])
    TB = onset(lambda t: ov(ty(S, t), B), 54.0, 57.0)[0]
    TA = onset(lambda t: ov(ty(S, -t), A), 54.0, 57.0)[0]
    out['parked_sled'] = dict(park_travel_into_B_mm=TB, park_travel_into_A_mm=TA, sled_half_length_mm=sled_half,
                              end_to_seam_plane_parked_in_B_mm=TB - sled_half,
                              end_to_seam_plane_parked_in_A_mm=TA - sled_half,
                              body_min_gap_to_half_A_when_parked_in_B_mm=float(ty(S, TB).min_gap(A, 3.0)))
    return out


# ----------------------------------------------------------------------------- K-51 (rows and what they stand for)
def sec_k51(tm, M, checks, model):
    A, B, S, GA0, GB0 = M['A'], M['B'], M['S'], M['GA'], M['GB']
    P = model['parameters']
    summ = checks['summary']
    out = {}
    out['summary_boolean_flags'] = {k: v for k, v in summ.items() if isinstance(v, bool)}
    out['clearances_mm_recorded'] = checks['clearances_mm']
    out['recorded_threshold_values'] = dict(
        positive_stop_beyond_limit_mm3=sorted({round(x['beyond_limit_overlap_mm3'], 2) for x in checks['positive_stop_checks']}),
        positive_stop_at_limit_mm3=sorted({round(x['at_limit_overlap_mm3'], 6) for x in checks['positive_stop_checks']}),
        backup_stop_beyond_limit_mm3=sorted({round(x['beyond_limit_overlap_mm3'], 2) for x in checks['backup_stop_checks']}),
        backup_clearance_after_primary_mm=sorted({round(x['clearance_after_maximum_primary_travel_mm'], 6) for x in checks['backup_stop_checks']}),
        teeth_blocked_mm3=sorted({round(x['blocked_overlap_mm3'], 2) for x in checks['nominal_retention_checks'] if x['kind'] == 'teeth_index_cartridge_pull'}),
        sled_lock_mm3=[round(x['overlap_mm3'], 1) for x in checks['nominal_retention_checks'] if x['kind'] == 'centred_sled_blocks_vertical_separation'],
        seam_rows=[dict(d=x['displacement_mm'], overlap_mm3=round(x['overlap_mm3'], 2), bite=x['taper_bite_mm'], passed=x['pass_check'])
                   for x in checks['nominal_retention_checks'] if x['kind'] == 'seam_teeth_block_horizontal_separation'],
        hook_catch_lift_mm=sorted({x['measured_catch_lift_mm'] for x in checks['nominal_retention_checks'] if x['kind'] == 'tail_hook_catches_cartridge_uplift'}),
        engagement_mm=sorted({x['engagement_mm'] for x in checks['dovetail_engagement_checks']}),
        fits_cube=[x['print_dimensions_mm'] for x in checks['parts']])
    stops = checks['positive_stop_checks']
    out['row_padding'] = dict(
        stop_rows=len(stops),
        stop_distinct_player_setting=len({(x['player'], x['setting_mm']) for x in stops}),
        stop_distinct_full_rows=len({(x['player'], x['setting_mm'], round(x['at_limit_overlap_mm3'], 4), round(x['beyond_limit_overlap_mm3'], 4)) for x in stops}),
        terminal_rows=len(checks['exported_mesh_terminal_grip_checks']),
        terminal_kinds=dict(Counter(x['kind'] for x in checks['exported_mesh_terminal_grip_checks'])),
        terminal_distinct_a_side=len({(x['a_mm'], round(x['moving_min_y_mm'] - x['terminal_min_y_mm'], 4))
                                      for x in checks['exported_mesh_terminal_grip_checks'] if 'a_mm' in x}),
        terminal_distinct_b_side=len({(x['b_mm'], round(x['moving_max_y_mm'] - x['terminal_max_y_mm'], 4))
                                      for x in checks['exported_mesh_terminal_grip_checks'] if 'b_mm' in x}))
    out['stale_stls_in_v18_print'] = sorted(p.name for p in (V18 / 'print').glob('*.stl') if p.stem not in PARTS.values())

    # what the thresholds are compared with, re-measured on the assembly STLs in the poses build.py uses
    win = lambda hp: P['palm_front_y_mm'] - (hp + P['hold_terminal_face_local_y_mm'])
    backup = P['stop_inner_y_mm'] - P['sled_length_mm'] / 2
    fixed = lambda m: ov(m, A) + ov(m, B)
    gB = lambda hp: ty(GB0, hp - 55.0)
    gA = lambda hp: ty(GA0, -(hp - 55.0))
    out['remeasured_overlaps_mm3'] = dict(
        stop_at_limit=[fixed(ty(gB(hp), win(hp))) for hp in SET] + [fixed(ty(gA(hp), -win(hp))) for hp in SET],
        stop_beyond_by_0p1=[fixed(ty(gB(hp), win(hp) + 0.1)) for hp in SET] + [fixed(ty(gA(hp), -(win(hp) + 0.1))) for hp in SET],
        backup_at_limit=[fixed(ty(S, backup)), fixed(ty(S, -backup))],
        backup_beyond_by_0p1=[fixed(ty(S, backup + 0.1)), fixed(ty(S, -(backup + 0.1)))],
        teeth_displaced_0p5=[ov(ty(gB(hp), d), S) for hp in SET for d in (-0.5, 0.5)] + [ov(ty(gA(hp), d), S) for hp in SET for d in (-0.5, 0.5)],
        teeth_displaced_0p2=[ov(ty(gB(hp), d), S) for hp in SET for d in (-0.2, 0.2)],
        sled_lock_half_A_lifted_2mm=ov(tz(A, 2.0), S), sled_lock_half_B_lifted_2mm=ov(tz(B, 2.0), S),
        seam_pulled_0p1=ov(ty(A, -0.1), B), seam_pulled_1p0=ov(ty(A, -1.0), B), seam_pulled_2p0=ov(ty(A, -2.0), B))
    # what the typed clearances_mm stand for
    hook = {}
    for name, g in (('B', gB), ('A', gA)):
        for hp in SET:
            hook[f'{name}{hp}'] = onset(lambda z: ov(tz(g(hp), z), S), 0.0, 3.0)[0]
    out['hook_free_lift_mm'] = hook
    tooth_play = {}
    for hp in SET:
        tooth_play[f'B{hp}+'] = onset(lambda d: ov(ty(gB(hp), d), S), 0.0, 1.0)[0]
        tooth_play[f'B{hp}-'] = onset(lambda d: ov(ty(gB(hp), -d), S), 0.0, 1.0)[0]
    out['grip_tooth_play_along_pull_mm'] = tooth_play
    # approved-feature values on the v18 STLs (the same measurements are repeated on the edited builds)
    out['v18_feature_values'] = feature_values(tm)
    return out


def feature_values(tm):
    """Crest, crimp top, deck top, finger face and reach, read from assembly STLs."""
    res = {}
    for letter, sign in (('A', -1), ('B', 1)):
        fr, gr = tm[letter], tm['G' + letter]
        gv = gr.vertices.copy()
        gy = sign * gv[:, 1]                                    # outward-positive Y; grip exported at setting 55
        crimp = gv[gv[:, 2] > 19.5]
        finger_face = float((sign * crimp[:, 1]).min())         # the crimp face toward the device centre
        deck = gv[gy < finger_face - 1.0]                       # cartridge base only, inboard of the crimp
        crest = float(fr.bounds[1, 2])
        top = float(gr.bounds[1, 2])
        deck_top = float(deck[:, 2].max())
        wrist = float((sign * fr.vertices[:, 1]).max())
        reach55 = wrist - finger_face
        res[letter] = dict(palm_crest_z=crest, crimp_top_z=top, deck_top_z=deck_top, crimp_ledge_mm=top - deck_top,
                           crimp_to_palm_mm=crest - top, wrist_edge_y=wrist, finger_face_y_at_setting_55=finger_face,
                           reach_by_setting_mm={hp: reach55 + (55 - hp) for hp in SET})
    return res


# ----------------------------------------------------------------------------- K-52
def sec_k52(tm, M, checks):
    A, B, S, GA0, GB0 = M['A'], M['B'], M['S'], M['GA'], M['GB']
    out = {}
    ret = checks['nominal_retention_checks']
    paths = checks['fastener_and_adjustment_paths']
    out['retention_kinds'] = dict(Counter(x['kind'] for x in ret))
    out['lock_rows'] = [x for x in ret if x['kind'] == 'centred_sled_blocks_vertical_separation']
    out['seam_rows'] = [x for x in ret if x['kind'].startswith('seam_')]
    out['path_kinds'] = dict(Counter(x['kind'] for x in paths))
    out['frame_path_lifts_mm'] = sorted({x['lift_mm'] for x in paths if x['kind'] == 'frame_a_lowers_onto_parked_sled'})
    out['swap_path_positions_mm'] = sorted({x['position_mm'] for x in paths if x['kind'] == 'cartridge_swap_with_frame_open'})
    out['sweep_kinds'] = dict(Counter(x['kind'] for x in checks['continuous_sweep_tests']))
    out['clearances_mm_recorded'] = checks['clearances_mm']
    out['summary_seam_interlock_area_mm2'] = checks['summary']['seam_interlock_area_mm2']

    sled_half = float(tm['S'].bounds[1, 1])
    lifts = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.5, 2.0, 5.0]
    lock = {}
    # sled centred
    lock['centred'] = dict(half_A_lifted={z: ov(tz(A, z), S) for z in lifts}, half_B_lifted={z: ov(tz(B, z), S) for z in lifts},
                           half_A_contact_lift_mm=onset(lambda z: ov(tz(A, z), S), 0.0, 3.0)[0],
                           sled_rise_to_lips_of_B_mm=onset(lambda z: ov(tz(S, z), B), 0.0, 3.0)[0],
                           sled_rise_to_lips_of_A_mm=onset(lambda z: ov(tz(S, z), A), 0.0, 3.0)[0])
    # sled at the win stop of the 90 mm setting (grip at 50 against the palm wall), both directions
    for s, N, F, G0, nm in ((1, B, A, GB0, 'B'), (-1, A, B, GA0, 'A')):
        G = ty(G0, s * (50 - 55.0))
        tc = onset(lambda t: ov(ty(G, s * t), N), 20.0, 70.0)[0]
        Sx = ty(S, s * tc)
        other = 'A' if nm == 'B' else 'B'
        lock[f'sled_at_90mm_win_stop_in_{nm}'] = dict(
            win_travel_mm=tc, sled_left_in_half_mm=sled_half - tc, losing_half=other,
            losing_half_lifted_vs_sled={z: ov(tz(F, z), Sx) for z in lifts},
            sled_lifted_with_winning_half_vs_losing_half={z: ov(tz(Sx, z), F) for z in lifts},
            losing_half_contact_lift_mm=onset(lambda z: ov(tz(F, z), Sx), 0.0, 3.0)[0],
            sled_contact_lift_under_losing_lips_mm=onset(lambda z: ov(tz(Sx, z), F), 0.0, 3.0)[0])
    out['lock'] = lock
    return out


# ----------------------------------------------------------------------------- edited build copies
def start_builds():
    src = (V18 / 'cad' / 'build.py').read_text(encoding='utf-8')
    procs = {}
    for name, edits in EDITS.items():
        cad = WORK / name / 'cad'
        cad.mkdir(parents=True, exist_ok=True)
        text = src
        for old, new in edits:
            assert text.count(old) == 1, (name, old, text.count(old))
            text = text.replace(old, new)
        (cad / 'build.py').write_text(text, encoding='utf-8')
        for helper in ('cadlib.py', 'threads.py'):
            (cad / helper).write_bytes((V18 / 'cad' / helper).read_bytes())
        log = open(cad / '_run.log', 'w', encoding='utf-8')
        procs[name] = (subprocess.Popen([sys.executable, str(cad / 'build.py')], stdout=log, stderr=subprocess.STDOUT,
                                        cwd=str(cad)), log, time.time())
    return procs


def eval_asserts(checks, model):
    """The 14 final asserts of build.py (lines 630 to 643), evaluated one by one from the written files."""
    s = checks['summary']
    P = model['parameters']
    win_map = s['win_travel_by_reach_mm']
    pos = P['hold_positions_mm']
    return {
        630: bool(s['no_separate_fasteners_remain']),
        631: bool(s['all_print_meshes_watertight'] and s['all_parts_fit_provisional_256mm_cube']),
        632: bool(max(s[k] for k in ('max_motion_overlap_mm3', 'max_fixed_overlap_mm3', 'max_fastener_path_overlap_mm3',
                                     'max_continuous_sweep_overlap_mm3')) < 0.01),
        633: bool(s['positive_stops_verified'] and s['nominal_positive_retention_verified']),
        634: bool(s['exported_mesh_terminal_grips_verified']),
        635: bool(s['broad_contact_faces_verified'] and s['palm_slope_and_crest_verified']),
        636: bool(s['flat_low_upright_thumb_contacts_verified'] and s['open_45_degree_plan_braces_verified']),
        637: bool(abs(s['crimp_ledge_height_mm'] - 10) < .0001 and abs(s['actual_crimp_to_palm_height_difference_mm'] - 5) < .0001),
        638: bool(s['backup_stops_verified'] and s['cartridge_stop_projections_removed']),
        639: bool(s['centred_reach_options_mm'] == P['reach_mm'] == [90., 85., 80., 75.]),
        640: bool(all(abs(win_map[str(int(r))] - round(P['palm_front_y_mm'] - (hp + 7), 4)) < 1e-6 for r, hp in zip(P['reach_mm'], pos))),
        641: bool(abs(s['thumb_flange_extension_each_side_mm'] - 60) < 0.01 and s['closest_opposing_tail_gap_mm'] >= 10
                  and s['bare_sled_setback_mm'] >= 2),
        642: bool(all(x['pass_check'] for x in checks['dovetail_engagement_checks'])),
        643: bool(s['printable_parts'] == 5 and s['fasteners'] == 0),
    }


def finish_builds(procs):
    out = {}
    for name, (proc, log, t0) in procs.items():
        try:
            code = proc.wait(timeout=max(1.0, 300.0 - (time.time() - t0)))
        except subprocess.TimeoutExpired:
            proc.kill()
            code = 'timeout'
        log.close()
        folder = WORK / name
        tail = (folder / 'cad' / '_run.log').read_text(encoding='utf-8', errors='replace').strip().splitlines()[-4:]
        res = dict(edits=[dict(old=o, new=n) for o, n in EDITS[name]], exit_code=code, log_tail=tail,
                   seconds=round(time.time() - t0, 1))
        if (folder / 'checks.json').exists():
            checks = json.loads((folder / 'checks.json').read_text(encoding='utf-8'))
            model = json.loads((folder / 'model.json').read_text(encoding='utf-8'))
            s = checks['summary']
            res['summary_boolean_flags'] = {k: v for k, v in s.items() if isinstance(v, bool)}
            res['asserts_630_to_643'] = eval_asserts(checks, model)
            res['rows'] = dict(
                clearances_mm=checks['clearances_mm'],
                max_overlaps_mm3={k: s[k] for k in ('max_motion_overlap_mm3', 'max_fixed_overlap_mm3',
                                                    'max_fastener_path_overlap_mm3', 'max_continuous_sweep_overlap_mm3')},
                centred_reach_options_mm=s['centred_reach_options_mm'],
                reach_checks=[x['reach_mm'] for x in checks['reach_checks']],
                crimp_ledge_height_mm=s['crimp_ledge_height_mm'],
                actual_crimp_to_palm_height_difference_mm=s['actual_crimp_to_palm_height_difference_mm'],
                contact_rows=[dict(player=x['player'], height=x['upper_continuous_contact_height_mm'],
                                   z_range=x['upper_contact_z_range_mm'], passed=x['pass_check'])
                              for x in checks['exported_contact_measurements']],
                palm_rows=[dict(player=x['player'], crest=x['exported_inner_crest_z_mm'], passed=x['pass_check'])
                           for x in checks['exported_palm_surface_measurements']])
            tm, M = load_set(folder)
            both = lambda m: ov(m, M['A']) + ov(m, M['B'])
            res['measured_on_its_stls'] = dict(
                sled_min_gap_to_half_A_mm=float(M['S'].min_gap(M['A'], 3.0)),
                sled_sideways_play_mm=onset(lambda x: both(tx(M['S'], x)), 0.0, 1.5)[0],
                features=feature_values(tm))
        out[name] = res
    return out


# ----------------------------------------------------------------------------- main
def main():
    t_start = time.time()
    procs = start_builds() if 'builds' in SECTIONS else None
    tm, M = load_set(V18)
    checks = json.loads((V18 / 'checks.json').read_text(encoding='utf-8'))
    model = json.loads((V18 / 'model.json').read_text(encoding='utf-8'))
    save('meta', dict(v18=str(V18), tolerance={k: float(m.get_tolerance()) for k, m in M.items()},
                      triangles={k: int(m.num_tri()) for k, m in M.items()},
                      volume_mm3={k: float(m.volume()) for k, m in M.items()}, eps_mm3=EPS, clean_mm3=CLEAN))
    for name, fn in (('k50', lambda: sec_k50(tm, M, checks)), ('k51', lambda: sec_k51(tm, M, checks, model)),
                     ('k52', lambda: sec_k52(tm, M, checks)), ('k49', lambda: sec_k49(tm, M)),
                     ('k49gap', lambda: sec_k49gap(tm, M))):
        if name in SECTIONS:
            t0 = time.time()
            save(name, fn())
            print(f'{name} done in {time.time() - t0:.1f} s', flush=True)
    if procs:
        save('builds', finish_builds(procs))
        print('builds done', flush=True)
    print(f'total {time.time() - t_start:.1f} s; results in {WORK / "results.json"}', flush=True)


if __name__ == '__main__':
    main()
