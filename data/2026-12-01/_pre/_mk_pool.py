import json, sys
D = 'data/2026-12-01'
J = lambda p: json.load(open(p, encoding='utf-8'))
top = [s['code'] for s in J('data/2026-11-30/institutional_top50.json')['stocks'] if s['total'] > 0]
prep = J(D + '/catalyst_preposition_scan.json')
pa = [s['code'] for k in ('l3_stocks', 'l2_stocks', 'l1_stocks') for s in prep.get(k, [])]
th = J(D + '/catalyst_theme_signals.json')
mb = [c['code'] for c in th['preposition_candidates']]
base = open('data/2026-11-30/_after/pool.txt', encoding='utf-8-sig').read().split()
track_b = '''2317 2382 3231 6669 2356 2324 3706 2357 2376 4938 1504 5284 6290 3653 3661 2308 2395 3711 2454 2303 6770 2449 3037 2345 2059 7769 3665 2392 2371
2891 2880 2886 2892 2890 2884 2801 2834 3702 5880 2883 2882 2881 2887 5876
2603 2609 2615 2637 2636 2606 2618 2610 2646 6505 1303 1326 1301 1305 9908 2641
3443 2330 3035 4966 5269 6139 3008 3406 2409 3481 6285 2332 4956 2313 6412 2485 6443 3576 2464
2408 2344 2337 4967 8271 2451 6239 6531 2353 5536 2404 6196 6515 3131 3583 2467
3189 2383 2368 8046 4958 6269 8039 3044 6672 6213 1815 1802 2327 2492 3026 3090 6168 3042 2375 2478
2351 2023 2474 3029 2412 2468 2049 3019 2359 1519 1513 1503 1514 2301 6282 3017 2421 8996 1605 2002 2027 2634 2645 3023
2547 2850 2910 2431 3021 1598 1443 1477 9945 6409'''.split()
hold = '6770 2337 2313 3090 1301 4938 2330 2412 2610'.split()
pool = []
for c in top + pa + mb + base + track_b + hold:
    if c not in pool:
        pool.append(c)
open(D + '/_pre/pool.txt', 'w').write(' '.join(pool))
print(len(top), len(pa), len(mb), len(base), len(track_b), '->', len(pool))
