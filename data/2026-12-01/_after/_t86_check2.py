import time, datetime, json, requests, urllib3
urllib3.disable_warnings()
H={'User-Agent':'Mozilla/5.0','Accept':'application/json'}
for d,st,to in [('20261130','ALLBUT0999',60),('20261201','ALL',240)]:
    t=time.time()
    try:
        r=requests.get(f'https://www.twse.com.tw/rwd/zh/fund/T86?date={d}&selectType={st}&response=json',headers=H,timeout=to,verify=False)
        j=r.json(); print(d,st,round(time.time()-t,1), r.status_code, j.get('stat'), j.get('date'), len(j.get('data') or []))
        if d=='20261201' and j.get('date')==d and j.get('data'):
            json.dump(j, open('data/2026-12-01/_after/t86_all_raw.json','w',encoding='utf-8'), ensure_ascii=False)
    except Exception as e:
        print(d,st,'err',round(time.time()-t,1),str(e)[:200])
    time.sleep(8)
print(datetime.datetime.now().strftime('%H:%M:%S'))
