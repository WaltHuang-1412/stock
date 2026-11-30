import sys, json, requests, urllib3
sys.path.insert(0, 'scripts')
import reversal_alert as ra
urllib3.disable_warnings()
d, a = ra.fetch_twse_lists()
print('count', len(d), len(a))
print('disposal', sorted(d))
print('attention', sorted(a))
mine = ['2412', '2610', '2880', '2603', '2330', '6770', '2337', '2313', '3090', '1301', '4938', '2303', '3045', '1101', '2886', '1229', '4977', '1477', '2027', '2883']
print('hit disposal', [c for c in mine if c in d])
print('hit attention', [c for c in mine if c in a])
H = {'User-Agent': 'Mozilla/5.0'}
info = {}
for name, url in [('twse', 'https://openapi.twse.com.tw/v1/announcement/punish'),
                  ('tpex', 'https://www.tpex.org.tw/openapi/v1/tpex_disposal_information')]:
    try:
        info[name] = requests.get(url, headers=H, timeout=40, verify=False).json()
        print(name, len(info[name]), info[name][0] if info[name] else None)
    except Exception as e:
        print(name, 'fail', e)
json.dump(dict(disposal=sorted(d), attention=sorted(a), official=info),
          open('data/2026-11-30/_after/disposal.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for c in ('6456', '2314', '1802', '3406'):
    s = None
    try:
        s = json.load(open('data/cache/stock_names.json', encoding='utf-8')).get(c)
    except Exception:
        pass
    print(c, s)
