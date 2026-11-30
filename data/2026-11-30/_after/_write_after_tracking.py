"""2026-11-30 盤後：寫入收盤價、持有狀態、明日出場清單與預測（0 檔）。結算本身由 _write_settlement.py 寫入。可重複執行。"""
import json

T = 'data/tracking/tracking_2026-11-30.json'
t = json.load(open(T, encoding='utf-8'))
t['phase'] = 'after_market'

for r in t['recommendations']:
    assert r['stock_code'] == '2610'
    r.update(actual_close=22.85, close_price=22.85, return_pct=5.79, change_percent=5.79, result='holding',
             holding_days=0, holding_days_label='D0/10',
             holding_status='D0；收 22.85（+5.8%），距目標 23.33 2.1%、距停損 19.44 14.9%；今日法人 +17,326 張（外資 +9,535、投信 +6,411），反轉 Level 0 → 續抱')

for r in t['carry_over_recommendations']:
    if r['stock_code'] == '2412':
        r.update(actual_close=165.0, close_price=165.0, return_pct=-0.60, change_percent=-0.60, result='holding',
                 holding_days=6, holding_days_label='D6/10',
                 holding_status='D6；收 165.0（-0.6%）距停損 149.4 9.5%；今日法人 +11,251 張（外資 -9,927、投信 +21,111），反轉 Level 0 → 續抱不加碼')
t['carry_over'] = ['2412']

HOLD = [
    ('6770', '力積電', '鐵律① 11-30 收 53.7<停損 73.26（已決沿用）；今日法人 +11,241 張、反轉 L1'),
    ('2337', '旺宏', '鐵律① 11-30 收 70.1<停損 147.6（已決沿用）；今日反轉 L1'),
    ('2313', '華通', '鐵律① 11-30 收 202.5（漲停）<停損 235.98（已決沿用）'),
    ('3090', '日電貿', '鐵律① 11-30 收 116.5<停損 256.5（已決沿用）'),
    ('1301', '台塑', '11-06 出場決議（已決沿用）；11-30 收 62.5>停損 54.08'),
    ('4938', '和碩', '11/12 已決維持；11-30 收 85.6>停損 76.5'),
    ('2330', '台積電零股', 'L3/L4 已決沿用；11-30 收 2,280、今日法人 +5,050 張（10 日累計仍 -75,944），不重評'),
]
t['tomorrow_opening_exits'] = [
    {'stock_code': c, 'stock_name': n, 'category': '持倉（已決事項）', 'reason': why} for c, n, why in HOLD]
t['pending_review'] = []

t['tomorrow_recommendations'] = []
t['tomorrow_note'] = ('盤後預測 0 檔（12-01）：175 檔候選、70 檔評分，只有沿用追蹤中的 2610 華航通過三篩，且重評僅 63 分；'
                      '無新推薦達標。12-01 盤前重新評估')
t['tomorrow_watch'] = [
    {'stock_code': '2303', 'stock_name': '聯電', 'score': 96, 'note': '反轉 L0，但外資近 5 日 -106,844 張，未過篩選②'},
    {'stock_code': '3045', 'stock_name': '台灣大', 'score': 84, 'note': '催化未對齊、外資 5 日賣超、反轉 L1'},
    {'stock_code': '1101', 'stock_name': '台泥', 'score': 84, 'note': '催化未對齊、反轉 L1'},
    {'stock_code': '2886', 'stock_name': '兆豐金', 'score': 77, 'note': '催化未對齊、外資 5 日賣超、反轉 L1'},
    {'stock_code': '2880', 'stock_name': '華南金', 'score': 77, 'note': '今日剛依鐵律出場；反轉 L1'},
    {'stock_code': '2610', 'stock_name': '華航', 'score': 63, 'note': '沿用追蹤中；三篩通過但未達 70（動能 +86%、5 日 +8.3%）'},
    {'stock_code': '4977', 'stock_name': '眾達-KY', 'score': 61, 'note': '反轉 L0；topic_tracker 標↓，催化未對齊'},
]

t['after_market_prices'] = {
    'date': '2026-11-30', 'taiex_close': 41119.55, 'taiex_pct': 4.61, 'turnover_100m': 10196.85,
    'foreign_net_100m': 342.87, 'trust_net_100m': 116.02, 'dealer_net_100m': 69.93, 'total_net_100m': 528.82,
    '2880': 45.3, '2603': 254.5, '2412': 165.0, '2610': 22.85, '6770': 53.7, '2337': 70.1, '2313': 202.5,
    '3090': 116.5, '1301': 62.5, '4938': 85.6, '2330': 2280.0}
t['yesterday_verification'] = {
    'accuracy': '54.0%（424 勝／361 敗，共 785 筆）', 'settled': ['2880', '2603'],
    'results': [
        {'stock_code': '2880', 'result': 'success', 'return_pct': 2.49, 'settled_price': 45.3, 'note': '鐵律出場、收盤入帳；開盤價賣出約 -2.94%'},
        {'stock_code': '2603', 'result': 'success', 'return_pct': 0.20, 'settled_price': 254.5, 'note': '鐵律出場、收盤入帳；開盤價賣出約 -1.97%'},
        {'stock_code': '2412', 'result': 'holding', 'return_pct': -0.60, 'settled_price': None},
        {'stock_code': '2610', 'result': 'holding', 'return_pct': 5.79, 'settled_price': None, 'note': 'D0 不結算'}],
    'note': '11-30 結算 2 筆（帳面 2 勝；以開盤價計則 2 敗）', 'carry': ['2412', '2610'],
    'stale_series': ['2867 三商壽（併購停牌，序列查詢失敗，凍結）']}
t['after_market_data_quality'] = {
    't86': '2026-11-30 當日初版（16:49 取得，15,000 餘檔），事後可能修訂',
    'reversal_levels': '40 檔 L4；MSCI 調整生效日成交量放大，分母（前 5 日均量，不含今日）使佔比偏高',
    'script_fix': '本次未修改 scripts'}
with open(T, 'w', encoding='utf-8') as f:
    json.dump(t, f, ensure_ascii=False, indent=1)
print('ok')
