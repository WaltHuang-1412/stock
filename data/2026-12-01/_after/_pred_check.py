import json

p = json.load(open('data/predictions/predictions.json', encoding='utf-8'))
print(p['2026-12-01'])
print({k: p[k] for k in ('settled_accuracy', 'settled_count', 'total_success', 'total_fail', 'holding_count')})
n = 0
for k, v in p.items():
    if isinstance(v, dict):
        for r in v.get('predictions', []):
            if r.get('settled_date') == '2026-12-01':
                n += 1
                print(k, r)
print('settled today', n)
