"""Host-owned approval anchor, distinct from the worker-visible proof bundle."""
import hmac
import os
import re
import secrets
from pathlib import Path
from .compiler import compile_markdown, plan_hash
from .io import atomic, canon, load_json, read, sha

ROOT = Path(__file__).resolve().parents[1]


def mac(key, domain, value):
    return hmac.new(key, domain.encode() + b'\0' + canon(value), 'sha256').hexdigest()


def host_key(trust):
    path = Path(trust) / 'key'
    if path.stat().st_mode & 0o077:
        raise ValueError('host key must be private')
    return bytes.fromhex(read(path).decode())


def code_hashes():
    for name in ['client.py', 'attack.py', 'probe.py']:
        read(ROOT / 'worker' / name)
    return {str(p.relative_to(ROOT)): sha(read(p)) for folder in ['dpr', 'worker'] for p in sorted((ROOT / folder).glob('*.py'))}


def approve(source, trust, expected_plan_hash):
    source, trust = Path(source).resolve(), Path(trust).resolve()
    plan = compile_markdown(read(source).decode())
    if plan_hash(plan) != expected_plan_hash:
        raise ValueError('approval digest differs from reviewed plan')
    trust.mkdir(parents=True, exist_ok=True, mode=0o700)
    trust.chmod(0o700)
    keyfile = trust / 'key'
    if not keyfile.exists():
        fd = os.open(keyfile, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(fd, 'w') as stream:
            stream.write(secrets.token_hex(32))
            stream.flush()
            os.fsync(stream.fileno())
    body = {'schema': 1, 'source': str(source), 'plan': plan, 'plan_sha256': plan_hash(plan), 'files': code_hashes()}
    digest = sha(canon(body))
    directory = trust / 'approvals'
    directory.mkdir(mode=0o700, exist_ok=True)
    atomic(directory / (digest + '.json'), {'body': body, 'auth': mac(host_key(trust), 'dpr.approval.v1', body)})
    return digest


def load_approval(trust, digest):
    trust = Path(trust).resolve()
    if not re.fullmatch(r'[0-9a-f]{64}', digest):
        raise ValueError('invalid approval digest')
    envelope = load_json(read(trust / 'approvals' / (digest + '.json')).decode())
    body = envelope['body']
    if sha(canon(body)) != digest or not hmac.compare_digest(envelope['auth'], mac(host_key(trust), 'dpr.approval.v1', body)):
        raise ValueError('approval authentication')
    if body['schema'] != 1 or body['files'] != code_hashes():
        raise ValueError('approved code changed')
    source = compile_markdown(read(body['source']).decode())
    if source != body['plan'] or plan_hash(source) != body['plan_sha256']:
        raise ValueError('approved source/plan changed')
    return {**body, 'digest': digest, 'trust': str(trust)}
