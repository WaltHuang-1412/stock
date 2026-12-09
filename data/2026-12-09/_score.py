import json,re,io,contextlib,sys
exec(open('data/2026-12-09/_sum.py',encoding='utf-8').read().split("for c in open(D+'/_cands.txt')")[0])
def num(s):
    s=s.replace(',','').replace('+','')
    return float(s[:-1])*1000 if s.endswith('K') else float(s)
modA=json.load(open(D+'/catalyst_preposition_scan.json',encoding='utf-8'))
A={x.get('code') or x.get('stock_code'):l for l,k in ((3,'l3_stocks'),(2,'l2_stocks'),(1,'l1_stocks')) for x in modA[k]}
# (時事, 產業, 產業扣分, 超強催化覆寫)
J={'3481':(20,14,0,True),'9933':(14,14,-5,False),'3706':(21,14,0,True),'1216':(13,14,0,False),'1301':(9,16,0,False),
'6239':(18,16,0,False),'2382':(22,19,-5,True),'2002':(15,16,0,False),'4938':(12,15,0,False),'2542':(12,10,0,False),
'1808':(12,10,0,False),'1504':(14,14,0,False),'2371':(14,13,0,False),'6116':(10,10,0,False),'2353':(21,14,0,True),
'2412':(15,16,0,False),'3231':(22,18,-5,True),'6505':(9,16,0,False),'1229':(12,10,0,False),'5880':(20,14,-5,False),'2501':(12,10,0,False),'2327':(18,17,-5,False),'2345':(22,18,0,True)}
for c,(news,ind,pen,ov) in J.items():
    v=chip[c]; t=tm.get(c); mom=float(v['mom'].replace('+','')); cons=int(v['cons']); L=rv.get(c,{}).get('level')
    if t:
        r=t['avg_rank']; inst=21 if r<=10 else 18 if r<=20 else 14 if r<=35 else 10
        inst+=2 if t['buy_ratio']>20 else 1 if t['buy_ratio']>10 else 0
        inst+=1 if t['foreign']>0 and t['trust']>0 else 0
    else: inst=6
    inst=min(25,inst+(1 if cons>=5 else 0))
    if int(v['sd'])==6: inst-=5
    if int(v['sd'])>=7: inst=min(inst,15)
    tech = 5 if L and L>=2 else 14 if (mom<-30 and cons>=3) else 12 if (mom<0 or 3<=cons<=4) else 10
    px=pp[c]['adj']
    m = 15 if mom<-30 else 10 if mom<0 else 0 if mom<=50 else -10 if mom<=100 else (0 if ov else None)
    mod={'訊號A':{3:15,2:10}.get(A.get(c),0),'營收':rev[c]['adj'],'EPS':eps[c]['adj'],'持股比':5 if (fr[c]['ratio_change'] or 0)>0.5 else -3 if (fr[c]['ratio_change'] or 0)<=-0.1 else 0,'冷門模式':pen,'反轉':{2:-15,1:-5}.get(L,0)}
    base=news+inst+ind+tech+px
    tot=None if m is None else base+m+sum(mod.values())
    print(c,v['n'],'總',tot if tot is not None else '排除(動能>100%)','| 時',news,'法',inst,'產',ind,'技',tech,'價',px,'動',m,{k:x for k,x in mod.items() if x})
