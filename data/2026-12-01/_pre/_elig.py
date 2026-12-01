import json
D='data/2026-12-01'; P=D+'/_pre'
J=lambda p: json.load(open(p,encoding='utf-8'))
chip=J(P+'/chip_pool.json'); ser=J(P+'/series.json')
rv={r['stock_code']:r['level'] for r in J(P+'/pool_rev/reversal_alerts.json')}
top={s['code']:s for s in J('data/2026-11-30/institutional_top50.json')['stocks']}
idx=lambda f:{x['code']:x for x in J(D+'/'+f)}
rev,ep,fr,pp=[idx(f) for f in ('revenue_check.json','eps_check.json','foreign_ratio_check.json','price_position_check.json')]
prep=J(D+'/catalyst_preposition_scan.json')
lv={s['code']:k for k in ('l3_stocks','l2_stocks','l1_stocks') for s in prep[k]}
buckets={'L34':[],'5d':[],'mom':[],'ok':[],'nodata':[]}
for c in open(P+'/pool.txt').read().split():
    x=chip.get(c); l=rv.get(c)
    if not x: buckets['nodata'].append(c); continue
    v=[p for _,p in ser[c]]; d5=(v[-1]/v[-6]-1)*100; mom=float(x['mom'] or 0)
    key='L34' if l in (3,4) else '5d' if d5>10 else 'mom' if mom>100 else 'ok'
    buckets[key].append((c,x['name'],l,round(d5,1),mom,x['f5'],top.get(c,{}).get('avg_rank')))
for k,v in buckets.items():
    print('=====',k,len(v))
    if k=='nodata': print(v); continue
    for r in v:
        c=r[0]
        if k in ('L34',):
            continue
        if k in ('5d','mom'):
            print(c,r[1],f'L{r[2]} 5d{r[3]:+} mom{r[4]:+.0f} f5 {r[5]} rk{r[6]}')
            continue
        x=chip[c]
        print(c,r[1],f"L{r[2]} 5d{r[3]:+} mom{r[4]:+.0f} f5 {r[5]} t5 {x['t5']} cum {x['cum']} cons{x['cons']} sd{x['sd']} rk{r[6]} ma20 {pp.get(c,{}).get('vs_ma20')} pp{pp.get(c,{}).get('adj')} rev{rev.get(c,{}).get('adj')} eps{ep.get(c,{}).get('adj')}({str(ep.get(c,{}).get('latest_quarter'))[5:7]}) fr{(fr.get(c,{}).get('suggestion') or '')[:3]} {lv.get(c,'')[:2]} {ser[c][-1][1]}")
print('L34:',' '.join(f'{r[0]}{r[1]}(L{r[2]})' for r in buckets['L34']))
