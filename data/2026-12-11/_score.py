exec(open('data/2026-12-11/_sum.py',encoding='utf-8').read())
prep=json.load(open(D+'/catalyst_preposition_scan.json',encoding='utf-8'))
A={}
for k,l in [('l3_stocks',3),('l2_stocks',2),('l1_stocks',1)]:
    for x in prep[k]: A[x.get('code') or x.get('stock_code') or x.get('symbol')]=l
lead={}
for a in json.load(open(D+'/us_leader_alerts.json',encoding='utf-8'))['alerts']:
    for s in a.get('affected_stocks',a.get('tw_stocks',[])):
        code=s.get('code') or s.get('symbol') if isinstance(s,dict) else s
        lv=a.get('level'); lead[code]=min(lead.get(code,0),-15 if lv==2 else -5)
# (時事, 產業, 對應主題, 催化對齊)
J={'2610':(15,13,'航空客貨運(觀察)',0),'3481':(12,13,'先進封裝(中)',0),'2303':(17,16,'成熟製程漲價(強,中系競爭)',0),'1802':(18,14,'ABF/玻纖布漲價(強)',1),
'2892':(20,14,'升息利差(超強)',1),'2887':(10,13,'金控裁罰',0),'2002':(15,16,'鋼鐵漲價(中)',1),'2352':(9,10,'無提及',0),'2834':(20,13,'升息利差(超強)',1),'1409':(16,10,'關稅轉單(強)',1),
'6770':(17,13,'成熟製程漲價(強)',0),'6285':(20,14,'低軌衛星(超強,輪動)',1),'2408':(18,16,'DRAM現貨轉弱',0),'2412':(15,18,'防禦輪動(中)',1),'2327':(17,18,'被動元件(強)',0),
'9904':(9,10,'無',0),'9105':(9,9,'無提及',0),'3702':(20,14,'AI伺服器/營收創高',0),'1229':(13,10,'籌資擴產(中)',0),'2884':(18,15,'升息利差(超強)',1),'2368':(16,16,'PCB漲價(強)',0),
'2882':(13,15,'金控裁罰',0),'9933':(13,13,'重電(中)',0),'6505':(13,14,'中東油價(中)',0),'1102':(13,14,'中國政策/營收',0),'2633':(9,10,'無提及',0),'2323':(9,8,'無提及',0),
'3704':(17,11,'PQC(強)',1),'9945':(9,10,'無提及',0),'2454':(23,19,'ASIC(超強)',1),'2542':(10,10,'房市偏空',0),'5876':(12,13,'裁罰偏空',0),'1216':(15,16,'防禦輪動(中)',1),
'3023':(18,14,'高階測試/機器人(強)',1),'3035':(21,14,'ASIC(超強)',1),'3045':(15,16,'防禦輪動(中)',1),'2105':(10,12,'歐盟防衛(觀察)',0),'2301':(16,15,'AI電力(中)',0),
'6239':(20,14,'DRAM(超強但方向↓)',0),'3406':(20,14,'光通訊(超強)/蘋果↓',0),'3044':(18,14,'PCB漲價(強)',1),'5388':(11,11,'無提及',0),'2504':(10,10,'營建',0),'2515':(9,9,'無提及',0),
'2886':(20,17,'升息利差(超強)',1),'5880':(20,16,'升息利差(超強)',1),'4904':(15,16,'防禦輪動(中)',1),'2382':(22,19,'AI伺服器↓',0)}
cold={'6239':-5,'2382':-5,'2408':-5,'2327':-5}
res=[]
for c,(nw,ind,th,al) in J.items():
    v=chip[c]; s=sc.get_close_series(c); chg5=(s[-1][1]/s[-6][1]-1)*100
    L=rv.get(c,{}).get('level',0); t=tm.get(c); cons=int(v['cons']); mom=float(v['mom'].replace('+','')); sd=int(v['sd'])
    if t:
        r=t['avg_rank']; leg=21 if r<=10 else 18 if r<=20 else 14 if r<=35 else 10
        br=t['buy_ratio']; leg+=2 if br>20 else 1 if br>=10 else 0
        leg+=1 if t['foreign']>0 and t['trust']>0 else 0
    else: leg=6
    leg+=1 if cons>=5 else 0; leg=min(25,leg)
    if sd>=7: leg=min(leg,15)
    elif sd==6: leg-=5
    tech=(14 if cons>=3 and mom<-30 else 12 if (mom<0 or cons in(3,4)) else 10) if L==0 else 9 if L in(-1,1) else 5
    if chg5<=-8: tech-=2
    momadj=15 if mom<-30 else 10 if mom<0 else 0 if mom<=50 else -10 if mom<=100 else 0
    a={3:15,2:10}.get(A.get(c),0)
    mods=[momadj,a,rev.get(c,{}).get('adj',0) if not rev.get(c,{}).get('stale') else 0,eps.get(c,{}).get('adj',0)]
    f=fr.get(c,{}).get('ratio_change') or 0
    mods+=[5 if f>0.5 else -3 if f<=-0.1 else 0, lead.get(c,0), cold.get(c,0), {2:-15,1:-5}.get(L,0), -10 if 5<chg5<=10 else 0]
    neg=sum(m for m in mods if m<0); pos=sum(m for m in mods if m>0)
    total=nw+leg+ind+tech+pp[c]['adj']+pos+max(neg,-20)
    g=[]
    if L>=3: g.append(f'L{L}')
    if mom>100: g.append('動能>100')
    ma=pp[c]['vs_ma20']
    if not t and 0<=ma<=5: g.append('現身門檻')
    if str(v['f5']).startswith('-'): g.append('外資5日賣')
    if str(v['t10']).startswith('-'): g.append('10日累計負')
    if L!=0: g.append(f'反轉非L0({L})')
    if cons<3: g.append(f'真連買{cons}天')
    if not al: g.append('催化未對齊')
    if total<70: g.append('<70分')
    res.append((total,c,v['n'],th,dict(時事=nw,法人=leg,產業=ind,技術=tech,位置=pp[c]['adj'],加分=pos,扣分=max(neg,-20)),g))
res.sort(reverse=True)
for r in res: print(r[0],r[1],r[2],r[3],'|',' '.join(f'{k}{v}' for k,v in r[4].items()),'|','／'.join(r[5]) or 'PASS')
json.dump(res,open(D+'/_scores.json','w',encoding='utf-8'),ensure_ascii=False)
print('lead',{k:lead[k] for k in list(lead)[:40]})
