import json
D='data/2026-12-31/'; J=lambda f:json.load(open(f,encoding='utf-8'))
top=J(D+'_intraday/px_top50.json'); S=J(D+'_pool_summary.json')
B=[x for x in J('data/2026-12-30/institutional_top50.json')['stocks'] if x['total']>0]
G={k:[] for k in('held','disp','d5','up','mom','unk','small','ok','A')}; codes={k:[] for k in G}
for x in B:
    c=x['code'];q=top[c];s=S.get(c) or {}; m=s.get('mom'); m=None if m is None else float(m); t=f"{c} {x['name']}（{q['chg_pct']:+.1f}%"
    if c in('6139','9933','2371'): k='A'
    elif c in('6770','4938','2337','2313','1301','2330','3090'): k='held'
    elif c in('5388','7765','7823','9103'): k='disp'
    elif q['d5_prev']>10: k='d5'; t+=f"；5 日 {q['d5_prev']:+.1f}%"
    elif q['chg_pct']>=3: k='up'
    elif m is not None and m>100: k='mom'; t+=f"；動能 {m:+.0f}%"
    elif s.get('lvl')==-1: k='unk'
    elif x['total']/1000<=5000 and x['avg_rank']>30: k='small'
    else: k='ok'
    G[k].append(t+'）'); codes[k].append(c)
if __name__=='__main__':
    for k,v in G.items(): print(k,len(v),'、'.join(v))
    for x in B:
        c=x['code'];s=S.get(c) or {}; print(c,x['name'],round(x['total']/1000),x['avg_rank'],top[c]['price'],top[c]['chg_pct'],'d5',top[c]['d5_prev'],{k:s.get(k) for k in('cum','f5','tr5','bs','cons','mom','lvl')})
