import re,json,sys
sys.path.insert(0,'scripts')
import settlement_checker as sc
D='data/2026-12-09'
txt=open(D+'/_chip.txt',encoding='utf-8').read()
blocks=re.split(r'📊 (\S+)\((\d{4})\) 籌碼分析',txt)
chip={}
for i in range(1,len(blocks),3):
    n,c,b=blocks[i],blocks[i+1],blocks[i+2]
    g=lambda p:(re.search(p,b) or [None,'?'])[1]
    chip[c]=dict(n=n,t10=g(r'累計淨買超（三大法人）: (\S+)'),f10=g(r'累計淨買超（外資）\s*: (\S+)'),sd=g(r'賣超天數: (\d+)'),cons=g(r'真連續買超: (\d+)'),t5=g(r'近5天淨買超（三大法人）: (\S+)'),f5=g(r'近5天淨買超（外資）\s*: (\S+)'),mom=g(r'動能變化: (\S+)%'),d1=g(r'2026/12/08\s+(\S+)'))
def m(f): return {x.get('code') or x.get('stock_code'):x for x in json.load(open(f'{D}/{f}.json',encoding='utf-8'))}
rv,pp,rev,eps,fr=[m(f) for f in ['reversal_alerts','price_position_check','revenue_check','eps_check','foreign_ratio_check']]
top=json.load(open('data/2026-12-08/institutional_top50.json',encoding='utf-8'))['stocks']
tm={r['code']:r for r in top if r['total']>0}
for c in open(D+'/_cands.txt').read().split():
    v=chip.get(c)
    if not v: print(c,'NOCHIP'); continue
    s=sc.get_close_series(c) or []
    chg5=round((s[-1][1]/s[-6][1]-1)*100,1) if len(s)>6 else None
    t=tm.get(c)
    L=rv.get(c,{}).get('level','?')
    print(c,v['n'],'L',L,'px',round(s[-1][1],2) if s else None,'' if s and str(s[-1][0])=='2026-12-08' else 'STALE','5d',chg5,'|d',v['d1'],'10T',v['t10'],'10F',v['f10'],'賣',v['sd'],'連',v['cons'],'5T',v['t5'],'5F',v['f5'],'mom',v['mom'],'|rk',t and t['avg_rank'],t and round(t['buy_ratio']),'|ma20',pp.get(c,{}).get('vs_ma20'),'pp',pp.get(c,{}).get('adj'),'rev',rev.get(c,{}).get('adj'),rev.get(c,{}).get('yoy'),'S' if rev.get(c,{}).get('stale') else '','eps',eps.get(c,{}).get('adj'),eps.get(c,{}).get('eps_yoy_pct'),'fr',fr.get(c,{}).get('ratio_change'),'S' if fr.get(c,{}).get('stale') else '')
