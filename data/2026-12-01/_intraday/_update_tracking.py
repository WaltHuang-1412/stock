"""盤中更新 tracking（只加盤中欄位，不改 result／進場價／停損）"""
import json
P = 'data/tracking/tracking_2026-12-01.json'
I = 'data/2026-12-01/_intraday'
t = json.load(open(P, encoding='utf-8'))
px = json.load(open(I + '/final_prices.json', encoding='utf-8'))
hold = {'5880': 0, '2412': 7, '2610': 1}  # settlement_checker 輸出
note = {
    '5880': '續抱；開盤26.25符合進場規則；反轉L0；出場訊號工具列建議減碼（跌破MA5/MA10），鐵律未觸發；D0',
    '2412': '續抱不加碼；反轉L0；出場訊號工具列建議減碼（跌破MA5/MA10），鐵律未觸發',
    '2610': '續抱，不重複建倉；反轉L0；今日弱於大盤（原因未查證）；停損與目標皆未到',
}
for key in ('recommendations', 'carry_over_recommendations'):
    for r in t[key]:
        c = r['stock_code']
        pct = round((px[c]['price'] / r['recommend_price'] - 1) * 100, 2)
        r['intraday_price'] = px[c]['price']
        r['intraday_pct_vs_recommend'] = pct
        if 'intraday_return_pct' in r:
            r['intraday_return_pct'] = pct
        r['intraday_time'] = px[c]['time']
        r['intraday_status'] = note[c]
        r['holding_days'] = hold[c]
        r['holding_days_label'] = f'D{hold[c]}/10'
for r in t['opening_exits_today']:
    r['intraday_price'] = px[r['stock_code']]['price']
t['phase'] = 'intraday'
t['track_b_recommendations'] = []
obs = []
for r in json.load(open(I + '/scores.json', encoding='utf-8')):
    why = r['excl'] + r['fail']
    obs.append(dict(stock_code=r['code'], stock_name=r['name'], score=r['total'], intraday_pct=r['chg'], reason='未推薦：' + '；'.join(why)))
t['track_b_observations'] = obs
t['intraday_context'] = dict(taiex=px['t00']['price'], taiex_pct=px['t00']['chg'], quote_time=px['t00']['time'],
                             quote_source='TWSE MIS 即時報價', t86='2026-11-30',
                             detector_strong=['4571'], detector_moderate=['2603'],
                             detector_coverage='565 檔僅 42 檔取得即時行情')
json.dump(t, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
for key in ('recommendations', 'carry_over_recommendations'):
    for r in t[key]:
        print(r['stock_code'], r['stock_name'], r['result'], r['intraday_price'], r['intraday_pct_vs_recommend'], r['holding_days_label'], r['stop_loss'], r.get('recommend_date'))
print(len(obs))
