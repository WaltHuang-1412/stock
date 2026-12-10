import sys
sys.path.insert(0,'scripts')
import settlement_checker as sc
import re,json,os
D='data/2026-12-10'
txt=open(D+'/_chip.txt',encoding='utf-8').read()
blocks=re.split(r'📊 (\S+)\((\d{4})\) 籌碼分析',txt)
chip={}
for i in range(1,len(blocks),3):
    n,c,b=blocks[i],blocks[i+1],blocks[i+2]
    g=lambda p:(re.search(p,b) or [None,'?'])[1]
    chip[c]=dict(n=n,t10=g(r'累計淨買超（三大法人）: (\S+)'),f10=g(r'累計淨買超（外資）\s*: (\S+)'),sd=g(r'賣超天數: (\d+)'),cons=g(r'真連續買超: (\d+)'),t5=g(r'近5天淨買超（三大法人）: (\S+)'),f5=g(r'近5天淨買超（外資）\s*: (\S+)'),mom=g(r'動能變化: (\S+)%'),d1=g(r'2026/12/09\s+(\S+)'))
def m(f):
    p=f'{D}/{f}.json'
    return {x.get('code') or x.get('stock_code'):x for x in json.load(open(p,encoding='utf-8'))} if os.path.exists(p) else {}
rv,pp,rev,eps,fr=[m(f) for f in ['reversal_alerts','price_position_check','revenue_check','eps_check','foreign_ratio_check']]
top=json.load(open('data/2026-12-09/institutional_top50.json',encoding='utf-8'))['stocks']
tm={r['code']:r for r in top if r['total']>0}
