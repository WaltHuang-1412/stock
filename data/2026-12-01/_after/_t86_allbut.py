import time, datetime, json, requests, urllib3
urllib3.disable_warnings()
H={'User-Agent':'Mozilla/5.0','Accept':'application/json'}
t=time.time()
try:
    r=requests.get('https://www.twse.com.tw/rwd/zh/fund/T86?date=20261201&selectType=ALLBUT0999&response=json',headers=H,timeout=180,verify=False)
    j=r.json(); print(round(time.time()-t,1), r.status_code, j.get('stat'), j.get('date'), len(j.get('data') or []))
    if j.get('date')=='20261201' and j.get('data'):
        json.dump(j, open('data/2026-12-01/_after/t86_allbut0999_raw.json','w',encoding='utf-8'), ensure_ascii=False)
except Exception as e:
    print('err',round(time.time()-t,1),str(e)[:200])
print(datetime.datetime.now().strftime('%H:%M:%S'))
