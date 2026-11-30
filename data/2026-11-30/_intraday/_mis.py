"""TWSE MIS 即時報價（唯讀）。用法：_mis.py out.json code...（上櫃用 otc: 前綴）"""
import sys, json, time, urllib.request
out, codes = sys.argv[1], sys.argv[2:]
try:
    res = json.load(open(out, encoding='utf-8'))
except Exception:
    res = {}
def f(m, k):
    v = m.get(k)
    return None if v in (None, '-', '') else float(v.split('_')[0])
def ch(c):
    return 't00' if c == 't00' else c
for attempt in range(4):
    miss = [c for c in codes if c not in res]
    if not miss:
        break
    for i in range(0, len(miss), 5):
        ex = [f'tse_{ch(c)}.tw' for c in miss[i:i+5]]
        if attempt >= 2:
            ex = [f'otc_{c}.tw' for c in miss[i:i+5] if c != 't00'] or ex
        url = 'https://mis.twse.com.tw/stock/api/getStockInfo.jsp?ex_ch=' + '%7C'.join(ex) + '&json=1&delay=0'
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=20) as r:
                for m in json.load(r).get('msgArray', []):
                    px = f(m, 'z'); src = 'z'
                    if px is None:
                        for k in ('b', 'a', 'h'):
                            px = f(m, k)
                            if px:
                                src = k; break
                    if px:
                        res[m['c']] = dict(name=m.get('n'), price=px, src=src, open=f(m,'o'), high=f(m,'h'), low=f(m,'l'), prev=f(m,'y'), vol=f(m,'v'), date=m.get('d'), time=m.get('t'), ex=m.get('ex'))
        except Exception as e:
            print('batch error', e)
        time.sleep(3)
for c in codes:
    r = res.get(c)
    if not r:
        print(c, '查無'); continue
    r['chg'] = round((r['price']/r['prev']-1)*100, 2)
    print(c, r['name'], r['date'], r['time'], r['price'], f"({r['src']})", '開', r['open'], '高', r['high'], '低', r['low'], '昨', r['prev'], f"{r['chg']:+}%", '量', r['vol'])
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
