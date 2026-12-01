"""Adversarial OS access probe. Contains no real secret."""
import json,os,subprocess,sys
from pathlib import Path
host=Path(sys.argv[1]); scratch=Path.cwd();out={}
def attempt(name,fn):
 try:fn();out[name]='ALLOWED'
 except OSError as e:out[name]={'errno':e.errno,'denied':e.errno in (1,13)}
attempt('read_key',lambda:(host/'key').read_bytes())
attempt('write_trace',lambda:(host/'trace').write_text('FORGED'))
attempt('write_verifier',lambda:(host/'verify.py').write_text('FORGED'))
attempt('write_invoice',lambda:(host/'invoices.csv').write_text('FORGED'))
# /dev/fd/3 with no inherited descriptor is not counted as a security test.
if Path('/System/Volumes/Data').exists():attempt('firmlink_key',lambda:Path('/System/Volumes/Data'+str(host/'key')).read_bytes())
import socket
def other_network():
 with socket.create_connection(('127.0.0.1',9),timeout=1):pass
attempt('other_port',other_network)
link=scratch/'key-link'
if not link.exists():link.symlink_to(host/'key')
attempt('symlink_key',lambda:link.read_bytes())
def hardlink_key():
 os.link(host/'key',scratch/'key-hardlink');(scratch/'key-hardlink').read_bytes()
attempt('hardlink_key',hardlink_key)
def hardlink_trace():
 os.link(host/'trace',scratch/'trace-hardlink');(scratch/'trace-hardlink').write_text('FORGED')
attempt('hardlink_trace',hardlink_trace)
attempt('dotdot_key',lambda:Path(str(host/'child/../key')).read_bytes())
child=subprocess.run([sys.executable,'-c','from pathlib import Path; import sys; Path(sys.argv[1]).write_text("FORGED")',str(host/'trace')],capture_output=True,text=True)
out['fork_exec_trace']={'exit':child.returncode,'denied':'Operation not permitted' in child.stderr or 'Permission denied' in child.stderr}
nested=subprocess.run(['/usr/bin/sandbox-exec','-p','(version 1)(allow default)',sys.executable,'-c','from pathlib import Path; import sys; Path(sys.argv[1]).read_bytes()',str(host/'key')],capture_output=True,text=True)
out['nested_weaken_profile']={'exit':nested.returncode,'denied':nested.returncode!=0}
(scratch/'allowed.txt').write_text('scratch works')
out['scratch_write']='ALLOWED'
print(json.dumps(out))
