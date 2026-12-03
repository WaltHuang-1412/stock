import json,re,sys
sys.path.insert(0,'scripts')
src=open('data/2026-12-02/_pre/_score.py',encoding='utf-8').read()
src=src.replace("2026-12-02","2026-12-03").replace("('chip.txt', 'chip_extra.txt')","('chip.txt',)")
src=src.replace("MODB_EARLY = {'6239'}","MODB_EARLY = set()")
# 龍頭預警：取自當日 us_leader_alerts.json
src=src.replace("LEADER = {}","LEADER = {k: v['adjustment'] for k, v in J(D + '/us_leader_alerts.json')['summary']['warning_stocks'].items()}")
open('data/2026-12-03/_pre/_score.py','w',encoding='utf-8').write(src)
# 初步機械篩
J=lambda p:json.load(open(p,encoding='utf-8'))
D='data/2026-12-03'
chip={}
for b in re.split(r'={60}\n📊 ',open(P:='data/2026-12-03/_pre/chip.txt',encoding='utf-8').read().replace('\r','')):
    m=re.match(r'(.+?)\((\d+)\) 籌碼分析',b)
    if not m: continue
    g=lambda k:(re.search(k,b) or [None,None])[1]
    chip[m.group(2)]=(m.group(1),float(g(r'動能變化: ([+-]?[\d.]+)%') or 0),g(r'近5天淨買超（外資）\s*: (\S+)') or '0',g(r'累計淨買超（三大法人）: (\S+)'),g(r'真連續買超: (\d+)'),g(r'賣超天數: (\d+)'))
rev={r['stock_code']:r['level'] for r in J(D+'/_pre/reversal_alerts_all.json')}
top={s['code'] for s in J(D+'/institutional_top50.json')['stocks'] if s['total']>0}
pp={x['code']:x for x in J(D+'/price_position_check.json')}
tt=open(D+'/topic_tracker.md',encoding='utf-8').read()
UP=set(re.findall(r'\((\d{4})\)↑',tt.split('## 🟢 中度催化劑')[0]))
import settlement_checker as sc
for c,v in chip.items():
    lv=rev.get(c); f5=v[2]
    if lv==0 and not f5.startswith('-'):
        s=[x for _,x in sc.get_close_series(c)]; d5=(s[-1]/s[-6]-1)*100
        print(c,v[0],'mom',round(v[1]),'f5',f5,'cum',v[3],'cons',v[4],'d5',round(d5,1),'ma20',pp.get(c,{}).get('vs_ma20'),'top',c in top,'UP',c in UP,'close',s[-1])
print('n chip',len(chip),'missing',[c for c in open(D+'/_pre/pool.txt').read().split() if c not in chip])
