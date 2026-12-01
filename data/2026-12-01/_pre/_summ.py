import json,re,sys
sys.path.insert(0,'scripts')
import settlement_checker as sc
D='data/2026-12-01'; P=D+'/_pre'
txt=open(P+'/chip_pool.txt',encoding='utf-8').read()
blocks=re.split(r'📊 (.+?)\((\w+)\) 籌碼分析',txt)
chip={}
for i in range(1,len(blocks),3):
    name,code,b=blocks[i],blocks[i+1],blocks[i+2]
    def g(p):
        m=re.search(p,b); return m.group(1) if m else None
    days=re.findall(r'^(\d{4}/\d\d/\d\d)\s+(\S+)\s+(\S+)\s+(\S+)',b,re.M)
    sec5=b.split('【近5天趨勢】')[-1]
    f=lambda p: (re.search(p,sec5).group(1) if re.search(p,sec5) else None)
    chip[code]=dict(name=name,cum=g(r'累計淨買超（三大法人）:\s*([+\-\d,K]+)'),cumf=g(r'累計淨買超（外資）\s*:\s*([+\-\d,K]+)'),
      cumt=g(r'累計淨買超（投信）\s*:\s*([+\-\d,K]+)'),
      cons=g(r'真連續買超:\s*(\d+)'),bd=g(r'買超天數:\s*(\d+)'),sd=g(r'賣超天數:\s*(\d+)'),
      f5=f(r'近5天淨買超（外資）\s*:\s*([+\-\d,K]+)'),t5=f(r'近5天淨買超（投信）\s*:\s*([+\-\d,K]+)'),a5=f(r'近5天淨買超（三大法人）\s*:\s*([+\-\d,K]+)'),
      mom=g(r'動能變化:\s*([+\-\d.]+)%'),today=days[0] if days else None,first_day=days[0][0] if days else None)
json.dump(chip,open(P+'/chip_pool.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
pool=open(P+'/pool.txt').read().split()
ser={}
for c in pool:
    s=sc.get_close_series(c)
    if s: ser[c]=[(str(d),v) for d,v in s[-25:]]
json.dump(ser,open(P+'/series.json','w'))
stale=[(c,ser[c][-1]) for c in ser if ser[c][-1][0][:10]!='2026-11-30']
print('chip',len(chip),'series',len(ser),'stale',stale,'missing',[c for c in pool if c not in ser])
print('first_day set',set(v['first_day'] for v in chip.values()))
print('no chip',[c for c in pool if c not in chip])
elig=[]
for c in pool:
    x=chip.get(c)
    if not x or c not in ser: continue
    mom=float(x.get('mom') or 0); v=[p for _,p in ser[c]]
    d5=(v[-1]/v[-6]-1)*100
    if d5<=10: elig.append(c)
open(P+'/elig.txt','w').write(' '.join(elig))
print(len(elig))
