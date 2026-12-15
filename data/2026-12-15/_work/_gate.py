exec(open('data/2026-12-15/_work/_load.py',encoding='utf-8').read())
rv,pp=m('reversal_alerts'),m('price_position_check')
print('pool',len(pool),'chip',len(chip),'rv',len(rv),'pp',len(pp),'px',len(px),'missing',[c for c in pool if c not in chip or c not in pp or c not in px])
for c in pool:
    if c not in chip: continue
    v=chip[c]; L=rv.get(c,{}).get('level',0); mom=float(v['mom'].replace('+','')) if v['mom']!='?' else 0
    s=px.get(c); chg5=(s[-1][1]/s[-6][1]-1)*100 if s else 0
    ok = L==0 and int(v['cons'])>=3 and not v['f5'].startswith('-') and not v['t10'].startswith('-') and mom<=100 and chg5<=10
    near = L==0 and not v['f5'].startswith('-') and not v['t10'].startswith('-') and mom<=100 and chg5<=10
    if near: print('PASS' if ok else 'near',c,v['n'],'cons',v['cons'],'sd',v['sd'],'t10',v['t10'],'f5',v['f5'],'d1',v['d1'],'mom',v['mom'],'chg5 %.1f'%chg5,'ma20',pp.get(c,{}).get('vs_ma20'),'px',s[-1][1],s[-1][0],'top50',c in tm,'A',A.get(c,0))
