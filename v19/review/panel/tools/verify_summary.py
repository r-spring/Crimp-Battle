"""Collect every skeptic's JSON into one Markdown summary. Usage: python verify_summary.py <verify_dir>
Writes <verify_dir>/SUMMARY.md and prints it."""
import json, sys
from pathlib import Path
vd = Path(sys.argv[1])
rows = {}
for f in sorted(vd.glob('verify_*.json')):
    for e in json.loads(f.read_text(encoding='utf-8')):
        rows.setdefault(e['cluster'], []).append((f.stem, e))
def one(s):
    return ' '.join(str(s).split()).replace('|', '/')
L = ['# Skeptic verdicts, per cluster\n',
     'One block per verified cluster. *measure* skeptics re-measured the claim on v18\'s exported meshes with their own script',
     '(confirmed / partly / refuted). *consequence* skeptics tested whether the claimed effect and severity follow',
     '(confirmed / overstated / refuted). Full reasoning: the `<file>.md` beside this summary.\n']
for k in sorted(rows):
    L.append(f'## {k}\n')
    for stem, e in rows[k]:
        if e['role'] == 'measure':
            L.append(f"- **measure ({stem}): {e['verdict']}.** {one(e['reason'])}")
            for n in e.get('numbers', [])[:14]:
                L.append(f"  - {one(n.get('quantity'))}: claimed {one(n.get('claimed'))}; measured {one(n.get('measured'))}")
        else:
            L.append(f"- **consequence ({stem}): {e['verdict']}; severity supported: {e.get('severity_supported')}.** {one(e['reason'])}")
            L.append(f"  - Threshold: {one(e.get('threshold'))}")
            L.append(f"  - Conditions: {one(e.get('conditions'))}")
        L.append(f"  - Not checked: {one(e.get('not_checked'))}")
    L.append('')
text = '\n'.join(L)
(vd / 'SUMMARY.md').write_text(text, encoding='utf-8')
print(text)
