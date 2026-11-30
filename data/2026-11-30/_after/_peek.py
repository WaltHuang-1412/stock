import json, sys
sys.path.insert(0, 'scripts')
import settlement_checker as sc
A = 'data/2026-11-30/_after'
J = lambda p: json.load(open(p, encoding='utf-8'))
S = J(A + '/pool_summary.json')
rv = {r['stock_code']: r for r in J(A + '/pool/reversal_alerts.json')}
chip = J(A + '/chip_pool.json')
for c in ['2891', '2317', '2353', '3406', '6412', '2371', '6505', '2027', '2883', '1216', '9945', '4763', '2892', '2880', '2885', '2615', '2890', '2884', '2330', '2454', '3711', '1303', '3231']:
    v = S.get(c)
    r = rv.get(c, {})
    if v:
        print(c, v['name'], 'L', r.get('level'), 'f5', v['f5'], 't10', v['t10'], 'mom', round(v['mom'] or 0), 'd5', v['d5'], 'v20', v['v20'], 'today', v['today'], 'top', v['intop'])
    else:
        print(c, 'not in summary', r.get('level'))
for lv in (4, 3, 2):
    print('L%d' % lv, [(c, S[c]['name']) for c in S if S[c]['lv'] == lv])
s = sc.get_close_series('2385')
if s:
    print('2385', s[-1], round((s[-1][1] / s[-6][1] - 1) * 100, 2), rv.get('2385', {}).get('level'), chip.get('2385', {}).get('summary'))
else:
    print('2385 series still missing')
print('missing rev', [c for c in open(A + '/pool.txt').read().split() if c not in rv])
