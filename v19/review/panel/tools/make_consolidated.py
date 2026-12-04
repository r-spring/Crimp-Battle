"""Write CONSOLIDATED.md and the per-area cluster extracts from clusters.json.

Usage: python make_consolidated.py <review_dir>
Reads  <review_dir>/clusters.json and, if present, <review_dir>/panel/verify/verdicts.json
Writes <review_dir>/CONSOLIDATED.md, <review_dir>/panel/clusters/<area>.md, <review_dir>/panel/clusters/INTERFACES.md

verdicts.json: { "K-11": {"severity_after": "critical", "status": "confirmed", "verification": "text"} , ... }
"""
import json, sys, re
from pathlib import Path

review = Path(sys.argv[1])
d = json.loads((review / 'clusters.json').read_text(encoding='utf-8'))
vp = review / 'panel' / 'verify' / 'verdicts.json'
verdicts = json.loads(vp.read_text(encoding='utf-8')) if vp.exists() else {}
clusters = d['clusters']
AREAS = ['frame_seam', 'sled_grips', 'hands_table', 'docs_checks']
MEASURED = ('mesh measurement', 'slicer run')


def one(s):
    return ' '.join(str(s).split())


def cell(s):
    return one(s).replace('|', '/')


def measured_ids(c):
    return [s['id'] for s in c['source_numbers'] if s['method'] in MEASURED and s['id'] in c['sources'] + c.get('related', [])]


def verification_short(c):
    v = verdicts.get(c['id'])
    if v:
        return v['status'] + ': ' + v['verification']
    if c['corroborated']:
        ids = measured_ids(c) or c['sources']
        return 'corroborated by ' + ', '.join(ids)
    if c['needs_verification']:
        return 'PENDING'
    return 'not verified: ' + c['severity'] + ', single source or unmeasured, no fact in dispute'


def severity_after(c):
    v = verdicts.get(c['id'])
    return v['severity_after'] if v else c['severity']


def section(c, with_verification=True):
    L = []
    L.append(f"### {c['id']} {c['title']}\n")
    sev = c['severity']
    after = severity_after(c)
    L.append(f"- **Area:** `{c['area']}`")
    L.append(f"- **Severity:** {after}" + (f" after verification (consolidator's rating: {sev})" if after != sev else '') + (' (a question: no source gives evidence beyond reasoning)' if c['is_question'] else ''))
    L.append(f"- **Why this severity:** {one(c['severity_reason'])}")
    L.append(f"- **Sources:** {', '.join(c['sources'])}" + (f"; also touched by {', '.join(c['related'])}" if c.get('related') else ''))
    L.append(f"- **Where:** {one(c['where'])}")
    L.append(f"- **Claim:** {one(c['claim'])}")
    L.append(f"- **Effect on a PETG prototype:** {one(c['effect'])}")
    L.append('- **Each source\'s numbers:**\n')
    L.append('  | Source | Method | Numbers |')
    L.append('  |---|---|---|')
    for s in c['source_numbers']:
        L.append(f"  | {s['id']} | {s['method']} | {cell(s['numbers'])} |")
    L.append('')
    L.append(f"- **Disagreements:** {one(c['disagreements']) or 'none'}")
    L.append('- **Each source\'s proposed fix:**')
    for s in c['proposed_fixes']:
        L.append(f"  - {s['id']}: {one(s['fix'])}")
    L.append(f"- **Corroborated:** {'yes' if c['corroborated'] else 'no'}. {one(c['corroboration_note'])}")
    L.append(f"- **Would a fix change a user-approved feature:** {'yes' if c['changes_user_feature'] else 'no'}. {one(c['user_feature_note'])}".rstrip())
    if with_verification:
        L.append(f"- **Verification:** {verification_short(c)}")
    else:
        if c['needs_verification']:
            L.append(f"- **In doubt, being verified in parallel.** To re-measure: {one(c['verify_measure'])} Effect to test: {one(c['verify_consequence'])}")
    L.append('')
    return '\n'.join(L)


def interfaces_md():
    L = ['| Interface | Areas | Clusters | Note |', '|---|---|---|---|']
    for i in d['interfaces']:
        L.append(f"| {cell(i['name'])} | {', '.join(i['areas'])} | {', '.join(i['clusters'])} | {cell(i['note'])} |")
    return '\n'.join(L)


# ---- per-area extracts for the panel ----
out = review / 'panel' / 'clusters'
out.mkdir(parents=True, exist_ok=True)
for a in AREAS:
    cs = [c for c in clusters if c['area'] == a]
    head = [f"# Clusters in area `{a}` ({len(cs)})\n",
            'Extract of `v19/review/clusters.json` (the consolidated findings of seven reviews of v18). One section per cluster.',
            'Severity is the consolidator\'s rating before verification.\n',
            '| ID | Severity | Sources | Corroborated | In doubt | Title |', '|---|---|---|---|---|---|']
    for c in cs:
        head.append(f"| {c['id']} | {c['severity']} | {', '.join(c['sources'])} | {'yes' if c['corroborated'] else 'no'} | {'yes' if c['needs_verification'] else 'no'} | {cell(c['title'])} |")
    body = [section(c, with_verification=False) for c in cs]
    (out / f'{a}.md').write_text('\n'.join(head) + '\n\n' + '\n'.join(body), encoding='utf-8')
    for c in cs:
        (out / f"{c['id']}.md").write_text(section(c, with_verification=False), encoding='utf-8')
(out / 'INTERFACES.md').write_text('# Cross-area interfaces\n\nFrom `v19/review/clusters.json`. Each row is a coupling that a change in one area forces on another.\n\n' + interfaces_md() + '\n', encoding='utf-8')

# ---- CONSOLIDATED.md ----
by_sev = {}
for c in clusters:
    by_sev.setdefault(severity_after(c), []).append(c['id'])
L = ['# Crimp Battle v18: consolidated findings\n']
L.append('Seven independent reviews of v18 (103 findings: M-01 to M-19, G-01 to G-11, P-01 to P-13, S-01 to S-12, E-01 to E-16, C-01 to C-18, F-01 to F-14) merged into '
         f'{len(clusters)} clusters, one defect each. Every finding ID is in exactly one cluster (map at the end). '
         'The data behind this file is `clusters.json`; the skeptics\' reports are in `panel/verify/`. The design that answers these clusters is in `DESIGN_PLAN.md`.\n')
L.append('SUMMARY_PLACEHOLDER\n')
L.append('## How to read it\n')
L.append('- **Severity**: critical (it will fail to print, fail to assemble, fail to come apart, or break in use; also a credible hand injury), major (it will print or work badly, or needs a test print to find out), minor (cosmetic, stale docs, nice to have). The table gives the severity after verification.')
L.append('- **Corroborated** is strict: two or more reviews each measured the defect themselves (own script on the exported meshes, or own slicer run) and their numbers agree. Reviews that quote each other, quote the same v18 file, or give hand calculations do not count.')
L.append('- **Verification**: clusters that are critical or major and not corroborated, or whose sources disagree on a fact, went to two independent skeptics, each told to refute the claim: a *measure* skeptic (re-measures on v18\'s exported meshes with its own script) and a *consequence* skeptic (does the claimed effect follow for a Bambu 0.4 mm PETG print and two adults squeezing hard on a table, and is the severity right). Corroborated clusters skipped this step.\n')
L.append('## All clusters\n')
L.append('| ID | Title | Area | Severity after verification | Sources | Verification |')
L.append('|---|---|---|---|---|---|')
for c in clusters:
    L.append(f"| {c['id']} | {cell(c['title'])} | `{c['area']}` | {severity_after(c)} | {', '.join(c['sources'])} | {cell(verification_short(c))} |")
L.append('\n## Cross-area interfaces\n')
L.append(interfaces_md())
for a in AREAS:
    L.append(f"\n## Clusters: `{a}`\n")
    for c in clusters:
        if c['area'] == a:
            L.append(section(c))
L.append('## Finding ID to cluster\n')
names = {'M': 'mechanics.md', 'G': 'independent_grok.md', 'P': 'petg_print.md', 'S': 'strength_petg.md', 'E': 'ergonomics_safety.md', 'C': 'cad_integrity.md', 'F': 'as_printed_fit.md'}
fm = d['finding_map']
title = {c['id']: c['title'] for c in clusters}
for p, fname in names.items():
    ids = sorted(k for k in fm if k.startswith(p + '-'))
    L.append(f"**{fname}** ({len(ids)} findings)\n")
    L.append('| Finding | Cluster | Cluster title |')
    L.append('|---|---|---|')
    for k in ids:
        L.append(f"| {k} | {fm[k]} | {cell(title[fm[k]])} |")
    L.append('')
L.append('## Checked and fine (merged from the reviews)\n')
for x in d.get('checked_and_fine', []):
    L.append(f"- {one(x)}")
L.append('\n## Not checked by any review\n')
for x in d.get('not_checked', []):
    L.append(f"- {one(x)}")
text = '\n'.join(L) + '\n'
sev_line = ', '.join(f"{len(by_sev.get(s, []))} {s}" for s in ('critical', 'major', 'minor', 'refuted') if by_sev.get(s))
st = {}
for k, v in verdicts.items():
    st[v['status']] = st.get(v['status'], 0) + 1
summary = f"**Counts after verification:** {sev_line}."
if verdicts:
    summary += ' **Verified clusters:** ' + ', '.join(f"{n} {s}" for s, n in sorted(st.items())) + '.'
else:
    summary += ' Verification pending.'
text = text.replace('SUMMARY_PLACEHOLDER', summary)
(review / 'CONSOLIDATED.md').write_text(text, encoding='utf-8')

# ---- self-check: every finding exactly once ----
exp = [f"{p}-{i:02d}" for p, n in dict(M=19, G=11, P=13, S=12, E=16, C=18, F=14).items() for i in range(1, n + 1)]
seen = {}
for c in clusters:
    for s in c['sources']:
        seen.setdefault(s, []).append(c['id'])
missing = [e for e in exp if e not in seen]
dup = {k: v for k, v in seen.items() if len(v) > 1}
unknown = [k for k in seen if k not in exp]
mapbad = [k for k in exp if fm.get(k) != (seen.get(k) or [None])[0]]
print(f"clusters {len(clusters)}; findings expected {len(exp)}; missing {missing}; duplicated {dup}; unknown {unknown}; finding_map mismatches {mapbad}")
print('severity after verification:', {k: len(v) for k, v in by_sev.items()})
print('CONSOLIDATED.md bytes:', len(text.encode('utf-8')))
for a in AREAS:
    print(a, (out / f'{a}.md').stat().st_size, 'bytes')
