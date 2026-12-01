"""2026-12-01 盤後：寫入收盤價、持有狀態、明日出場清單與預測。今日無結算。可重複執行。"""
import json
import re

T = 'data/tracking/tracking_2026-12-01.json'
t = json.load(open(T, encoding='utf-8'))
t['phase'] = 'after_market'

r = t['recommendations'][0]
assert r['stock_code'] == '5880' and len(t['recommendations']) == 1
r.update(actual_close=26.35, close_price=26.35, return_pct=-2.04, change_percent=-2.04, result='holding',
         holding_days=0, holding_days_label='D0/10',
         holding_status='D0；收 26.35（-2.0%），距目標 29.05 10.2%、距停損 24.21 8.1%；今日法人 -2,802 張（外資 -2,395、投信 -37），反轉 Level 4（佔 5 日均量 11.9% ≥8%）→ 次日開盤出場')

for c in t['carry_over_recommendations']:
    if c['stock_code'] == '2412':
        c.update(actual_close=162.5, close_price=162.5, return_pct=-2.11, change_percent=-2.11, result='holding',
                 holding_days=7, holding_days_label='D7/10',
                 holding_status='D7；收 162.5（-2.1%）距停損 149.4 8.1%；今日法人 +2,886 張（外資 +2,392、投信 +112），反轉 Level 0 → 續抱不加碼')
    elif c['stock_code'] == '2610':
        c.update(actual_close=22.1, close_price=22.1, return_pct=2.31, change_percent=2.31, result='holding',
                 holding_days=1, holding_days_label='D1/10',
                 holding_status='D1；收 22.1（+2.3%）距目標 23.33 5.6%、距停損 19.44 12.0%；今日法人 -11,483 張（外資 -10,165、投信 +1,107），反轉 Level 4（佔 5 日均量 24.1% ≥8%）→ 次日開盤出場')
t['carry_over'] = ['2412']
t['removed_stocks'] = []

EXIT = [
    ('2610', '華航', '追蹤推薦（11-30）', '鐵律③ 反轉 L4：12-01 賣超 -11,483 張，佔 5 日均量 24.1%（≥8%，不適用待複核）；推薦價 21.6'),
    ('5880', '合庫金', '追蹤推薦（12-01）', '鐵律③ 反轉 L4：12-01 賣超 -2,802 張，佔 5 日均量 11.9%（≥8%，不適用待複核）；推薦價 26.9'),
]
HOLD = [
    ('6770', '力積電', '鐵律① 12-01 收 55.0<停損 73.26（已決沿用）'),
    ('2337', '旺宏', '鐵律① 12-01 收 74.2<停損 147.6（已決沿用）'),
    ('2313', '華通', '鐵律① 12-01 收 222.5<停損 235.98（已決沿用）；今日列官方注意股'),
    ('3090', '日電貿', '鐵律① 12-01 收 120.5<停損 256.5（已決沿用）'),
    ('1301', '台塑', '11-06 出場決議（已決沿用）；12-01 收 63.3>停損 54.08'),
    ('4938', '和碩', '11/12 已決維持；12-01 收 85.9>停損 76.5；今日反轉 L4'),
    ('2330', '台積電零股', 'L3/L4 已決沿用；12-01 收 2,280，不重評'),
]
t['tomorrow_opening_exits'] = (
    [{'stock_code': c, 'stock_name': n, 'category': k, 'reason': why} for c, n, k, why in EXIT]
    + [{'stock_code': c, 'stock_name': n, 'category': '持倉（已決事項）', 'reason': why} for c, n, why in HOLD])
t['pending_review'] = []

t['tomorrow_recommendations'] = [{
    'stock_code': '3661', 'stock_name': '世芯-KY', 'industry': '半導體 tier_0 ASIC 設計服務（industry_chains）',
    'recommend_price': 4230.0, 'target_price': 4568.4, 'stop_loss_pct': -10, 'stop_loss': round(4230.0 * 0.90, 2),
    'settlement_days': 10, 'position': '5%', 'score': 72, 'track': 'A',
    'entry_rule': '參考 12-01 收盤；開盤高於 4,355（+3%）不追；開盤低於停損價 3,807 不進場',
    'score_breakdown': {'時事': 23, '法人': 18, '產業': 18, '技術': 10, '價格位置': 15, '動能': -10, '營收': 0,
                        'EPS': 3, '外資持股比': 5, '已大漲': -10},
    'reason': '12-01 三大法人 +1,542 張（外資 +1,254、投信 +213），在 TOP50 買超（平均排名 22、買超占成交量 25.6%）；10 日累計 +2,500 張（外資 +718、投信 +1,708）、7 買 3 賣、真連買 2 天；近 5 日外資 +629；反轉 L0；ASIC／AI 超強催化影響鏈標↑（亞馬遜擬外售自研晶片）；10 月營收年增 +515.8%（回檔不足不加分）；Q3 EPS 37.68 年增 +129.8%、毛利率季減 16.8pp(+3)；外資持股比 50.38% 週增 +0.62(+5)；MA20 +18.35%／MA60 +14.38%。弱點：5 日 +8.05%(-10)、動能 +55.9%(-10)、今日單日 +7.1%；72 分接近門檻且時事／產業基礎分為流程判讀；外資近 5 日僅 +629 張、11-24～11-27 外資連 4 日賣超；本週 Marvell 財報；AI 泡沫階段惡化'}]
t['tomorrow_note'] = ('盤後預測 1 檔（12-02）：220 檔候選、84 檔評分，通過準確率三篩且 ≥70 分者僅 3661 世芯-KY（72 分）。'
                      '12-02 盤前以最新資料重評')
t['tomorrow_watch'] = [
    {'stock_code': '2317', 'stock_name': '鴻海', 'score': 92, 'note': '外資近 5 日 -6,378 張、反轉狀態不明'},
    {'stock_code': '3045', 'stock_name': '台灣大', 'score': 90, 'note': '催化未對齊、外資 5 日賣超'},
    {'stock_code': '2603', 'stock_name': '長榮', 'score': 82, 'note': '法人現身門檻、反轉 L1'},
    {'stock_code': '9933', 'stock_name': '中鼎', 'score': 70, 'note': '催化未對齊'},
    {'stock_code': '3443', 'stock_name': '創意', 'score': None, 'note': '官方處置股，機械式排除'},
    {'stock_code': '3706', 'stock_name': '神達', 'score': 65, 'note': '三篩通過但未達 70'},
]

t['after_market_prices'] = {
    'date': '2026-12-01', 'taiex_close': 41540.04, 'taiex_pct': 1.02, 'turnover_100m': 10409.47,
    'foreign_net_100m': 16.98, 'trust_net_100m': 238.33, 'dealer_net_100m': 2.0, 'total_net_100m': 257.31,
    '2412': 162.5, '2610': 22.1, '5880': 26.35, '3661': 4230.0, '6770': 55.0, '2337': 74.2, '2313': 222.5,
    '3090': 120.5, '1301': 63.3, '4938': 85.9, '2330': 2280.0}
t['yesterday_verification'] = {
    'accuracy': '54.0%（424 勝／361 敗，共 785 筆）', 'settled': [],
    'results': [
        {'stock_code': '5880', 'result': 'holding', 'return_pct': -2.04, 'settled_price': None, 'note': 'D0；次日開盤出場'},
        {'stock_code': '2412', 'result': 'holding', 'return_pct': -2.11, 'settled_price': None},
        {'stock_code': '2610', 'result': 'holding', 'return_pct': 2.31, 'settled_price': None, 'note': '次日開盤出場'}],
    'note': '12-01 無結算', 'carry': ['2412'],
    'stale_series': ['2867 三商壽（併購停牌，序列查詢失敗，凍結）']}
t['after_market_data_quality'] = {
    't86': '2026-12-01 當日初版（17:15 起可取得，快取 17,344 筆），事後可能修訂',
    'closes': 'Yahoo 日K 與 TWSE MIS 收盤逐檔一致',
    'reversal_levels': '分母為不含當日的前 5 日均量，取樣約 17:19',
    'script_fix': '本次未修改 scripts'}
with open(T, 'w', encoding='utf-8') as f:
    json.dump(t, f, ensure_ascii=False, indent=1)

P = 'data/company_profiles.json'
raw = open(P, encoding='utf-8').read()
d = json.loads(raw)
if '3661' not in d:
    d['3661'] = {'name': '世芯-KY', 'business': '客製化晶片（ASIC）設計服務商，替客戶設計高階製程晶片並安排投片量產',
                 'source': '經濟日報 money.udn.com/money/story/5607/9363922 等網路搜尋摘要（營收占比查無）', 'updated': '2026-12-01'}
    m = re.search(r'\n( +)"', raw)
    with open(P, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=len(m.group(1)) if m else 2)
        if raw.endswith('\n'):
            f.write('\n')
print('ok')
