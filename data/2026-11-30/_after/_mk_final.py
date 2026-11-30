import json
D = 'data/2026-11-30'
A = D + '/_after'
J = lambda p: json.load(open(p, encoding='utf-8'))
S = J(A + '/pool_summary.json')
top = [s['code'] for s in J(D + '/institutional_top50.json')['stocks'] if s['total'] > 0][:50]
prep = J(A + '/catalyst_preposition_scan_after.json')
pa = [s['code'] for k in ('l3_stocks', 'l2_stocks', 'l1_stocks') for s in prep.get(k, [])]
sel = []


def add(c):
    if c not in sel:
        sel.append(c)


for c in top + pa:
    v = S.get(c)
    if v and v['lv'] not in (3, 4):
        add(c)
for c, v in S.items():
    if v['lv'] in (0, 1) and not ((v['mom'] or 0) > 100) and not v['d5'] > 10:
        add(c)
for c in ('2412', '2610', '2880', '2603'):
    add(c)
open(A + '/finalists.txt', 'w').write(' '.join(sel))
print(len(sel), ' '.join(sel))
print('TOP50 with L3/L4:', [(c, S[c]['name'], S[c]['lv']) for c in top if c in S and S[c]['lv'] in (3, 4)])
print('TOP50 missing:', [c for c in top if c not in S])
