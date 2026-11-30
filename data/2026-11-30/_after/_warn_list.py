import json, re
A = 'data/2026-11-30/_after'
chip = json.load(open(A + '/chip_pool.json', encoding='utf-8'))
names = json.load(open('data/cache/stock_names.json', encoding='utf-8'))
txt = open(A + '/rev_pool.txt', encoding='utf-8-sig', errors='replace').read()
if '處置風險偵測結果' not in txt:
    txt = open(A + '/rev_pool.txt', encoding='utf-16').read()
sec = txt[txt.rindex('處置預警（'):]
out = []
for m in re.finditer(r'• \((\w+)\): 6日([+\-\d.]+%) / 30日([+\-\d.]+%) / 週轉([\d.]+%)', sec):
    c = m.group(1)
    n = chip.get(c, {}).get('stock_name') or names.get(c)
    out.append(f'{c} {n}（{m.group(2)}／{m.group(3)}／{m.group(4)}）')
print(len(out))
print('、'.join(out))
