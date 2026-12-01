# 每 100 秒查一次 ALLBUT0999（回應快、負擔小），取得就存原始 JSON
import time, datetime, json, requests, urllib3
urllib3.disable_warnings()
H={'User-Agent':'Mozilla/5.0','Accept':'application/json'}
for i in range(5):
    time.sleep(100)
    try:
        r=requests.get('https://www.twse.com.tw/rwd/zh/fund/T86?date=20261201&selectType=ALLBUT0999&response=json',headers=H,timeout=40,verify=False)
        j=r.json(); n=len(j.get('data') or [])
        print(datetime.datetime.now().strftime('%H:%M:%S'), j.get('stat'), j.get('date'), n, flush=True)
        if j.get('date')=='20261201' and n>1000:
            json.dump(j, open('data/2026-12-01/_after/t86_allbut0999_raw.json','w',encoding='utf-8'), ensure_ascii=False)
            print('READY'); break
    except Exception as e:
        print(datetime.datetime.now().strftime('%H:%M:%S'),'err',str(e)[:160], flush=True)
