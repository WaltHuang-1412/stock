exec(open('data/2026-12-10/_sum.py',encoding='utf-8').read())
modA=json.load(open(D+'/catalyst_preposition_scan.json',encoding='utf-8'))
A={x.get('code') or x.get('stock_code'):l for l,k in ((3,'l3_stocks'),(2,'l2_stocks'),(1,'l1_stocks')) for x in modA[k]}
disp={'2313','6213'}
B_early={'2451','3006','4958'}
# code:(時事,產業,冷門模式扣分,超強催化覆寫)
J={'1303':(18,13,0,False),'2002':(15,16,0,False),'2886':(20,14,0,True),'2412':(15,16,0,False),'2355':(12,10,0,False),'9904':(8,10,0,False),
'2884':(20,14,0,True),'1229':(12,10,0,False),'2317':(21,19,-5,True),'2603':(14,16,0,False),'3045':(15,16,0,False),'9933':(14,14,-5,False),
'2887':(13,14,0,False),'2880':(20,14,0,True),'2382':(22,19,-5,True),'2609':(14,14,0,False),'1808':(12,10,0,False),'2542':(12,10,0,False),
'1326':(9,15,0,False),'3706':(21,14,0,True),'2855':(11,10,0,False),'2316':(17,13,0,False),'2548':(12,10,0,False),'6176':(10,10,0,False),
'2371':(14,13,-5,False),'3189':(18,15,0,False),'9910':(9,10,0,False),'9945':(12,10,0,False),'2481':(12,10,0,False),'2501':(12,10,0,False),
'3042':(17,13,-5,False),'6239':(22,16,-5,True),'2344':(21,17,-5,True),'6669':(22,18,-5,True),'6805':(14,14,0,False),'5388':(18,13,0,True),
'3715':(18,13,0,False),'5876':(14,14,0,False),'3481':(18,14,-5,True),'3231':(22,18,-5,True),'6443':(18,10,0,False),'2105':(10,10,0,False),
'2301':(15,15,0,False),'3044':(18,15,0,False),'2377':(15,13,0,True),'2323':(14,8,0,False),'2451':(20,13,0,True),'3006':(21,13,0,True),
'4958':(20,15,0,True),'2408':(21,19,-5,True),'8150':(21,14,0,True),'2357':(21,15,0,True),'2308':(21,18,0,True),'2376':(21,15,0,True),
'2353':(21,14,0,True),'2454':(22,19,0,True),'3661':(23,18,0,True),'3443':(23,18,0,True),'3711':(21,18,0,True),'3037':(18,19,0,False),
'8046':(18,17,0,False),'2303':(18,18,0,False),'2345':(22,18,0,True),'6285':(21,14,0,True),'4906':(21,14,0,True),'2327':(18,17,-5,False)}
out=[]
for c in open(D+'/_cands.txt').read().split():
    news,ind,pen,ov=J[c]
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
    ch=fr[c]['ratio_change'] or 0
    if fr[c].get('stale'): ch=0
    lead={'2317':-5,'2308':-5}.get(c,0)
    mod={'訊號A':{3:15,2:10}.get(A.get(c),0),'訊號B':5 if c in B_early else 0,'營收':rev[c]['adj'],'EPS':eps[c]['adj'],'持股比':5 if ch>0.5 else -3 if ch<=-0.1 else 0,'冷門模式':pen,'反轉':{2:-15,1:-5}.get(L,0),'龍頭':lead}
    neg=sum(x for x in mod.values() if x<0)+(m if m is not None and m<0 else 0)
    base=news+inst+ind+tech+px
    tot=None if m is None else base+m+sum(mod.values())+max(0,-20-neg)
    ex=[]
    if c in disp: ex.append('處置')
    if L in (3,4): ex.append(f'L{L}')
    if m is None: ex.append('動能>100%')
    if float(v['t10'].replace(',','').replace('K','000').replace('+',''))<0: ex.append('10日累計負')
    if float(v['f5'].replace(',','').replace('K','000').replace('+',''))<0: ex.append('外資5日負')
    if cons<3: ex.append(f'真連買{cons}')
    if not t and 0<=pp[c]['vs_ma20']<=5: ex.append('現身門檻')
    out.append((tot if tot is not None else -999,c,v['n'],ex,dict(時=news,法=inst,產=ind,技=tech,價=px,動=m,**{k:x for k,x in mod.items() if x})))
for tot,c,n,ex,bd in sorted(out,reverse=True):
    print(c,n,tot if tot>-999 else '—',','.join(ex) or '✅全過',bd if tot>-999 else '')
