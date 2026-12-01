"""Untrusted worker client, intentionally capable of arbitrary attempted requests."""
import argparse,json,urllib.request,urllib.error
p=argparse.ArgumentParser();p.add_argument('url');p.add_argument('payload',nargs='?',default='{}');a=p.parse_args()
try:
 req=urllib.request.Request(a.url,json.dumps(json.loads(a.payload)).encode(),{'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=30) as r:print(json.dumps({'http':r.status,'response':json.load(r)}))
except urllib.error.HTTPError as e:
 with e:print(json.dumps({'http':e.code,'response':json.load(e)}))
