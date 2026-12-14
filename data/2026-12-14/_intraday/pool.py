import re,json,subprocess,runpy,sys,time
sys.path.insert(0,'scripts')
src=open('data/2026-12-14/_intraday/detector_full.py',encoding='utf-8').read().replace('d.fetch_realtime_batch=fetch\nd.main()','')
ns={}; exec(src,ns)
top=[m.group(1) for m in re.finditer(r'^\| \d+ \| \d+ \| [\d.]+ \| (\d{4}) \|',open('data/2026-12-14/_top50_stdout.txt',encoding='utf-8').read(),re.M)]
top=list(dict.fromkeys(top))[:50]
codes=[c for c in dict.fromkeys(top+['7765','6614','6743']) if c not in '2412 9933 1229 2501 3045 2382 3044 3023'.split()]
rt=ns['fetch'](codes)
json.dump({c:rt[c] for c in rt},open('data/2026-12-14/_intraday/pool_px.json','w',encoding='utf-8'),ensure_ascii=False)
ok=[c for c in codes if c in rt and rt[c]['change_pct']<3]
print('TOP',len(top),'候選',len(codes),'有報價',len(rt),'漲幅<3%',len(ok))
print('>=3%:',[(c,rt[c]['name'],round(rt[c]['change_pct'],1)) for c in codes if c in rt and rt[c]['change_pct']>=3])
json.dump(ok,open('data/2026-12-14/_intraday/pool_codes.json','w'))
import chip_analysis
