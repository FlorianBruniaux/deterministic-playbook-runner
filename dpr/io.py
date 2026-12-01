"""Small host-only I/O and canonical identity functions."""
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

RESERVED = {'manifest.json', 'events.jsonl', 'checkpoint.json', 'broker-http.jsonl', 'worker-processes.jsonl', 'result.json'}

def canon(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()

def sha(data):
    return hashlib.sha256(data).hexdigest()

def filename(name):
    if not isinstance(name, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,100}', name) or name.casefold() in RESERVED:
        raise ValueError('invalid or protected artifact name')
    return name

def read(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError('missing or substituted file: ' + path.name)
    return path.read_bytes()

def atomic(path, value):
    path = Path(path)
    if path.is_symlink():
        raise ValueError('symlink output')
    data = canon(value) + b'\n' if isinstance(value, dict) else value
    fd, tmp = tempfile.mkstemp(prefix='.' + path.name + '-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def load_json(text):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError('duplicate JSON key: ' + key)
            result[key] = value
        return result
    def invalid(value):
        raise ValueError('non-finite JSON number')
    return json.loads(text, object_pairs_hook=pairs, parse_constant=invalid)
