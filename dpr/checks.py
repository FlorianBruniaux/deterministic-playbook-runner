"""Trusted postconditions. No worker-supplied observations or generated checkers."""
import csv
import io
import json
from .catalog import outputs
from .io import canon, load_json, read, sha


def condition(step, run):
    rule = step.get('when')
    if rule is None:
        return None
    value = load_json(read(run / rule['file']).decode())[rule['field']]
    if type(value) is not type(rule['value']):
        raise ValueError('condition operand type mismatch')
    other = rule['value']
    result = {'eq': lambda: value == other, 'gt': lambda: value > other, 'gte': lambda: value >= other, 'lt': lambda: value < other, 'lte': lambda: value <= other}[rule['op']]()
    return {'rule': rule, 'observed': value, 'result': result}


def validate(step, context, skipped=False):
    run, original, prior = context['run'], context['input'], context['prior']
    a, action = step['args'], step['action']
    def raw(n):
        return read(run / n)
    def obj(n):
        return load_json(raw(n).decode())
    def require(ok):
        if not ok:
            raise ValueError('postcondition: ' + step['id'])
    if skipped:
        require(all(not (run / n).exists() and not (run / n).is_symlink() for n in outputs(step)))
        return {}
    names = outputs(step)
    if action == 'files.snapshot@1':
        require(raw(a['snapshot']) == read(original))
        require(raw(a['digest']).decode().strip() == sha(read(original)))
    elif action == 'csv.validate@1':
        records = list(csv.reader(io.StringIO(raw(a['source']).decode(), newline='')))
        require(bool(records) and records[0] == a['columns'])
        unique = {}
        for values in records[1:]:
            require(len(values) == len(a['columns']))
            row = dict(zip(a['columns'], values))
            require(bool(row[a['key']]) and all(row[k] for k in a['nonempty']))
            require(all(row[k] in allowed for k, allowed in a['enums'].items()))
            require(all(bool(row[k]) and all('0' <= c <= '9' for c in row[k]) for k in a['integers']))
            identifier = row[a['key']]
            require(identifier not in unique or unique[identifier] == values)
            unique[identifier] = values
    elif action == 'csv.select@1':
        table = list(csv.reader(io.StringIO(raw(a['source']).decode(), newline='')))
        header = table[0]
        selected = {}
        for values in table[1:]:
            row = dict(zip(header, values))
            identifier = row[a['key']]
            require(identifier not in selected or selected[identifier] == values)
            selected[identifier] = values
        expected = [header] + [selected[k] for k in sorted(selected) if all(selected[k][header.index(f)] == v for f, v in a['where'].items())]
        require(list(csv.reader(io.StringIO(raw(a['target']).decode(), newline=''))) == expected)
    elif action == 'csv.aggregate@1':
        table = list(csv.reader(io.StringIO(raw(a['source']).decode(), newline='')))
        position = table[0].index(a['field'])
        values = [r[position] for r in table[1:]]
        require(all(v and all('0' <= c <= '9' for c in v) for v in values))
        observed = obj(a['target'])
        require(canon(observed) == canon({'count': len(values), a['sum_key']: sum(int(v) for v in values)}) and all(type(v) is int for v in observed.values()))
    elif action == 'json.threshold@1':
        total = obj(a['source'])[a['field']]
        require(type(total) is int)
        applies = total >= a['threshold']
        require(canon(obj(a['target'])) == canon({'decision': 'REVIEW_REQUIRED' if applies else 'NOT_APPLICABLE', a['field']: total, 'threshold_cents': a['threshold']}))
        if applies:
            require(canon(obj(a['review'])) == canon({a['field']: total, 'threshold_cents': a['threshold'], 'reason': f"{a['field']} >= {a['threshold']}"}))
        else:
            require(not (run / a['review']).exists())
            names.remove(a['review'])
    elif action == 'files.digest@1':
        source = raw(a['source'])
        require(canon(obj(a['target'])) == canon({'sha256': sha(source), 'bytes': len(source)}))
    elif action == 'json.emit@1':
        require(canon(obj(a['target'])) == canon(a['value']))
    elif action == 'files.report@1':
        expected = {'files': {n: sha(raw(n)) for n in prior}}
        if a.get('decision'):
            expected['decision'] = obj(a['decision'])
        require(canon(obj(a['target'])) == canon(expected))
    else:
        raise ValueError('unknown checker')
    return {n: sha(raw(n)) for n in names}
