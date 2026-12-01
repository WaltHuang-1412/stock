# 取得今日 T86 快取。先試模組（ALL，執行期拉長 timeout）；失敗則以已下載的官方 ALLBUT0999 原始資料手工寫快取。
# 不修改 scripts/。手工快取筆數 <10000，隔日模組會自動以 ALL 修訂重抓覆蓋。
import sys, json, time
sys.path.insert(0, 'scripts')
import requests
import twse_institutional_cache as tc
D = '20261201'
_g = requests.get
def slow(url, *a, **k):
    k['timeout'] = 90
    return _g(url, *a, **k)
tc.requests.get = slow
time.sleep(10)
res = tc.fetch_all_institutional(D)
tc.requests.get = _g
if res:
    print('模組取得 ALL', len(res))
else:
    raw = json.load(open('data/2026-12-01/_after/t86_allbut0999_raw.json', encoding='utf-8'))
    assert raw['date'].replace('/', '') == D
    fm = {}
    for i, f in enumerate(raw['fields']):
        if '證券代號' in f: fm['code'] = i
        elif '證券名稱' in f: fm['name'] = i
        elif '外陸資買賣超股數(不含外資自營商)' in f: fm['foreign'] = i
        elif '投信買賣超股數' in f: fm['trust'] = i
        elif f == '自營商買賣超股數': fm['dealer'] = i
        elif '三大法人買賣超股數' in f: fm['total'] = i
    assert len(fm) == 6, fm
    n = lambda v: int(str(v).replace(',', ''))
    out = {}
    for row in raw['data']:
        c = row[fm['code']].strip()
        out[c] = dict(date=D, name=row[fm['name']].strip(), **{k: n(row[fm[k]]) // 1000 for k in ('foreign', 'trust', 'dealer', 'total')})
    prev = json.load(open('data/cache/twse_t86_20261130.json', encoding='utf-8'))
    same = sum(1 for c in out if c in prev and out[c]['total'] == prev[c]['total'])
    print('與前一日 total 相同比例', same, '/', len(out))
    assert same < 0.6 * len(out), '疑似前一日資料'
    out[tc.METADATA_KEY] = D
    json.dump(out, open(tc._cache_path(D), 'w', encoding='utf-8'), ensure_ascii=False)
    print('手工寫入快取 ALLBUT0999', len(out) - 1)
for c in ['2412','2610','5880','6770','2337','2313','3090','1301','4938','2330','2886','2880']:
    d = json.load(open(tc._cache_path(D), encoding='utf-8')).get(c)
    print(c, d and (d['name'], d['foreign'], d['trust'], d['dealer'], d['total']))
