import json
D = 'data/2026-12-01'; A = D + '/_after'
J = lambda p: json.load(open(p, encoding='utf-8'))
top = [s['code'] for s in J(D + '/institutional_top50.json')['stocks'] if s['total'] > 0][:50]
prep = J(A + '/catalyst_preposition_scan_after.json')
pa = [s['code'] for k in ('l3_stocks', 'l2_stocks', 'l1_stocks') for s in prep.get(k, [])]
base = open(D + '/_pre/pool.txt', encoding='utf-8-sig').read().split()
extra = ['4571', '2634', '3023', '3045', '2618']
track = ['2412', '2610', '5880']
pool = []
for c in top + pa + base + extra + track:
    if c not in pool:
        pool.append(c)
open(A + '/pool.txt', 'w').write(' '.join(pool))
print(len(top), len(pa), len(base), '->', len(pool))
