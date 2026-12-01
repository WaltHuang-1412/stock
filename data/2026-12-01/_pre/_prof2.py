import sys,time
sys.path.insert(0,'scripts')
import reversal_alert as ra, twse_institutional_cache as tc
for d in ra.get_trading_dates(14):
    t=time.time(); r=tc.fetch_all_institutional(d); print(d,len(r),round(time.time()-t,2))
