import json,re
px=json.load(open('data/2026-12-14/_intraday/pool_px.json',encoding='utf-8'))
codes=json.load(open('data/2026-12-14/_intraday/pool_codes.json'))
rv=json.load(open('data/2026-12-14/_intraday/pool/reversal_alerts.json',encoding='utf-8'))
def find(o,c):
    if isinstance(o,dict):
        if str(o.get('stock_code',o.get('code',o.get('symbol'))))==c: return o
        if c in o and isinstance(o[c],dict): return o[c]
        for v in o.values():
            r=find(v,c)
            if r: return r
    if isinstance(o,list):
        for v in o:
            r=find(v,c)
            if r: return r
t=open('data/2026-12-14/_intraday/chip_pool.txt',encoding='utf-8').read()
blocks={m.group(1):m.group(0) for m in re.finditer(r'查詢 (\d{4}) 近.*?(?=查詢 \d{4} 近|\Z)',t,re.S)}
def num(s):
    s=s.replace(',','').replace('+','')
    return float(s[:-1])*1000 if s.endswith('K') else float(s)
for c in codes:
    b=blocks.get(c,'')
    g=lambda p:(re.search(p,b).group(1) if re.search(p,b) else None)
    cum=g(r'累計淨買超（三大法人）: (\S+)'); f5=g(r'近5天淨買超（外資）\s*: (\S+)'); st=g(r'真連續買超: (\d+)'); mom=g(r'動能變化: (\S+)%')
    r=find(rv,c) or {}
    lv=r.get('level',r.get('warning_level'))
    okk = lv in (0,1,'0','1') and cum and num(cum)>0 and f5 and num(f5)>=0 and st and int(st)>=3 and mom and num(mom)<=100
    print('PASS' if okk else '    ',c,px[c]['name'],'%+.1f%%'%px[c]['change_pct'],'L',lv,'累',cum,'外5',f5,'連',st,'動',mom)
