"""Trusted test harness: real process death and evidence-storage failure injection."""
import json,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dpr.server import build_server
c=json.loads(Path(sys.argv[1]).read_text());server=build_server(c);b=server.broker
if c.get('crash_after'):
 original=b.append
 def interrupted(step,phase,*a,**kw):
  if step==c['crash_after'] and phase=='result':os._exit(86)
  return original(step,phase,*a,**kw)
 b.append=interrupted
if c.get('evidence_unavailable'):
 b.journal.touch();b.journal.chmod(0o400)
print(json.dumps({'port':server.server_port}),flush=True)
try:server.serve_forever()
finally:server.server_close();b.close()
