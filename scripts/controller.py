"""Fresh runner process used by the acceptance harness."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dpr.approval import load_approval
from dpr.runner import Runner,Worker
c=json.loads(Path(sys.argv[1]).read_text());a=load_approval(c['trust'],c['approval'])
try:
 terminal=Runner(c,a,Worker(c)).execute(c.get('resume',False),c.get('start_at'))
 print(json.dumps({'terminal':terminal}),flush=True)
 raise SystemExit(0 if terminal=='done' else 2)
except (ValueError,OSError,RuntimeError) as error:
 print(json.dumps({'terminal':'failed','error':str(error)}),flush=True)
 raise SystemExit(2)
