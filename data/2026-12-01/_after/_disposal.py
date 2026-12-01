import json
import re
import requests

A = 'data/2026-12-01/_after'
try:
    rows = requests.get('https://openapi.twse.com.tw/v1/announcement/punish', timeout=40,
                        headers={'User-Agent': 'Mozilla/5.0'}).json()
    json.dump(rows, open(A + '/punish.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for r in rows:
        if r.get('Code') in ('3443', '6456'):
            print(json.dumps(r, ensure_ascii=False)[:400])
except Exception as e:
    print('punish fail', e)

d = json.load(open('data/cache/twse_t86_20261201.json', encoding='utf-8'))
txt = open(A + '/rev_pool.txt', encoding='utf-8').read()
sec = txt.split('處置風險偵測結果')[1].split('四層預警說明')[0]
level = None
for line in sec.splitlines():
    if '已處置（' in line:
        level = '已處置'
    elif '注意股（' in line:
        level = '注意股'
    elif '處置預警（' in line:
        level = '預警'
    m = re.search(r'• \((\d{4})\): (.*)', line)
    if m:
        c = m.group(1)
        print(level, c, d.get(c, {}).get('name', '查無'), m.group(2)[:60] if level == '預警' else '')
