import json,re
D='data/2026-12-03'
J=lambda p:json.load(open(p,encoding='utf-8'))
t=J(D+'/institutional_top50.json'); c=[s['code'] for s in t['stocks'] if s['total']>0]
p=J(D+'/catalyst_preposition_scan.json')
for k in ('l3_stocks','l2_stocks','l1_stocks'): c+=[s['code'] for s in p[k]]
# 軌道B：記憶體／ASIC／航運塑化／光通訊／利率金融／法說
c+=['2408','2344','3006','3260','8299','6770','2337','3661','3443','2454','5269','4966','2603','2615','2609','6505','1303','1326','2637','4906','2354','3380','6285','2345','2317','2382','3231','2330','2303','3711','2449','2383','2368','3037','8046','2327','2492','2474','3023','6691','2891','2884','2801','2834','3042','4977','3406','3653','2308','2412','3045','4904']
m=J(D+'/catalyst_theme_signals.json')
print('B keys',list(m.keys()))
c=list(dict.fromkeys(c))
open(D+'/_pre/pool.txt','w').write(' '.join(c))
print(len(c))
