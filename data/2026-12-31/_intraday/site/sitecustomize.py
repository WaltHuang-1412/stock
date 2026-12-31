try:
    import threading, requests, requests.api
    _l=threading.local()
    def _r(method,url,**k):
        s=getattr(_l,'s',None)
        if s is None: s=_l.s=requests.Session()
        return s.request(method=method,url=url,**k)
    requests.api.request=_r
except Exception: pass
