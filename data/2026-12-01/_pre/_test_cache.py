import sys,time
sys.path.insert(0,'scripts')
import twse_institutional_cache as tc
# 1) 真實：今天查無資料，第二次起不再打 API
for i in range(3):
    t=time.time(); r=tc.fetch_all_institutional('20261201'); print('today',i,len(r),round(time.time()-t,2))
t=time.time(); print('prev',len(tc.fetch_all_institutional('20261130')),round(time.time()-t,2))
# 2) 模擬：期限過後會重打；成功結果照舊回傳
tc.clear_memory_cache(); calls=[]
tc._cache_path=lambda d: __import__('pathlib').Path('data/2026-12-01/_pre/none_%s.json'%d)
tc._download=lambda d,previous=None: (calls.append(d), {} if len(calls)<2 else {'2330':{'total':1}})[1]
tc.fetch_all_institutional('20991231'); tc.fetch_all_institutional('20991231'); print('calls within ttl',len(calls))
tc._failed_at['20991231']-=tc.FAILED_RETRY_SECONDS+1
print('after ttl',tc.fetch_all_institutional('20991231'),len(calls))
