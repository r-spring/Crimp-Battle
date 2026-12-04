"""Measurements that test what build.py's checks claim, without trusting its pass flags.

Usage:  python check_audit_measurements.py OUT.json REVISION_FOLDER CAD_COPY_FOLDER

REVISION_FOLDER   the revision to read (assembly STLs, model.json, checks.json, cad/_run.log, index.html). Read only.
CAD_COPY_FOLDER   a COPY of REVISION_FOLDER/cad. build.py is imported from the copy (import only, main() is
                  never called), so nothing is written into the revision.

Sections of the output:
  provenance        do checks.json, _run.log, index.html and the STLs belong to the same build?
  parameters        which entries of P are never used to build geometry
  hook_and_teeth    hook length, tooth depths, tooth engagement in the loaded pose, clearance while re-indexing
  sweeps            is each "continuous sweep" solid really an envelope of the part it stands for?
  thresholds        how far each pass threshold sits from the measured value
"""
import base64
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assembly_clearances as ac  # noqa: E402


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    out = Path(sys.argv[1]); root = Path(sys.argv[2]); cad = Path(sys.argv[3])
    model = json.loads((root / 'model.json').read_text(encoding='utf-8'))
    checks = json.loads((root / 'checks.json').read_text(encoding='utf-8'))
    P = model['parameters']
    R = {}

    # ------------------------------------------------------------ provenance
    prov = {}
    prov['checks_json_source_hashes_match_files'] = {
        name: dict(recorded=h[:16], actual=sha(root / 'cad' / name)[:16], match=(h == sha(root / 'cad' / name)))
        for name, h in checks['source_files_sha256'].items()}
    log = (root / 'cad' / '_run.log').read_text(encoding='utf-8')
    logged = json.loads(log[log.index('{'):])
    prov['run_log_summary_equals_checks_json_summary'] = (logged == checks['summary'])
    html = (root / 'index.html').read_text(encoding='utf-8')
    payload = json.loads(re.search(r'<script id="model-data" type="application/json">(.*?)</script>', html, re.S).group(1).replace('<\\/', '</'))
    prov['viewer_manifest_hash_matches_model_json'] = (payload['manifest_sha256'] == sha(root / 'model.json'))
    prov['viewer_parts'] = [dict(name=p['name'], assembly_hash_matches=(p['source_sha256'] == sha(root / p['assembly_stl'])),
                                 print_bytes_match=(base64.b64decode(p['print_data']) == (root / p['print_stl']).read_bytes()))
                            for p in payload['parts']]
    page = re.sub(r'<script.*?</script>', '', html, flags=re.S)   # visible page text only, no payload or code
    prov['viewer_static_text_naming_old_range'] = re.findall(r'>([^<>]*(?:60 mm|10 mm)[^<>]*)<', page)
    prov['viewer_links_missing_files'] = [h for h in re.findall(r'href="([^"#:]+)"', page) if not (root / h).exists()]
    prov['stl_files_not_in_model_json'] = sorted(
        str(p.relative_to(root)).replace('\\', '/') for d in ('assembly', 'print') for p in (root / d).glob('*.stl')
        if p.stem not in {q['name'] for q in model['parts']})
    prov['verify_exported_output_present'] = (root / 'independent_mesh_checks.json').exists()
    R['provenance'] = prov

    # ------------------------------------------------------------ parameters never used for geometry
    import ast
    src = (root / 'cad' / 'build.py').read_text(encoding='utf-8')
    tree = ast.parse(src)
    geometry_functions = {'seam_teeth', 'frame', 'hook_female_profile', 'index_teeth', 'tail_recess', 'index_notches',
                          'male_rail_profile', 'female_rail_profile', 'sled', 'cartridge', 'win_travel'}
    build_lines_in_main = 356   # main() builds the five solids up to this line; everything after is checks and reports
    reads = {k: [] for k in P}

    def visit(node, where):
        for child in ast.iter_child_nodes(node):
            w = child.name if isinstance(child, ast.FunctionDef) and where == '<module>' else where
            if (isinstance(child, ast.Subscript) and isinstance(child.value, ast.Name) and child.value.id == 'P'
                    and isinstance(child.slice, ast.Constant) and isinstance(child.ctx, ast.Load) and child.slice.value in reads):
                reads[child.slice.value].append((w, child.lineno))
            visit(child, w)
    visit(tree, '<module>')
    feeds = {}   # module-level derived values: P['a'] = f(P['b'], ...)
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Subscript) and getattr(node.targets[0].value, 'id', '') == 'P':
            target = node.targets[0].slice.value
            feeds[target] = sorted({n.slice.value for n in ast.walk(node.value) if isinstance(n, ast.Subscript)
                                    and getattr(n.value, 'id', '') == 'P' and isinstance(n.slice, ast.Constant)})
    direct = {k for k, r in reads.items() if any(w in geometry_functions or (w == 'main' and line <= build_lines_in_main) for w, line in r)}
    geometry = set(direct)
    grew = True
    while grew:   # a parameter that only feeds a derived value used by geometry also counts
        grew = False
        for target, sources in feeds.items():
            if target in geometry:
                for s_ in sources:
                    if s_ in P and s_ not in geometry:
                        geometry.add(s_); grew = True
    never = sorted(k for k, r in reads.items() if not r)
    R['parameters'] = dict(total=len(P), drive_the_exported_solids=sorted(geometry), count_drive_the_solids=len(geometry),
                           never_read_anywhere=never, count_never_read=len(never),
                           read_only_by_checks_reports_or_sweeps=sorted(set(P) - geometry - set(never)),
                           literals_in_geometry_functions=sorted({float(n.value) for f in tree.body if isinstance(f, ast.FunctionDef) and f.name in ('frame', 'sled', 'cartridge')
                                                                  for n in ast.walk(f) if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool)}))

    # ------------------------------------------------------------ hook, teeth, loaded pose, re-index clearance
    S, St = ac.load(root / 'assembly/low_captured_sled.stl')
    CB, CBt = ac.load(root / 'assembly/adjustable_crimp_b.stl')
    default = model['hold_defaults']['b']
    n = ac.normals(CBt)
    ht = {}
    tips = {}
    for zt in (13.0, 14.0):
        m = (n[:, 2] < -0.999) & (np.abs(CBt[:, :, 2].mean(axis=1) - zt) < 1e-3)
        v = CBt[m].reshape(-1, 3)
        tips[zt] = v
        ht['tooth_tip_z%.1f' % zt] = dict(x=[float(v[:, 0].min()), float(v[:, 0].max())], y=[float(v[:, 1].min()), float(v[:, 1].max())],
                                         height_above_grip_bottom_mm=round(zt - float(ac.bounds(CB)[0, 2]), 4))
    sn = ac.normals(St)
    rib_top = 15.0
    notch = St[(sn[:, 2] > 0.999) & (np.abs(St[:, :, 2].mean(axis=1) - 13.0) < 1e-3)].reshape(-1, 3)
    ys = np.unique(np.round(notch[notch[:, 1] > 0][:, 1], 3))
    ht['sled_notch_floor_y_edges_mm'] = ys.tolist()
    ht['sled_notch_floor_z_mm'] = 13.0
    ht['seated_engagement_mm'] = {'tooth_z13': rib_top - 13.0, 'tooth_z14': rib_top - 14.0}
    sled_end = float(ac.bounds(S)[1, 1]); deck_top = P['sled_deck_top_z_mm']
    base_gap = float(ac.bounds(CB)[0, 2]) - deck_top
    rows = []
    for hp in model['hold_positions_mm']:
        c = CB.translate([0, hp - default, 0])
        pose = lambda deg: ac.rot_x(c.translate([0, 0, -base_gap]), -deg, sled_end, deck_top)
        free = [float(a) for a in np.arange(0.0, 4.0005, 0.01) if ac.overlap(pose(float(a)), S) < 1e-3]
        top = max(free); th = np.radians(top)
        row = dict(setting_mm=hp, tail_up_limit_deg=round(top, 2))
        total = 0.0
        for zt, v in tips.items():
            y = v[:, 1].max() + (hp - default); z = zt - base_gap     # front bottom edge of the tooth, after the drop
            dy, dz = y - sled_end, z - deck_top
            z_new = deck_top + (-dy * np.sin(th) + dz * np.cos(th))  # rotation by -theta about X through the pivot
            eng = max(0.0, rib_top - z_new)
            row['engagement_tooth_z%.0f_mm' % zt] = round(float(eng), 3)
            total += eng * (v[:, 0].max() - v[:, 0].min())
        row['projected_bearing_area_mm2'] = round(float(total), 1)
        row['share_of_reported_90mm2'] = round(float(total) / 90.0, 2)
        rows.append(row)
    ht['loaded_pose_tail_lifted_to_hook_catch'] = rows
    # clearance of the teeth over the rib while sliding in build.py's release pose (61 samples, as its path check)
    yb = [tips[14.0][:, 1].min() - 0.5, tips[13.0][:, 1].max() + 0.5]
    teeth = CB ^ ac.box(-15.2, 15.2, yb[0], yb[1], 12.5, 15.999)
    py0 = (P['hook_local_y0_mm'] + P['hook_local_y1_mm']) / 2; pz = P['dovetail_top_z_mm']
    gaps = []
    for hp in np.linspace(min(model['hold_positions_mm']), max(model['hold_positions_mm']), 61):
        t = ac.rot_x(teeth.translate([0, float(hp) - default, 0]), 6.711, float(hp) + py0, pz)
        gaps.append((float(hp), ac.gap(t, S)))
    worst = min(gaps, key=lambda g: g[1])
    ht['reindex_slide_teeth_to_sled_min_gap_mm'] = dict(position_mm=round(worst[0], 3), gap_mm=round(worst[1], 4), samples=len(gaps))
    R['hook_and_teeth'] = ht

    # ------------------------------------------------------------ are the sweep solids envelopes?
    sys.path.insert(0, str(cad))
    import build  # the copy; module import only defines P and the functions
    from manifold3d import Manifold
    hc = Manifold(build.cartridge().to_mesh())
    sw = {}
    sw['cartridge_volume_mm3'] = round(float(hc.volume()), 3)
    sw['cartridge_outside_its_own_zero_span_sweep_mm3'] = round(float((hc - build.cartridge_sweep_y(0.0)).volume()), 3)
    hmin, hmax = min(build.P['hold_positions_mm']), max(build.P['hold_positions_mm'])
    pivot_local = (build.P['hook_local_y0_mm'] + build.P['hook_local_y1_mm']) / 2
    rel = 6.711

    def tilt(m, hp):
        pv = [0.0, hp + pivot_local, build.P['dovetail_top_z_mm']]
        return m.translate([-pv[0], -pv[1], -pv[2]]).rotate([rel, 0, 0]).translate(pv)
    swept = tilt(build.at_hold(build.cartridge_sweep_y(hmax - hmin), 1, hmin), hmin)   # build.py line 443, player b
    rows = []
    for hp in (hmin, (hmin + hmax) / 2, hmax):
        true = tilt(build.at_hold(hc, 1, hp), hp)                                       # build.py line 442
        rows.append(dict(position_mm=hp, true_pose_volume_mm3=round(float(true.volume()), 2),
                         true_pose_outside_swept_solid_mm3=round(float((true - swept).volume()), 2),
                         true_pose_lowest_z_mm=round(float(np.asarray(true.bounding_box())[2]), 4)))
    sw['reindex_sweep_vs_true_tilted_pose'] = rows
    teeth_true = [tilt(build.at_hold(t, 1, hmax), hmax) for t in build.index_teeth()]
    teeth_swept_end = tilt(build.at_hold(build.union_all([t.translate([0, hmax - hmin, 0]) for t in build.index_teeth()]), 1, hmin), hmin)
    sw['tooth_lowest_z_true_at_hmax_mm'] = round(min(float(np.asarray(t.bounding_box())[2]) for t in teeth_true), 4)
    sw['tooth_lowest_z_in_swept_solid_at_hmax_end_mm'] = round(float(np.asarray(teeth_swept_end.bounding_box())[2]), 4)
    R['sweeps'] = sw

    # ------------------------------------------------------------ thresholds against measured values
    ret = checks['nominal_retention_checks']
    th = []
    for r in ret:
        if r['kind'] == 'seam_teeth_block_horizontal_separation':
            th.append(dict(check=r['kind'], at_mm=r['displacement_mm'], measured_mm3=round(r['overlap_mm3'], 2),
                           threshold='> 0.1 mm3 only if displacement > bite + 0.2, otherwise always True'))
        if r['kind'] == 'seam_interlock_projected_area':
            th.append(dict(check=r['kind'], measured_mm2=r['measured_area_mm2'], threshold='> 150 mm2'))
        if r['kind'] == 'centred_sled_blocks_vertical_separation':
            th.append(dict(check=r['kind'], measured_mm3=round(r['overlap_mm3'], 1), threshold='> 1.0 mm3 at 2 mm lift'))
    one = next(r for r in ret if r['kind'] == 'teeth_index_cartridge_pull')
    th.append(dict(check='teeth_index_cartridge_pull', measured_mm3=one['blocked_overlap_mm3'], threshold='> 0.1 mm3 at 0.5 mm'))
    one = next(r for r in ret if r['kind'] == 'tail_hook_catches_cartridge_uplift')
    th.append(dict(check='tail_hook_catches_cartridge_uplift', measured_mm=one['measured_catch_lift_mm'], needs_mm=one['tilt_needs_hook_lift_mm'],
                   threshold='catch between hook_lift_needed and 1.6 mm, scanned in 0.1 mm steps'))
    ps = checks['positive_stop_checks'][0]
    th.append(dict(check='positive_stop_checks', measured_mm3=round(ps['beyond_limit_overlap_mm3'], 2), threshold='> 0.1 mm3 at 0.1 mm past the limit'))
    bs = checks['backup_stop_checks'][0]
    th.append(dict(check='backup_stop_checks', measured_mm3=round(bs['beyond_limit_overlap_mm3'], 2), threshold='> 0.1 mm3 at 0.1 mm past the limit'))
    zero = dict(collision_tests=max(t['overlap_mm3'] for t in checks['collision_tests']),
                continuous_sweep_tests=max(t['overlap_mm3'] for t in checks['continuous_sweep_tests']),
                fastener_and_adjustment_paths=max(t['overlap_mm3'] for t in checks['fastener_and_adjustment_paths']),
                fixed_part_intersections=max(t['overlap_mm3'] for t in checks['fixed_part_intersections']))
    R['thresholds'] = dict(rows=th, largest_overlap_recorded_by_any_interference_check_mm3=zero,
                           counts=dict(collision_tests=len(checks['collision_tests']), continuous_sweep_tests=len(checks['continuous_sweep_tests']),
                                       paths=len(checks['fastener_and_adjustment_paths']), retention=len(ret),
                                       retention_rows_that_cannot_fail=sum(1 for r in ret if r['kind'] == 'seam_teeth_block_horizontal_separation' and r['displacement_mm'] <= r['taper_bite_mm'] + 0.2)))
    out.write_text(json.dumps(R, indent=1), encoding='utf-8')
    print(json.dumps(R, indent=1))


if __name__ == '__main__':
    main()
