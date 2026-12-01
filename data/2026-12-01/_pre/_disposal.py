import sys, json, re
sys.path.insert(0, 'scripts')
import official_attention as oa
from datetime import date
data = oa.load()
d, a, w = oa.get_lists(data)
today = date.today()
rows = []
for r in data.get('twse_punish', []):
    if oa._period_active(r.get('DispositionPeriod', ''), today) and re.fullmatch(r'\d{4}', r['Code']):
        rows.append((r['Code'], r.get('Name'), r.get('DispositionPeriod'), r.get('ReasonsOfDisposition') or r.get('DispositionMeasures'), 'TWSE'))
for r in data.get('tpex_punish', []):
    c = r['SecuritiesCompanyCode']
    if oa._period_active(r.get('DispositionPeriod', ''), today) and re.fullmatch(r'\d{4}', c):
        rows.append((c, r.get('CompanyName'), r.get('DispositionPeriod'), r.get('DisposalCondition') or r.get('DispositionReasons'), 'TPEx'))
print('errors', data.get('errors'), 'fetched', data.get('fetched_at'))
print('disposed', len(d), 'attention', len(a), 'warn', len(w))
for x in sorted(set(rows)):
    print(x)
pool = open('data/2026-12-01/_pre/pool.txt').read().split()
nm = {r['code']: r['name'] for r in data['twse_notice']}
t86 = json.load(open('data/cache/twse_t86_20261130.json', encoding='utf-8'))
name = lambda c: (t86.get(c) or {}).get('name') or nm.get(c) or c
print('pool∩disposed', [(c, name(c)) for c in pool if c in d])
print('pool∩attention', [(c, name(c)) for c in pool if c in a])
print('pool∩warn', [(c, name(c)) for c in pool if c in w])
for c in '2412 2610 6770 2337 2313 3090 1301 4938 2330 2880 2603'.split():
    s = oa.get_status(c, data) or {}
    print(c, name(c), c in d, c in a, c in w, 'in10', s.get('in10'), 'in30', s.get('in30'), s.get('dates'))
