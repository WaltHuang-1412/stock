import json
D = 'data/2026-11-30'
J = lambda p: json.load(open(p, encoding='utf-8'))
top = [s['code'] for s in J(D + '/institutional_top50.json')['stocks'] if s['total'] > 0][:50]
prep = J(D + '/_after/catalyst_preposition_scan_after.json')
pa = [s['code'] for k in ('l3_stocks', 'l2_stocks', 'l1_stocks') for s in prep.get(k, [])]
base = open(D + '/_pool.txt', encoding='utf-8-sig').read().split()
extra = ['3008', '3023', '3017', '1513', '1519', '1503', '2049', '2231', '5284', '2468', '1808', '6949', '1528', '3714', '1303']
track = {'2412', '2610', '2880', '2603'}
pool = []
for c in top + pa + base + extra:
    if c not in pool:
        pool.append(c)
open(D + '/_after/pool.txt', 'w').write(' '.join(pool))
print(len(top), len(pa), len(base), '->', len(pool))
