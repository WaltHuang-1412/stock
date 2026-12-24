import json,re,sys
D=sys.argv[1]
txt=open(f'{D}/_chip_pool.txt',encoding='utf-8').read()
def num(s):
    s=s.replace(',','').replace('張','').strip()
    m=re.match(r'([+-]?[\d.]+)(K?)',s)
    if not m: return None
    v=float(m.group(1)); 
    return v*1000 if m.group(2) else v
top={s['code']:s for s in json.load(open(f'{D}/institutional_top50.json',encoding='utf-8'))['stocks']}
rev={r['stock_code']:r for r in json.load(open(f'{D}/reversal_alerts.json',encoding='utf-8'))}
out={}
blocks=re.split(r'={10,}\n📊 (.+?)\((\w+)\) 籌碼分析',txt)
for i in range(1,len(blocks),3):
    name,code,b=blocks[i],blocks[i+1],blocks[i+2]
    def g(pat):
        m=re.search(pat,b); return m.group(1) if m else None
    rows=re.findall(r'(\d{4}/\d\d/\d\d)\s+(\S+)\s+(\S+)\s+(\S+)',b)
    o=dict(name=name,cum=num(g(r'累計淨買超（三大法人）:\s*(\S+)') or ''),fcum=num(g(r'累計淨買超（外資）\s*:\s*(\S+)') or ''),tcum=num(g(r'累計淨買超（投信）\s*:\s*(\S+)') or ''),
      t5=num(g(r'近5天淨買超（三大法人）:\s*(\S+)') or ''),f5=num(g(r'近5天淨買超（外資）\s*:\s*(\S+)') or ''),tr5=num(g(r'近5天淨買超（投信）\s*:\s*(\S+)') or ''),
      buyd=g(r'買超天數:\s*(\d+)'),selld=g(r'賣超天數:\s*(\d+)'),cons=g(r'真連續買超:\s*(\d+)'),mom=g(r'動能變化:\s*(\S+?)%'),
      last=rows[0][0] if rows else None,today=num(rows[0][1]) if rows else None)
    t=top.get(code)
    if t: o.update(rank=list(top).index(code)+1,ar=t['avg_rank'],br=round(t['buy_ratio'],1),d5=round(t['5day_change'],1))
    r=rev.get(code)
    if r:
        o['lvl']=r['level']; m=re.search(r'佔日均量([\d.]+)%',r.get('alert_reason','')); o['pct']=m.group(1) if m else None
    out[code]=o
json.dump(out,open(f'{D}/_pool_summary.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print('code name | rank ar br d5 | today cum fcum tcum | t5 f5 tr5 | buy/sell cons mom | lvl pct | last')
for c,o in out.items():
    print(c,o['name'],'|',o.get('rank','-'),o.get('ar','-'),o.get('br','-'),o.get('d5','-'),'|',o['today'],o['cum'],o['fcum'],o['tcum'],'|',o['t5'],o['f5'],o['tr5'],'|',f"{o['buyd']}/{o['selld']}",o['cons'],o['mom'],'|',o.get('lvl'),o.get('pct'),'|',o['last'])
