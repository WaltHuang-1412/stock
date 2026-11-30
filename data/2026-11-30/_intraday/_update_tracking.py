"""盤中更新 tracking（只加盤中欄位，不改 result／進場價／停損）"""
import json
P = 'data/tracking/tracking_2026-11-30.json'
I = 'data/2026-11-30/_intraday'
t = json.load(open(P, encoding='utf-8'))
px = json.load(open(I + '/final_prices.json', encoding='utf-8'))
hold = {'2610': 0, '2412': 6, '2880': 1, '2603': 1}  # settlement_checker 輸出
note = {
    '2610': '續抱；開盤21.95符合進場規則；現價高於不追價22.25，未進場者不追；反轉L0；D0 不結算',
    '2412': '續抱不加碼；反轉L0；出場訊號工具列留意風險；大盤大漲下僅小漲',
    '2880': '出場（盤前已決，11-27 L4）；盤中取樣佔5日均量20.0%；收盤價結算',
    '2603': '出場（盤前已決，11-27 L4）；盤中取樣佔5日均量8.0%（貼近分界，不重評）；收盤價結算',
}
for key in ('recommendations', 'carry_over_recommendations'):
    for r in t[key]:
        c = r['stock_code']
        r['intraday_price'] = px[c]['price']
        r['intraday_pct_vs_recommend'] = round((px[c]['price'] / r['recommend_price'] - 1) * 100, 2)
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
    if r['code'] == '2891':
        why = ['通過分數、反轉等門檻與三篩；今日15:00法說，當天不開新倉']
    obs.append(dict(stock_code=r['code'], stock_name=r['name'], score=r['total'], intraday_pct=r['chg'], reason='未推薦：' + '；'.join(why)))
t['track_b_observations'] = obs
t['intraday_context'] = dict(taiex=px['t00']['price'], taiex_pct=px['t00']['chg'], quote_time=px['t00']['time'],
                             quote_source='TWSE MIS 即時報價', t86='2026-11-27',
                             detector_strong=['7835', '6792'], detector_moderate=['2748', '2616'],
                             detector_coverage='579 檔僅 58 檔取得即時行情')
json.dump(t, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
for key in ('recommendations', 'carry_over_recommendations'):
    for r in t[key]:
        print(r['stock_code'], r['stock_name'], r['result'], r['intraday_price'], r['intraday_pct_vs_recommend'], r['holding_days_label'], r['stop_loss'], r.get('recommend_date'))
print(len(obs))
