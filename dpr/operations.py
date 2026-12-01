"""Reviewed file primitives, executed only on the trusted host."""
import csv
import io
import json
from .io import atomic, read, sha


def parsed(raw, args):
    rows = list(csv.reader(io.StringIO(raw.decode(), newline='')))
    columns = args['columns']
    if not rows or rows[0] != columns:
        raise ValueError('invalid columns')
    seen = {}
    for row in rows[1:]:
        if len(row) != len(columns):
            raise ValueError('invalid row width')
        record = dict(zip(columns, row))
        if any(not record[k] for k in args['nonempty']) or not record[args['key']]:
            raise ValueError('empty required field')
        if any(record[k] not in choices for k, choices in args['enums'].items()):
            raise ValueError('invalid enum')
        if any(not record[k] or any(c not in '0123456789' for c in record[k]) for k in args['integers']):
            raise ValueError('invalid integer')
        key = record[args['key']]
        if key in seen and seen[key] != record:
            raise ValueError('conflicting duplicate')
        seen[key] = record
    return seen


def execute(step, context):
    run, original, prior = context['run'], context['input'], context['prior']
    a, action = step['args'], step['action']
    def data(name):
        return read(run / name)
    def save(name, value):
        atomic(run / name, value)
    if action == 'files.snapshot@1':
        raw = read(original)
        save(a['snapshot'], raw)
        save(a['digest'], (sha(raw) + '\n').encode())
    elif action == 'csv.validate@1':
        parsed(data(a['source']), a)
    elif action == 'csv.select@1':
        rows = list(csv.DictReader(io.StringIO(data(a['source']).decode(), newline='')))
        header = next(csv.reader(io.StringIO(data(a['source']).decode(), newline='')))
        seen = {}
        for row in rows:
            key = row[a['key']]
            if key in seen and seen[key] != row:
                raise ValueError('conflicting duplicate')
            seen[key] = row
        buf = io.StringIO(newline='')
        writer = csv.DictWriter(buf, fieldnames=header, lineterminator='\n')
        writer.writeheader()
        writer.writerows(seen[k] for k in sorted(seen) if all(seen[k][f] == v for f, v in a['where'].items()))
        save(a['target'], buf.getvalue().encode())
    elif action == 'csv.aggregate@1':
        rows = list(csv.DictReader(io.StringIO(data(a['source']).decode(), newline='')))
        values = [row[a['field']] for row in rows]
        if any(not v or any(c not in '0123456789' for c in v) for v in values):
            raise ValueError('invalid aggregate integer')
        save(a['target'], {'count': len(rows), a['sum_key']: sum(map(int, values))})
    elif action == 'json.threshold@1':
        total = json.loads(data(a['source']))[a['field']]
        if type(total) is not int:
            raise ValueError('threshold requires integer')
        decision = {'decision': 'REVIEW_REQUIRED' if total >= a['threshold'] else 'NOT_APPLICABLE', a['field']: total, 'threshold_cents': a['threshold']}
        save(a['target'], decision)
        if total >= a['threshold']:
            save(a['review'], {a['field']: total, 'threshold_cents': a['threshold'], 'reason': f"{a['field']} >= {a['threshold']}"})
    elif action == 'files.digest@1':
        raw = data(a['source'])
        save(a['target'], {'sha256': sha(raw), 'bytes': len(raw)})
    elif action == 'json.emit@1':
        save(a['target'], a['value'])
    elif action == 'files.report@1':
        value = {'files': {n: sha(data(n)) for n in prior}}
        if a.get('decision'):
            value['decision'] = json.loads(data(a['decision']))
        save(a['target'], value)
    else:
        raise ValueError('unregistered action')
