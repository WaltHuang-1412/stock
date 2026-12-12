# 假日快照 2026-12-12（週六，台股休市）
資料：美股 12/11 收盤（us_asia_markets.json，更新 08:00）

## 美股四大指數
- NASDAQ +1.09%｜S&P 500 +0.28%｜道瓊 -0.31%｜費半 +4.24%
- VIX 23.25（-11.36%）

## 龍頭股
- NVIDIA +1.56%｜Micron +6.62%｜AMD +3.15%｜Apple -0.81%｜Tesla +0.37%
- 其他：Broadcom +8.72%、ASML +5.30%、Meta +5.85%、台積電ADR +2.07%
- 下跌：Dell -8.85%、Super Micro -3.53%

## 油價／金價
- WTI 原油 -6.06%｜黃金 +0.20%

## 龍頭預警
- us_leader_alert.py 輸出：總預警 0、Level 2-3 皆無。
- ⚠️ 人工補註：Dell -8.85% 未產生預警，原因是對應表 `us_leader_mapping.json` 中 Dell 的 `tw_stocks` 為空（已知缺口）。Dell 單日跌幅達 Level 3 等級，下週一盤前請人工檢視 AI 伺服器鏈（緯創、廣達、英業達等）。Super Micro -3.53% 同樣未入預警。

## 總結
費半大漲 4.24%、Broadcom/Micron/ASML 領軍，半導體偏多；但 Dell -8.85% 對 AI 伺服器鏈構成拖累，且台股 12/11 已大跌（加權 -4.72%），下週一預期半導體反彈、伺服器代工分歧，油價大跌利航空塑化。
