exec(open('data/2026-12-11/_sum.py',encoding='utf-8').read())
for c in open(D+'/_cands.txt').read().split():
    v=chip.get(c)
    if not v: print(c,'NOCHIP'); continue
    s=sc.get_close_series(c) or []
    chg5=round((s[-1][1]/s[-6][1]-1)*100,1) if len(s)>6 else None
    t=tm.get(c)
    L=rv.get(c,{}).get('level','?')
    print(c,v['n'],'L',L,'px',round(s[-1][1],2) if s else None,'' if s and str(s[-1][0])=='2026-12-10' else 'STALE','5d',chg5,'|d',v['d1'],'10T',v['t10'],'賣',v['sd'],'連',v['cons'],'5F',v['f5'],'mom',v['mom'],'|rk',t and t['avg_rank'],t and round(t['buy_ratio']),'|ma20',pp.get(c,{}).get('vs_ma20'),'pp',pp.get(c,{}).get('adj'),'rev',rev.get(c,{}).get('adj'),rev.get(c,{}).get('yoy'),'S' if rev.get(c,{}).get('stale') else '','eps',eps.get(c,{}).get('adj'),eps.get(c,{}).get('eps_yoy_pct'),str(eps.get(c,{}).get('latest_quarter'))[5:7],'fr',fr.get(c,{}).get('ratio_change'),'S' if fr.get(c,{}).get('stale') else '')
