"""Print one line per skeptic entry: cluster, file, role, verdict, severity supported. Usage: python verdict_table.py <verify_dir> [clusters.json]"""
import json, sys
from pathlib import Path
vd = Path(sys.argv[1])
sev = {}
if len(sys.argv) > 2:
    sev = {c['id']: c['severity'] for c in json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))['clusters']}
rows = []
for f in sorted(vd.glob('verify_*.json')):
    for e in json.loads(f.read_text(encoding='utf-8')):
        rows.append((e['cluster'], f.stem, e['role'], e['verdict'], e.get('severity_supported', '')))
for r in sorted(rows):
    print(f"{r[0]}  consolidated={sev.get(r[0], '?'):8s} {r[1]:10s} {r[2]:11s} {r[3]:10s} {r[4]}")
