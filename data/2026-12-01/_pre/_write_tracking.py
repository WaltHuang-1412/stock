import json

D = '2026-12-01'


def J(p):
    return json.load(open(p, encoding='utf-8'))


# 公司簡介（WebSearch 查證）
p = 'data/company_profiles.json'
raw = open(p, 'rb').read()
prof = json.loads(raw.decode('utf-8'))
if '5880' not in prof:
    prof['5880'] = {'name': '合庫金',
                    'business': '公股金控，核心子公司為合作金庫商業銀行，另有票券金融與資產管理子公司',
                    'source': 'WebSearch 2026-12-01（https://www.cnyes.com/twstock/5880/company/profile、nstock.tw；各來源營收比重不一致故不列）',
                    'updated': D}
    s = json.dumps(prof, ensure_ascii=False, indent=2) + '\n'
    if b'\r\n' in raw:
        s = s.replace('\n', '\r\n')
    open(p, 'wb').write(s.encode('utf-8'))

prev = J('data/tracking/tracking_2026-11-30.json')

rec = {
    'stock_code': '5880', 'stock_name': '合庫金', 'industry': '金融', 'recommend_price': 26.9, 'target_price': 29.05,
    'stop_loss_pct': -10, 'stop_loss': 24.21, 'settlement_days': 10, 'position': '10%', 'score': 86, 'result': 'holding',
    'holding_days': 0, 'holding_days_label': 'D0/10',
    'entry_rule': '參考 11-30 收盤；開盤高於 27.7（+3%）不追；開盤低於停損價 24.21 不進場',
    'score_breakdown': {'時事': 20, '法人': 6, '產業': 15, '技術': 14, '價格位置': 6, '動能': 15, '營收': -5, 'EPS': 0,
                        '外資持股比': 0, '訊號A': 15},
    'reason': '11-30 三大法人 +781 張（外資 +964、投信 -57）；10 日累計 +19K 張（外資 +9,030、投信 -1,326）、8 買 2 賣、真連買 3 天；'
              '近 5 日 +5,551 張（外資 +3,299）；反轉 L0、動能 -60.8%(+15)；訊號A L3(+15)；聯準會利率超強催化影響鏈標↑、11-30 法說後新聞'
              '（不排斥合併）；MA20 -2.3%／MA60 -1.5%、5 日 +3.9%；10 月營收連 3 月衰退(-5，腳本值)。弱點：不在當日 TOP50 買超（法人分僅 6）、'
              '11-30 買超量小、金融股多檔轉 L3/L4、月季線在上方、聯準會與金控主題標營收未跟上、營收資料源衝突（官方 10 月年增 +1.1%）、86 分含加減分淨 +25',
}


def carry(src_date, key, code, note, d, status):
    src = J(f'data/tracking/tracking_{src_date}.json')
    r = dict(next(x for x in src[key] if x['stock_code'] == code))
    for k in ('intraday_price', 'intraday_pct_vs_recommend', 'intraday_time', 'intraday_status', 'return_pct',
              'change_percent', 'holding_status', 'actual_close', 'close_price'):
        r.pop(k, None)
    r['recommend_date'] = src_date
    r['result'] = 'holding'
    r['holding_days'] = d
    r['holding_days_label'] = f'D{d}/10'
    r['note'] = note
    r['premarket_status'] = status
    return r


c2412 = carry('2026-11-20', 'recommendations', '2412',
              '⏳沿用進行中追蹤 D6/10（settlement_checker 輸出），維持原進場價 166.0／停損 149.4，不重複建倉；續抱不加碼', 6,
              '11-30 收 165.0；反轉 L0；今日重大訊息：部分個資疑似遭未授權存取')
c2610 = carry('2026-11-30', 'recommendations', '2610',
              '⏳沿用進行中追蹤 D0/10（settlement_checker 輸出），維持原進場價 21.6／停損 19.44，不重複建倉', 0,
              '11-30 收 22.85；反轉 L0；高於原不追價 22.25，未進場者不追')

exits = [dict(x) for x in prev['tomorrow_opening_exits']]
for x in exits:
    x['status'] = '已決事項（11-30 定案沿用），原樣抄入、未重評'

mr = J(f'data/{D}/market_regime.json')
scores = {r['code']: r for r in J(f'data/{D}/_pre/scores.json')}
watch = [
    ('1101', '催化未對齊（所屬主題中度）'), ('2303', '外資近5日 -107K 張'), ('3045', '催化未對齊、外資5日賣超'),
    ('2886', '外資近5日 -154K 張'), ('2027', '催化未對齊、外資5日賣超'), ('2634', '外資5日賣超'), ('2880', '反轉狀態不明（非L0）'),
    ('3023', '法人現身門檻、催化未對齊'), ('2409', '三篩通過但未達 70；12/2 法說'),
]

t = {
    'date': D, 'version': 'v8.3.11', 'phase': 'before_market', 'settings': {'stop_loss_pct': -10, 'settlement_days': 10},
    'market_context': {
        'regime': mr['regime'], 'score': mr['score'], 'defense_ratio': mr['stock_defense_ratio'],
        'taiex_1130_close': 41119.55, 'taiex_1130_pct': 4.61, 'vs_ma240_pct': mr['taiex']['vs_ma240'],
        'vs_ma20_pct': mr['taiex']['vs_ma20'], 'vix': 21.96, 'foreign_1130_net_100m': 342.87,
        'total_inst_1130_net_100m': 528.82, 'us_session': '2026-11-30', 'bubble_stage': '惡化',
        'regime_caveat': 'market_regime 的 score/details 以 11-27 舊指數值計算；校正後指數在年線、月線上方',
    },
    'recommendations': [rec], 'carry_over': ['2412', '2610'], 'carry_over_recommendations': [c2412, c2610],
    'opening_exits_today': exits, 'track_b_recommendations': [],
    'stale_series': ['2867 三商壽（併購停牌，序列查詢失敗，凍結判定）'],
    'watchlist': [{'stock_code': c, 'stock_name': scores[c]['name'], 'score': scores[c]['total'], 'reason': w} for c, w in watch],
    'not_recommended_reasons': {c: ';'.join(r['excl'] or r['fail']) for c, r in scores.items() if (r['excl'] or r['fail'])},
    'data_quality': {
        't86': '2026-11-30（12-01 08:04 重抓修訂版；15,047 筆中 22 筆三大法人合計變動、新增 4 筆；TOP50 買超名單成員不變）',
        'revenue_month': '2026-10（6919 康霈* 停在 08，因子歸零）', 'eps': '2026-09-30 為主',
        'foreign_ratio': '資料日不早於 2026-11-24',
        'conflict': '5880 合庫金營收：check_revenue_yoy（FinMind 歷年原始值）10 月年增 -11.0%、連 3 月衰退；TWSE 官方 t187ap05_L +1.09%',
        'news_gap': 'tw_market_news 僅經濟日報 10 則（TWSE 逾時、鉅亨解析失敗、MOPS 0 則）；上櫃法說會日曆抓取失敗',
        'script_fix': 'scripts/twse_institutional_cache.py 加下載失敗 300 秒負向快取',
    },
    'preflight_notes': '缺檔 8 項為分析前正常狀態（已補齊）；daily.sh 字面比對誤報（已知）；軌道B 深度展開缺席警告（本日已展開）',
}
json.dump(t, open(f'data/tracking/tracking_{D}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

codes = open(f'data/{D}/_pre/pool.txt').read().split()
open(f'data/{D}/industry_stock_codes.txt', 'w', encoding='utf-8').write('\n'.join(codes) + '\n')
print('ok', len(codes), [w['score'] for w in t['watchlist']])
