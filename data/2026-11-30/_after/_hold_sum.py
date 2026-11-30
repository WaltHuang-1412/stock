import json
d = json.load(open('data/2026-11-30/_after/chip_hold.json', encoding='utf-8'))
for c, r in d.items():
    s = r['summary']
    h = sorted(r['history'], key=lambda x: x['date'], reverse=True)
    print(c, r['stock_name'], h[0]['date'], 'today', h[0])
    print('   ', {k: v for k, v in s.items()}, 'mom', r['momentum']['change_pct'] if r.get('momentum') else None)
j = json.load(open('data/2026-11-30/_after/hold_rev/reversal_alerts.json', encoding='utf-8'))
print(json.dumps(j, ensure_ascii=False)[:1500])
