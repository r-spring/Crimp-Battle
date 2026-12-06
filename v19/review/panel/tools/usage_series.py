"""Print the last N usage readings of an Entomatical usage history file. Usage: python usage_series.py <history.jsonl> [N]"""
import json, sys, datetime
rows = [json.loads(l) for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 20
for r in rows[-n:]:
    t = datetime.datetime.fromtimestamp(r['at'] / 1000).strftime('%m-%d %H:%M')
    sc = ', '.join(f"{s['name']} {s['pct']}%" for s in r.get('scoped', []))
    print(t, 'week', r.get('week'), '|', sc)
