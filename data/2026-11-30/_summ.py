import json,re,sys
sys.path.insert(0,'scripts')
import settlement_checker as sc
D='data/2026-11-30'
txt=open(D+'/_chip_pool.txt',encoding='utf-8').read()
blocks=re.split(r'📊 (.+?)\((\w+)\) 籌碼分析',txt)
chip={}
for i in range(1,len(blocks),3):
    name,code,b=blocks[i],blocks[i+1],blocks[i+2]
    def g(p):
        m=re.search(p,b); return m.group(1) if m else None
    days=re.findall(r'^(\d{4}/\d\d/\d\d)\s+(\S+)\s+(\S+)\s+(\S+)',b,re.M)
    sec5=b.split('【近5天趨勢】')[-1]
    f5=re.search(r'近5天淨買超（外資）\s*:\s*([+\-\d,K]+)',sec5)
    t5=re.search(r'近5天淨買超（投信）\s*:\s*([+\-\d,K]+)',sec5)
    a5=re.search(r'近5天淨買超（三大法人）\s*:\s*([+\-\d,K]+)',sec5)
    chip[code]=dict(name=name,cum=g(r'累計淨買超（三大法人）:\s*([+\-\d,K]+)'),cumf=g(r'累計淨買超（外資）\s*:\s*([+\-\d,K]+)'),
      cumt=g(r'累計淨買超（投信）\s*:\s*([+\-\d,K]+)'),
      cons=g(r'真連續買超:\s*(\d+)'),bd=g(r'買超天數:\s*(\d+)'),sd=g(r'賣超天數:\s*(\d+)'),f5=f5.group(1) if f5 else None,
      t5=t5.group(1) if t5 else None,a5=a5.group(1) if a5 else None,
      mom=g(r'動能變化:\s*([+\-\d.]+)%'),today=days[0][1:] if days else None)
json.dump(chip,open(D+'/_chip_pool.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
rv={r['stock_code']:r['level'] for r in json.load(open(D+'/_pool_rev/reversal_alerts.json',encoding='utf-8'))}
top={s['code']:s for s in json.load(open('data/2026-11-27/institutional_top50.json',encoding='utf-8'))['stocks']}
pool=open(D+'/_pool.txt').read().split()
ser={}
for c in pool:
    s=sc.get_close_series(c)
    if s: ser[c]=[(str(d),v) for d,v in s[-25:]]
json.dump(ser,open(D+'/_series.json','w'))
elig=[]
print('chip',len(chip),'rv',len(rv),'series',len(ser))
stale=[c for c in ser if ser[c][-1][0][:10]!='2026-11-27']
print('stale',[(c,ser[c][-1]) for c in stale],'missing',[c for c in pool if c not in ser])
for c in pool:
    x=chip.get(c,{}); l=rv.get(c); mom=float(x.get('mom') or 0); s=top.get(c)
    v=[p for _,p in ser.get(c,[])]
    d5=(v[-1]/v[-6]-1)*100 if len(v)>5 else None
    why=[]
    if l in (3,4): why.append(f'L{l}')
    if mom>100: why.append('mom>100')
    if d5 is not None and d5>10: why.append('5d>10')
    if c not in ser or c not in chip: why.append('nodata')
    if not why: elig.append(c)
    print(c,x.get('name'),f"lv{l} mom{mom:+.0f} f5 {x.get('f5')} t5 {x.get('t5')} cum {x.get('cum')} cons{x.get('cons')} sd{x.get('sd')}",
      f"5d {d5:+.1f} c {v[-1]}" if d5 is not None else '', f"rk{s['avg_rank']}" if s else '-', ','.join(why))
open(D+'/_elig.txt','w').write(' '.join(elig))
print(len(elig),' '.join(elig))
