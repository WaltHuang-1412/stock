import sys, json, requests, urllib3, time
urllib3.disable_warnings()
sys.path.insert(0,'scripts')
import settlement_checker as sc
codes = ['2610','2412','5880','2867','6770','2337','2313','3090','1301','4938','2330','2886','2303','1101','3045','2409','2880']
off = {}
H={'User-Agent':'Mozilla/5.0'}
for i in range(3):
    try:
        j = requests.get('https://www.twse.com.tw/rwd/zh/afterTrading/MI_INDEX?date=20261201&type=ALLBUT0999&response=json', timeout=60, verify=False, headers=H).json()
        print('official date', j.get('date'), j.get('stat'))
        for t in j.get('tables', []):
            f = t.get('fields') or []
            if '證券代號' in f and '收盤價' in f:
                for row in t['data']:
                    if row[0] in codes:
                        off[row[0]] = {k: row[f.index(k)] for k in ['開盤價','最高價','最低價','收盤價','成交股數']}
            if '指數' in f:
                for row in t['data']:
                    if row[0] == '發行量加權股價指數': print('TAIEX', row)
        break
    except Exception as e:
        print('official fail', e); time.sleep(10)
res = {}
for c in codes:
    s = sc.get_close_series(c)
    tail = s[-4:] if s else None
    res[c] = {'series': tail, 'official': off.get(c)}
    print(c, [(str(a)[:10],b) for a,b in tail] if tail else None, '| TWSE', off.get(c))
json.dump(res, open('data/2026-12-01/_after/closes.json','w',encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
