"""軌道B 候選初篩（唯讀）：11-27 TOP50 買超 ×（>5K 張 或 avg_rank<=30）× 今日漲幅<3% × 非軌道A；現價取 TWSE MIS"""
import json, sys, subprocess
I = 'data/2026-11-30/_intraday'
t = json.load(open('data/2026-11-27/institutional_top50.json', encoding='utf-8'))
TRACK_A = {'2610', '2412', '2880', '2603'}
sel = [s for s in t['stocks'] if s['total'] > 0 and (s['total'] / 1000 > 5000 or s['avg_rank'] <= 30)]
codes = [s['code'] for s in sel]
subprocess.run([sys.executable, I + '/_mis.py', I + '/mis_pool.json'] + codes, check=True, stdout=subprocess.DEVNULL)
q = json.load(open(I + '/mis_pool.json', encoding='utf-8'))
print('TOP50 買超', sum(1 for s in t['stocks'] if s['total'] > 0), '符合張數/排名', len(sel))
rows = []
for s in sel:
    c = s['code']; r = q.get(c)
    if not r:
        print('查無', c, s['name']); continue
    ok = r['chg'] < 3 and c not in TRACK_A
    rows.append(dict(code=c, name=s['name'], lots=round(s['total'] / 1000), rank=s['avg_rank'], price=r['price'], chg=r['chg'], d5=s['5day_change'], track_a=c in TRACK_A, ok=ok))
    print(('✔' if ok else ' '), c, s['name'], f"{round(s['total']/1000):+}張 rk{s['avg_rank']} 現{r['price']} 昨{r['prev']} {r['chg']:+}% 5日{s['5day_change']:+}", 'A' if c in TRACK_A else '')
json.dump(rows, open(I + '/pool.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('候選', ' '.join(r['code'] for r in rows if r['ok']))
