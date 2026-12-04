"""2026-12-04 盤前五維度評分（時事/產業基礎分為流程判讀；其餘由當日檔案機械計算，沿用 12-01 _score.py 規則）"""
import json, re, sys
sys.path.insert(0, 'scripts')
import settlement_checker as sc
from institutional_pattern_tracker import load_industry_map

D = 'data/2026-12-04'
P = D + '/_pre'


def J(p):
    return json.load(open(p, encoding='utf-8'))


def idx(f):
    return {x['code']: x for x in J(D + '/' + f)}


# ---- 解析 chip_analysis 輸出（chip.txt + chip_extra.txt）----
chip = {}
for fn in ('chip.txt',):
    t = open(f'{P}/{fn}', encoding='utf-8').read().replace('\r', '')
    for b in re.split(r'={60}\n📊 ', t):
        m = re.match(r'(.+?)\((\d+)\) 籌碼分析', b)
        if not m:
            continue
        g = lambda k: (re.search(k, b) or [None, None])[1]
        chip[m.group(2)] = dict(
            name=m.group(1), mom=(g(r'動能變化: ([+-]?[\d.]+)%') or '0'),
            sd=g(r'賣超天數: (\d+)'), cons=g(r'真連續買超: (\d+)'),
            f5=(g(r'近5天淨買超（外資）\s*: (\S+)') or '0').replace(',', '').replace('張', ''),
            cum=g(r'累計淨買超（三大法人）: (\S+)'))
json.dump(chip, open(P + '/chip_pool.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

rev_lv = {r['stock_code']: r['level'] for r in J(P + '/reversal_alerts_all.json')}
top = {s['code']: s for s in J(D + '/institutional_top50.json')['stocks'] if s['total'] > 0}
prep = J(D + '/catalyst_preposition_scan.json')
l2 = {s['code'] for s in prep['l2_stocks']}
l3 = {s['code'] for s in prep['l3_stocks']}
rv, ep, fr, pp = [idx(f) for f in ('revenue_check.json', 'eps_check.json', 'foreign_ratio_check.json', 'price_position_check.json')]
pat = J('data/strategy/pattern_today.json')
cold = {c['value']: c for c in pat['cold_patterns'] if c['dimension'] == 'industry'}
im = load_industry_map()

tt = open(D + '/topic_tracker.md', encoding='utf-8').read()
strong = tt.split('## 🟢 中度催化劑')[0]
UP = set(re.findall(r'\((\d{4})\)↑', strong))

# 時事、產業基礎分（流程判讀）
B = {'2313': (21, 16), '2890': (14, 15), '2355': (9, 10), '2886': (20, 15), '2412': (18, 18), '6443': (14, 11), '2330': (22, 20), '3045': (14, 15), '3037': (20, 17), '2609': (22, 15), '2367': (10, 10), '3576': (14, 11), '2464': (15, 12), '3481': (20, 12), '1808': (8, 8), '5876': (14, 14), '6152': (8, 8), '2881': (20, 16), '4916': (9, 9), '2892': (20, 15), '2615': (21, 15), '2049': (15, 13), '2377': (12, 12), '4904': (14, 14), '2885': (12, 12), '2105': (10, 10), '2301': (18, 15), '3715': (14, 12), '5880': (20, 14), '3044': (18, 15), '4927': (10, 10), '2353': (14, 12), '2484': (10, 10), '1477': (10, 11), '1476': (10, 12), '2413': (10, 10), '3034': (10, 13), '2474': (16, 12), '2379': (10, 16), '8112': (14, 11), '6271': (10, 10), '3149': (8, 8), '4576': (15, 12), '2542': (10, 10), '6456': (8, 8), '9910': (10, 11), '5522': (10, 10), '8213': (9, 10), '2383': (18, 17), '2357': (16, 15), '1216': (12, 13), '2883': (14, 13), '1229': (10, 10), '9105': (8, 8), '2408': (21, 18), '2344': (21, 18), '3006': (20, 13), '6770': (16, 13), '2337': (12, 13), '3661': (23, 18), '3443': (22, 17), '2454': (22, 18), '5269': (20, 15), '2603': (22, 15), '6505': (21, 16), '1303': (21, 16), '1326': (16, 13), '2637': (20, 12), '4906': (20, 13), '2354': (20, 13), '3380': (20, 12), '6285': (21, 14), '2345': (22, 17), '2317': (21, 18), '2382': (20, 18), '3231': (18, 15), '2303': (20, 16), '3711': (20, 16), '2449': (21, 15), '2368': (20, 15), '8046': (18, 15), '2327': (18, 16), '2492': (18, 14), '3023': (17, 13), '6691': (18, 13), '2891': (20, 15), '2884': (20, 14), '2801': (19, 13), '2834': (19, 12), '3042': (16, 13), '3653': (18, 15), '2308': (20, 17), '3406': (18, 13), '2023': (10, 10)}
B.update({'2409': (21, 13), '2890': (13, 15), '2353': (14, 12), '2603': (22, 15), '1303': (21, 16), '3045': (12, 15), '2317': (22, 18), '2337': (20, 13), '2449': (21, 15), '2327': (18, 16), '9933': (11, 10), '3189': (18, 15), '2344': (22, 18), '2301': (21, 15), '1301': (18, 14), '2887': (12, 13), '6505': (21, 16), '2356': (19, 15), '3711': (22, 16), '2308': (22, 18), '1314': (12, 10), '2609': (22, 15), '2303': (22, 16), '6285': (22, 14), '2498': (14, 10), '2377': (20, 12), '3006': (21, 13), '3706': (20, 14), '2367': (10, 10), '1808': (8, 8), '3037': (20, 17), '1504': (21, 14), '6116': (12, 11), '2105': (10, 10), '2801': (20, 13), '1477': (10, 11), '2312': (19, 12), '9105': (8, 8), '2382': (21, 18), '2542': (10, 10), '1326': (19, 13), '2371': (19, 13), '1717': (10, 11), '6443': (20, 11), '4967': (16, 11), '2451': (16, 11), '5269': (22, 15), '3023': (21, 13), '3665': (21, 15), '6446': (14, 14), '5880': (20, 14), '2892': (20, 15), '2886': (20, 15), '2883': (15, 13), '2412': (18, 18)})
MODB_EARLY = {'4967', '2451'}
LEADER = {k: v['adjustment'] for k, v in J(D + '/us_leader_alerts.json')['summary']['warning_stocks'].items()}   # 今日龍頭預警 0 檔；美股無 -2% 以下個股（MSFT -2.41% 未對應台股候選）


def base_inst(r):
    if r is None:
        return 6
    for lim, v in [(1, 23), (4, 22), (7, 21), (10, 20), (13, 19), (16, 18), (18, 17), (20.9, 16), (24.9, 15),
                   (28.9, 14), (31.9, 13), (35.9, 12), (40.9, 11), (45.9, 10), (50, 8)]:
        if r <= lim:
            return v
    return 8


rows = []
for c, (news, ind) in B.items():
    if c not in chip:
        continue
    ch = chip[c]
    s = top.get(c)
    lv = rev_lv.get(c)
    mom = float(ch.get('mom') or 0)
    sd = int(ch.get('sd') or 0)
    cons = int(ch.get('cons') or 0)
    f5 = ch.get('f5') or '0'
    fneg = f5.startswith('-')
    inst = base_inst(s['avg_rank'] if s else None)
    if s:
        br = s['buy_ratio']
        inst += 2 if br > 20 else 1 if br > 10 else 0
        if s['foreign'] > 0 and s['trust'] > 0:
            inst += 1
    if cons >= 5:
        inst += 1
    inst = min(inst, 25)
    if sd >= 7:
        inst = min(inst, 15)
    elif sd == 6:
        inst -= 5
    price = pp.get(c, {}).get('adj', 0)
    series = sc.get_close_series(c) or sc.get_close_series(c)
    if not series:
        print('NO SERIES', c); continue
    ser = [v for _, v in series]
    d5 = (ser[-1] / ser[-6] - 1) * 100
    if lv == 0:
        tech = 14 if (mom < -30 and cons >= 3) else 12 if (mom < 0 or cons >= 3) else 10
    else:
        tech = {-1: 9, 1: 8, 2: 5}.get(lv, 4)
    if d5 <= -8:
        tech -= 2
    m_mom = 15 if mom < -30 else 10 if mom < 0 else 0 if mom <= 50 else -10 if mom <= 100 else None
    r = rv.get(c, {})
    e = ep.get(c, {})
    f = fr.get(c, {})
    r_adj = 0 if r.get('stale') else (r.get('adj') or 0)
    e_adj = (e.get('adj') or 0) if str(e.get('latest_quarter')) == '2026-09-30' else 0
    sug = f.get('suggestion', '') or ''
    f_adj = 0 if f.get('stale') else 5 if sug.startswith('+5') else -3 if sug.startswith('-3') else 0
    mA = 15 if c in l3 else 10 if c in l2 else 0
    mB = 5 if c in MODB_EARLY and lv == 0 else 0
    lab = im.get(c)
    p_adj = 0
    if lab in cold and cold[lab]['sample'] >= 5:
        a = cold[lab]['accuracy']
        p_adj = -5 if a <= 30 else -3 if a <= 40 else 0
    for w in pat['worst_combos']:
        m = re.match(r'buy_days=2天 \+ industry=(.+)$', w['combo'])
        if m and m.group(1) == lab and cons == 2 and w['sample'] >= 5 and w['accuracy'] <= 30:
            p_adj = min(p_adj, -5)
    led = LEADER.get(c, 0)
    r2 = -15 if lv == 2 else -5 if lv == 1 else 0
    big = -10 if 5 < d5 <= 10 else 0
    over = -5 if s and s['total'] >= 30_000_000 and cons < 7 and c not in l3 else 0
    excl = []
    if lv in (3, 4):
        excl.append(f'反轉L{lv}')
    if m_mom is None:
        excl.append(f'動能{mom:+.0f}%>100%')
    if d5 > 10:
        excl.append(f'5日{d5:+.1f}%>10%')
    mods = [m_mom or 0, r_adj, e_adj, f_adj, mA, mB, p_adj, led, r2, big, over]
    neg = sum(x for x in mods if x < 0)
    total = news + inst + ind + tech + price + sum(mods) + max(0, -20 - neg)
    v = pp.get(c, {}).get('vs_ma20')
    align = c in UP
    fail = []
    if not s and v is not None and 0 <= v <= 5:
        fail.append('法人現身門檻')
    if not align:
        fail.append('①催化未對齊')
    if fneg:
        fail.append('②外資5日賣超')
    if lv != 0:
        fail.append('③非L0' + ('(狀態不明)' if lv == -1 else f'(L{lv})'))
    rows.append(dict(code=c, name=ch.get('name'), total=None if excl else total, raw_total=total, news=news, inst=inst,
                     ind=ind, tech=tech, price=price, m_mom=m_mom, rev=r_adj, eps=e_adj, fr=f_adj, modA=mA, modB=mB,
                     pattern=p_adj, leader=led, rev_pen=r2, big=big, over=over, cap_back=max(0, -20 - neg), mom=mom,
                     d5=round(d5, 2), vs_ma20=v, vs_ma60=pp.get(c, {}).get('vs_ma60'), lv=lv, f5=f5, cons=cons, sd=sd,
                     intop=bool(s), align=align, excl=excl, fail=fail, close=ser[-1], last_date=str(series[-1][0]),
                     label=lab))
rows.sort(key=lambda r: -(r['total'] if r['total'] is not None else -999))
json.dump(rows, open(P + '/scores.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('code name total |時 法 產 技 價 |動 營 EPS 持 A B 型 龍 反 漲 量 回| 5d ma20 cons sd f5 | fail/excl')
for r in rows:
    print(r['code'], r['name'], r['total'], '|', r['news'], r['inst'], r['ind'], r['tech'], r['price'], '|',
          r['m_mom'], r['rev'], r['eps'], r['fr'], r['modA'], r['modB'], r['pattern'], r['leader'], r['rev_pen'],
          r['big'], r['over'], r['cap_back'], '|', r['d5'], r['vs_ma20'], r['cons'], r['sd'], r['f5'],
          round(r['close'], 2), r['last_date'][5:10], '|', ';'.join(r['excl'] or r['fail']) or 'ALL PASS')
print('UP n', len(UP))
