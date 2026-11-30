"""2026-11-30 盤後：結算 2880／2603（盤前已決出場，入帳價用收盤）→ ①來源 tracking ②今日 removed_stocks。可重複執行。"""
import json

T = 'data/tracking/tracking_2026-11-30.json'
SRC = 'data/tracking/tracking_2026-11-27.json'


def load(p):
    return json.load(open(p, encoding='utf-8'))


def save(p, d):
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


SYNC = 'v8.3.7 三處同步：①tracking_2026-11-27.json（來源） ②tracking_2026-11-30.json removed_stocks ③predictions.json'
SETTLE = {
    '2880': dict(name='華南金', price=44.2, close=45.3, ret=2.49,
                 note='鐵律出場（盤前已決）：11-27 法人爆量賣超 L4（-5,744 張佔 5 日均量 22.1%）列 11-30 開盤出場；入帳價依規則用當日收盤 45.3'
                      '（停損 39.78 未觸，當日低點 41.4）。開盤價 42.9，若實際開盤賣出約 -2.94%，與帳面 +2.49% 不同'),
    '2603': dict(name='長榮', price=254.0, close=254.5, ret=0.20,
                 note='鐵律出場（盤前已決）：11-27 法人爆量賣超 L4（-2,424 張佔 8.6%）列 11-30 開盤出場；入帳價依規則用當日收盤 254.5'
                      '（停損 228.6 未觸，當日低點 248）。開盤價 249，若實際開盤賣出約 -1.97%，與帳面 +0.20% 不同'),
}


def fields(x):
    return dict(result='success', actual_close=x['close'], close_price=x['close'], settled_date='2026-11-30',
                settled_price=x['close'], return_pct=x['ret'], change_percent=x['ret'], holding_days=1,
                holding_days_label='D1/10', holding_status='已結算 success', success_note=x['note'], sync_note=SYNC)


s = load(SRC)
for code, x in SETTLE.items():
    hit = [r for r in s['recommendations'] if r['stock_code'] == code]
    assert len(hit) == 1 and hit[0]['recommend_price'] == x['price'], (code, len(hit))
    hit[0].update(fields(x))
save(SRC, s)

t = load(T)
for r in t['carry_over_recommendations']:
    if r['stock_code'] in SETTLE:
        r.update(fields(SETTLE[r['stock_code']]))
t['removed_stocks'] = [dict(
    stock_code=c, stock_name=x['name'], track='A', recommend_date='2026-11-27', recommend_price=x['price'],
    settled_price=x['close'], last_close=x['close'], actual_close=x['close'], return_pct=x['ret'], result='success',
    holding_days='D1/10', removal_reason=x['note'], settled_by='鐵律出場（盤後以收盤價入帳）', settled_date='2026-11-30',
    sync_note=SYNC) for c, x in SETTLE.items()]
save(T, t)
print('settlement synced: source + removed_stocks', list(SETTLE))
