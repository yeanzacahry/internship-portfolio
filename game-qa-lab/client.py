"""Standard-library HTTP client and synthetic A/B demo."""
import argparse, json
from urllib.request import Request,urlopen
from urllib.error import HTTPError

def request(base,path,method="GET",data=None,raw=None,content_type="application/json"):
    body=raw if raw is not None else (json.dumps(data).encode() if data is not None else None)
    req=Request(base+path,data=body,method=method,headers={"Content-Type":content_type})
    try:
        with urlopen(req,timeout=4) as r: return r.status,json.load(r)
    except HTTPError as e:
        return e.code,json.load(e)

def demo(base):
    fixtures=[("/sessions",{"id":"sA","build_id":"A"}),("/sessions",{"id":"sB","build_id":"B"})]
    for id,sess,kind,value in [
        ("a1","sA","latency",30),("a2","sA","latency",40),
        ("b1","sB","latency",45),("b2","sB","latency",55),("b3","sB","crash",0)]:
        fixtures.append(("/events",dict(id=id,session_id=sess,kind=kind,value_ms=value)))
    for path,body in fixtures:
        status,result=request(base,path,"POST",body)
        if status not in (200,201): raise RuntimeError(f"{path}: {status} {result}")
    status,data=request(base,"/report")
    if status!=200: raise RuntimeError(data)
    return data

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--base",default="http://127.0.0.1:8765")
    args=p.parse_args()
    print(json.dumps(demo(args.base),ensure_ascii=False,indent=2))
