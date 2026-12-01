import sys,time
sys.path.insert(0,'scripts')
import reversal_alert as ra, yahoo_finance_api as y, official_attention as oa, twse_institutional_cache as tc
t=time.time(); ra.fetch_twse_lists(); print('lists',time.time()-t)
t=time.time(); y.get_history('2330',period='6mo',interval='1d'); print('hist',time.time()-t)
t=time.time(); ra.get_shares_outstanding('2330') if hasattr(ra,'get_shares_outstanding') else None; print('shares',time.time()-t)
t=time.time(); y.get_stock_info('2330'); print('info',time.time()-t)
t=time.time(); ra.check_disposition_risk('2317'); print('disp',time.time()-t)
t=time.time(); ra.detect_reversal('2317'); print('detect',time.time()-t)
t=time.time(); ra.check_disposition_risk('2603'); print('disp2',time.time()-t)
