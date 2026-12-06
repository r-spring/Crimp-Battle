"""Print a compact view of clusters.json. Usage: python dump_clusters.py <clusters.json> <mode> [ids...]
modes: corr (corroboration notes), disp (disagreements), verify (verify_measure / verify_consequence),
       full (everything for the given ids), user (user feature notes), iface (interfaces)"""
import json, sys
path, mode = sys.argv[1], sys.argv[2]
ids = set(sys.argv[3:])
d = json.load(open(path, encoding='utf-8'))
cl = d['clusters']
def short(s, n=600):
    s = ' '.join(str(s).split())
    return s if len(s) <= n else s[:n] + ' ...'
if mode == 'iface':
    for i in d['interfaces']:
        print(f"* {i['name']} | {','.join(i['areas'])} | {','.join(i['clusters'])}\n    {short(i['note'], 900)}")
    sys.exit()
for c in cl:
    if ids and c['id'] not in ids:
        continue
    head = f"{c['id']} [{c['area']}/{c['severity']}{'/Q' if c['is_question'] else ''}] {c['title']}"
    if mode == 'corr' and c['corroborated']:
        print(head); print('   CORR:', short(c['corroboration_note'])); print()
    elif mode == 'disp' and c['disputed_fact']:
        print(head); print('   DISP:', short(c['disagreements'], 900)); print()
    elif mode == 'verify' and c['needs_verification']:
        print(head); print('   M:', short(c['verify_measure'], 500)); print('   C:', short(c['verify_consequence'], 500)); print()
    elif mode == 'user' and c['changes_user_feature']:
        print(head); print('   USER:', short(c['user_feature_note'], 700)); print()
    elif mode == 'full':
        print(head)
        for k in ('severity_reason', 'where', 'claim', 'effect', 'disagreements', 'corroboration_note', 'user_feature_note', 'verify_measure', 'verify_consequence'):
            print(f'   {k}:', short(c[k], 1500))
        for s in c['source_numbers']:
            print('   NUM', s['id'], f"({s['method']}):", short(s['numbers'], 500))
        for s in c['proposed_fixes']:
            print('   FIX', s['id'] + ':', short(s['fix'], 700))
        print()
