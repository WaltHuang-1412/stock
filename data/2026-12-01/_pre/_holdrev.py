import json,re
r={x['stock_code']:x for x in json.load(open('data/2026-12-01/_pre/pool_rev/reversal_alerts.json',encoding='utf-8'))}
c=json.load(open('data/2026-12-01/_pre/chip_pool.json',encoding='utf-8'))
print(list(r['2330'].keys()))
for k in '2412 2610 6770 2337 2313 3090 1301 4938 2330 2880 2603'.split():
    x=r[k]; y=c[k]
    print(k,y['name'],'L',x['level'],x.get('alert_reason'),'| ratio',x.get('sell_ratio'),'| today',y['today'][1:],'cum',y['cum'],y['cumf'],y['cumt'],'f5',y['f5'],'t5',y['t5'],'cons',y['cons'],'bd/sd',y['bd'],y['sd'],'mom',y['mom'])
