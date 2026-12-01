"""Mandatory macOS Seatbelt boundary, derived from the exercised laboratory policy."""
import json
import os
import platform
import signal
import subprocess
import time
import uuid
from pathlib import Path
from .approval import ROOT
from .io import sha


def launch(scratch, port, argv, environment, profiles, executable=None):
    if platform.system() != 'Darwin' or not Path('/usr/bin/sandbox-exec').is_file():
        raise RuntimeError('mandatory Seatbelt boundary unavailable; refusing worker')
    scratch, profiles = Path(scratch).resolve(), Path(profiles).resolve()
    scratch.mkdir(parents=True, exist_ok=True)
    profiles.mkdir(parents=True, exist_ok=True)
    profile = '''(version 1)
(deny default)
(import "system.sb")
(allow process-exec)
(allow process-fork)
(allow sysctl-read)
(allow file-read-metadata)
(allow signal (target self))
(allow file-read* (subpath "/System") (subpath "/usr/lib") (subpath "/usr/share") (subpath "/usr/bin") (subpath "/bin") (subpath "/opt/homebrew") (subpath "/Library/Apple"))
(allow file-read* file-write* (literal "/dev/null") (literal "/dev/urandom") (literal "/dev/random"))
'''
    profile += f'(allow file-read* (subpath {json.dumps(str(ROOT / "worker"))}))\n'
    if executable:
        profile += f'(allow file-read* (literal {json.dumps(str(Path(executable).resolve()))}))\n'
    profile += f'(allow file-read* file-write* (subpath {json.dumps(str(scratch))}))\n'
    if port:
        profile += f'(allow network-outbound (remote ip "localhost:{int(port)}"))\n'
    path = profiles / (str(uuid.uuid4()) + '.sb')
    path.write_text(profile)
    safe_env = {'PATH': '/usr/bin:/bin:/opt/homebrew/bin', 'LANG': 'en_US.UTF-8', 'TMPDIR': str(scratch / 'tmp')}
    safe_env.update({k: str(v) for k, v in environment.items() if k in {'CODEX_HOME'}})
    (scratch / 'tmp').mkdir(exist_ok=True)
    started = time.monotonic()
    child = subprocess.Popen(['/usr/bin/sandbox-exec', '-f', str(path), *map(str, argv)], cwd=scratch, env=safe_env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, close_fds=True, start_new_session=True)
    try:
        out, err = child.communicate(timeout=180)
    except subprocess.TimeoutExpired:
        os.killpg(child.pid, signal.SIGKILL)
        out, err = child.communicate()
        err += '\nworker deadline exceeded'
    return {'code': child.returncode, 'out': out, 'err': err, 'pid': child.pid, 'elapsed_seconds': time.monotonic() - started, 'profile': str(path), 'profile_sha256': sha(path.read_bytes()), 'close_fds': True, 'argv': list(map(str, argv))}
