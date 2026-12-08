import re,json,sys
sys.path.insert(0,'scripts')
D='data/2026-12-08'
txt=open(D+'/_chip.txt',encoding='utf-8').read()
blocks=re.split(r'📊 (\S+)\((\d{4})\) 籌碼分析',txt)
chip={}
for i in range(1,len(blocks),3):
    n,c,b=blocks[i],blocks[i+1],blocks[i+2]
    g=lambda p:(re.search(p,b) or [None,'?'])[1]
    chip[c]=dict(n=n,t10=g(r'累計淨買超（三大法人）: (\S+)'),f10=g(r'累計淨買超（外資）\s*: (\S+)'),sd=g(r'賣超天數: (\d+)'),cons=g(r'真連續買超: (\d+)'),t5=g(r'近5天淨買超（三大法人）: (\S+)'),f5=g(r'近5天淨買超（外資）\s*: (\S+)'),mom=g(r'動能變化: (\S+)%'),d1=g(r'2026/12/07\s+(\S+)'))
def load(f):
    d=json.load(open(f'{D}/{f}',encoding='utf-8'));return d
for f in ['reversal_alerts.json','price_position_check.json','revenue_check.json','eps_check.json','foreign_ratio_check.json']:
    d=load(f); s=json.dumps(d,ensure_ascii=False); print(f,s[:500])
top=json.load(open('data/2026-12-07/institutional_top50.json',encoding='utf-8'))['stocks']
tm={r['code']:r for r in top}
import settlement_checker as sc
for c,v in chip.items():
    s=sc.get_close_series(c) or []
    chg5=round((s[-1][1]/s[-6][1]-1)*100,1) if len(s)>6 else None
    px=s[-1][1] if s else None
    day=s[-1][0] if s else None
    t=tm.get(c)
    print(c,v['n'],'px',px,'' if str(day)=='2026-12-07' else day,'5d',chg5,'| 1207',v['d1'],'10T',v['t10'],'10F',v['f10'],'賣日',v['sd'],'連',v['cons'],'5T',v['t5'],'5F',v['f5'],'mom',v['mom'],'| rank',t and t['avg_rank'],t and round(t['buy_ratio']))
