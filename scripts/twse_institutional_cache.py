#!/usr/bin/env python3
"""
TWSE 法人買賣超快取模組

TWSE T86 API 每次回傳全市場 ~900 檔的法人數據，
但 chip_analysis.py 和 reversal_alert.py 各自查同一個 API，
導致同一天的資料被重複下載。

本模組：
1. 查一次 → 快取整天全市場資料到 data/cache/twse_t86_YYYYMMDD.json
2. 後續查詢同一天 → 直接讀快取（0 次 API）
3. 不同股票同一天 → 同一份快取（不需額外呼叫）

效果：30 檔 × 10 天從 600 次 API → 10 次 API（60 倍加速）
"""

import json
import time
import requests
import warnings
from datetime import date, datetime
from pathlib import Path

warnings.filterwarnings('ignore')

CACHE_DIR = Path(__file__).parent.parent / 'data' / 'cache'

# 只對最近這麼多天內的初版快取做修訂重抓（避免回測讀舊資料時大量打 API）
REVISION_WINDOW_DAYS = 20

# 快取檔案內儲存實際 API 回傳日期的 key（用於讀取時驗證）
METADATA_KEY = '__cache_date__'

# 同一個 process 內的記憶體快取（避免同一天讀檔多次）
_memory_cache = {}

# 下載失敗／尚無資料的日期在這段秒數內不重打 API。盤前掃描整批股票時「今天」
# 一定查無資料，沒有這層會每檔各等一次 15 秒逾時。期限短，盤後輪詢仍抓得到。
FAILED_RETRY_SECONDS = 300
_failed_at = {}


def _cache_path(date_str):
    """快取檔案路徑"""
    return CACHE_DIR / f'twse_t86_{date_str}.json'


def _find_duplicate_cache(result, date_str):
    """
    檢查新抓的資料是否與近期某個更新日期的快取完全相同。

    背景：TWSE T86 API 對較舊日期的查詢，有��會回傳最近交易日的資料，
    但 response['date'] 仍 echo 請求的日期，導致日期驗證通過卻拿到錯誤資料。

    做法：取前 30 檔股票的 total 值與近期有效快取比對，
    若 25 檔以上完全吻合，視為重複資料（stale），拒絕儲存。

    Returns: 重複的快取日期字串（如 '20260529'），或 None（資料正常）
    """
    sample = [
        (k, v['total'])
        for k, v in result.items()
        if not k.startswith('_') and isinstance(v, dict) and 'total' in v
    ][:30]

    if len(sample) < 20:
        return None  # 樣本不足，略過檢查

    # 與比 date_str 更近的有效快取比對（stale 資料通常等於最新一筆）
    checked = 0
    for cache_file in sorted(CACHE_DIR.glob('twse_t86_*.json'), reverse=True):
        cached_date = cache_file.stem.replace('twse_t86_', '')
        if cached_date <= date_str:
            break  # 檔案已降序排列，到達相同或更舊日期就停
        try:
            with open(cache_file, encoding='utf-8') as f:
                cached = json.load(f)
            if cached.get(METADATA_KEY) != cached_date:
                continue  # 無效快取，跳過
            matches = sum(
                1 for code, total in sample
                if cached.get(code, {}).get('total') == total
            )
            if matches >= 25:
                return cached_date
            checked += 1
            if checked >= 5:
                break
        except Exception:
            continue
    return None


def fetch_all_institutional(date_str):
    """
    取得某一天全市場法人買賣超數據（含快取）

    Args:
        date_str: YYYYMMDD 格式日期

    Returns:
        dict: {stock_code: {date, name, foreign, trust, dealer, total}}
        空 dict 表示該日無資料（假日或尚未公布）
    """
    # 1. 記憶體快取
    if date_str in _memory_cache:
        return _memory_cache[date_str]

    # 2. 磁碟快取（含日期驗證）
    cache_file = _cache_path(date_str)
    if cache_file.exists():
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            # 驗證快取日期（新格式快取才有此欄位）
            # 若日期不符代表此快取被 TWSE silent fallback 污染，刪除重抓
            cached_date = data.get(METADATA_KEY)
            if cached_date != date_str:  # None != date_str → 無 metadata 的舊壞檔也會被刪除重抓
                try:
                    cache_file.unlink()
                except OSError:
                    pass
                # 繼續走 API 流程
            else:
                # 資料日當天寫入的快取是初版，TWSE 之後會修訂（主要是投信），
                # 隔日起重抓一次；重抓失敗或資料不完整就沿用舊快取。
                if _is_preliminary(cache_file, date_str):
                    fresh = _download(date_str, previous=data)
                    if fresh:
                        return fresh
                _memory_cache[date_str] = data
                return data
        except (json.JSONDecodeError, IOError):
            pass  # 快取損壞，重新下載

    failed = _failed_at.get(date_str)
    if failed is not None and time.monotonic() - failed < FAILED_RETRY_SECONDS:
        return {}

    result = _download(date_str)
    if not result:
        _failed_at[date_str] = time.monotonic()
    return result


def _is_preliminary(cache_file, date_str):
    """快取是否為資料日當天寫入的初版（且現在已過資料日、仍在重抓期限內）"""
    data_day = datetime.strptime(date_str, '%Y%m%d').date()
    if not 0 < (date.today() - data_day).days <= REVISION_WINDOW_DAYS:
        return False
    return date.fromtimestamp(cache_file.stat().st_mtime) <= data_day


def _is_same_day_revision(result, previous):
    """重抓結果是否為同一天資料的修訂版：筆數沒有縮水，且絕大多數個股數字不變"""
    old_codes = [c for c in previous if c != METADATA_KEY]
    common = [c for c in old_codes if c in result]
    if len(result) < 0.9 * len(old_codes) or len(common) < 0.9 * len(old_codes):
        return False
    same = sum(1 for c in common if result[c]['total'] == previous[c].get('total'))
    return same >= 0.9 * len(common)


def _download(date_str, previous=None):
    """
    從 TWSE API 下載並寫入快取（中文版，含公司名稱）

    previous 給定時為「修訂重抓」：改以和舊快取比對來驗證，不符就回傳空 dict。
    """
    cache_file = _cache_path(date_str)
    url = f'https://www.twse.com.tw/rwd/zh/fund/T86?date={date_str}&selectType=ALL&response=json'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)',
        'Accept': 'application/json',
    }

    try:
        resp = requests.get(url, headers=headers, timeout=15, verify=False)
        raw = resp.json()
    except Exception:
        return {}

    if 'data' not in raw or not raw['data']:
        return {}  # 假日或尚未公布，不快取（下次會重試）

    # 驗證 API 回傳日期與請求日期一致（強制）
    # TWSE 在資料未公布時會靜默回傳前一交易日的舊資料，不報錯
    # 若無 date 欄位或日期不符，均視為不可信資料，丟棄不快取
    # 注意：API 回傳格式為 "YYYY/MM/DD"，date_str 格式為 "YYYYMMDD"，需統一後比較
    response_date = raw.get('date', '')
    if not response_date:
        return {}  # TWSE 未回傳日期欄位，無法驗證，拒絕
    response_date_compact = response_date.replace('/', '')
    if response_date_compact != date_str:
        return {}

    # 動態欄位對應（不硬寫索引，用 fields 名稱查找）
    fields = raw.get('fields', [])
    field_map = {}
    for i, f in enumerate(fields):
        if '證券代號' in f:
            field_map['code'] = i
        elif '證券名稱' in f:
            field_map['name'] = i
        elif '外陸資買賣超股數(不含外資自營商)' in f:
            field_map['foreign'] = i
        elif '投信買賣超股數' in f:
            field_map['trust'] = i
        elif f == '自營商買賣超股數':
            field_map['dealer'] = i
        elif '三大法人買賣超股數' in f:
            field_map['total'] = i

    idx_code = field_map.get('code', 0)
    idx_name = field_map.get('name', 1)
    idx_foreign = field_map.get('foreign', 4)
    idx_trust = field_map.get('trust', 10)
    idx_dealer = field_map.get('dealer', 11)
    idx_total = field_map.get('total', 18)

    # 解析全市場資料
    result = {}
    for row in raw['data']:
        code = row[idx_code].strip()
        try:
            def to_int(v):
                if isinstance(v, int):
                    return v
                return int(str(v).replace(',', ''))

            result[code] = {
                'date': date_str,
                'name': row[idx_name].strip() if len(row) > idx_name else code,
                'foreign': to_int(row[idx_foreign]) // 1000,
                'trust': to_int(row[idx_trust]) // 1000,
                'dealer': to_int(row[idx_dealer]) // 1000,
                'total': to_int(row[idx_total]) // 1000,
            }
        except (ValueError, IndexError):
            continue

    # 寫入磁碟快取（資料筆數足夠才存，避免不完整資料污染快取）
    # 正常交易日約 13,000-17,000 檔，低於 10,000 視為不完整
    if previous is not None and not _is_same_day_revision(result, previous):
        return {}

    if previous is not None or len(result) >= 10000:
        # 二次驗證：比對近期快取，偵測 TWSE echo-date 問題
        # TWSE ��時對歷史查詢回傳最近資料但把 response['date'] 設成請求日期
        dup_date = None if previous is not None else _find_duplicate_cache(result, date_str)
        if dup_date:
            # 資料是 stale 的，拒絕快取，下次查詢會重試
            return {}

        # 記錄 API 實際回傳日期，供下次讀取時驗證
        result[METADATA_KEY] = response_date_compact
        # 資料完整，存磁碟快取 + 記憶體快取
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False)
        except IOError:
            pass
        _memory_cache[date_str] = result
    # 不完整的資料不存任何快取，下次查詢會重新打 API

    return result


def get_institutional_data(stock_code, date_str):
    """
    取得單一股票某日法人買賣超（相容舊介面）

    回傳格式與 chip_analysis.py / reversal_alert.py 原本的一致：
    {date, name, foreign, trust, dealer, total}
    或 None（查無資料）
    """
    all_data = fetch_all_institutional(date_str)
    return all_data.get(stock_code)


def clear_memory_cache():
    """清除記憶體快取（測試用）"""
    _memory_cache.clear()
    _failed_at.clear()
