"""2026-12-01 盤後明日預測評分：公式沿用當日盤前 _pre/_score.py（未改）；資料改用 12-01 T86 與盤後腳本輸出。
時事/產業基礎分為流程判讀（優先序：今日盤前 > 今日盤中 > 11-30 盤後 > 本次新給）；催化對齊依 12-01 topic_tracker 機械判定。"""
import ast, json, re, sys
sys.path.insert(0, 'scripts')
D = 'data/2026-12-01'; A = D + '/_after'


def grab(path):
    src = open(path, encoding='utf-8').read()
    for n in ast.parse(src).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'B' and isinstance(n.value, ast.Dict):
            return ast.literal_eval(n.value)
    raise SystemExit('no B in ' + path)


merged = {c: v[:2] for c, v in grab('data/2026-11-30/_after/_score.py').items()}
merged.update({c: v[:2] for c, v in grab(D + '/_intraday/_score.py').items()})
merged.update({c: v[:2] for c, v in grab(D + '/_pre/_score.py').items()})
fin = open(A + '/finalists.txt').read().split()
NEW = json.load(open(A + '/new_base.json', encoding='utf-8'))
missing = [c for c in fin if c not in merged and c not in NEW]
if missing:
    print('MISSING', missing); raise SystemExit(1)
merged.update({c: tuple(v) for c, v in NEW.items() if c not in merged})

src = open(D + '/_pre/_score.py', encoding='utf-8').read()
# 只替換資料來源與候選名單，評分公式原樣執行
rep = [
    ("P = D + '/_pre'", "P = D + '/_after'"),
    ("return {x['code']: x for x in J(D + '/' + f)}", "return {x['code']: x for x in J(P + '/' + f.replace('.json', '_after.json'))}"),
    ("rev_lv = {r['stock_code']: r['level'] for r in J(P + '/pool_rev/reversal_alerts.json')}",
     "rev_lv = {r['stock_code']: r['level'] for r in J(P + '/pool/reversal_alerts.json')}"),
    ("J('data/2026-11-30/institutional_top50.json')['stocks'] if s['total'] > 0}", "J(D + '/institutional_top50.json')['stocks'] if s['total'] > 0}"),
    ("prep = J(D + '/catalyst_preposition_scan.json')", "prep = J(P + '/catalyst_preposition_scan_after.json')"),
    ("MODB_EARLY = {'4967', '6239', '8271', '5388'}", "MODB_EARLY = {'4967', '6239', '8271'}"),
    ("LEADER = {'2454': -5}", "LEADER = {}"),
    ("    ch = chip[c]\n", "    ch = chip[c]\n    ch = dict(name=ch['name'], mom=ch['mom'], sd=ch['sd'], cons=ch['cons'], f5=str(ch['f5']))\n"),
    ("top30 = [s['code'] for s in J('data/2026-11-30/institutional_top50.json')['stocks']][:30]",
     "top30 = [s['code'] for s in J(D + '/institutional_top50.json')['stocks']][:30]"),
]
for a, b in rep:
    assert src.count(a) == 1, a
    src = src.replace(a, b)
start = src.index('B = {\n'); end = src.index('MODB_EARLY')
src = src[:start] + 'B = {c: MERGED[c] for c in FIN}\n' + src[end:]
src = src.replace("chip = J(P + '/chip_pool.json')", "chip = J(P + '/pool_summary.json')")
exec(compile(src, 'score_after', 'exec'), {'MERGED': merged, 'FIN': fin, '__name__': '__main__'})
