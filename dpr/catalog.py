"""Closed, versioned action declarations. Plans cannot introduce Python imports."""
from .io import filename

SCHEMAS = {
    'files.snapshot@1': ({'snapshot': str, 'digest': str}, {}),
    'csv.validate@1': ({'source': str, 'columns': list, 'key': str, 'enums': dict, 'integers': list, 'nonempty': list}, {}),
    'csv.select@1': ({'source': str, 'target': str, 'key': str, 'where': dict}, {}),
    'csv.aggregate@1': ({'source': str, 'target': str, 'field': str, 'sum_key': str}, {}),
    'json.threshold@1': ({'source': str, 'target': str, 'field': str, 'threshold': int, 'review': str}, {}),
    'files.digest@1': ({'source': str, 'target': str}, {}),
    'json.emit@1': ({'target': str, 'value': dict}, {}),
    'files.report@1': ({'target': str}, {'decision': str}),
}

def outputs(step):
    a = step['args']
    if step['action'] == 'files.snapshot@1':
        return [a['snapshot'], a['digest']]
    if step['action'] == 'csv.validate@1':
        return []
    return [a['target']] + ([a['review']] if step['action'] == 'json.threshold@1' else [])

def inputs(step, prior):
    a = step['args']
    if step['action'] == 'files.snapshot@1':
        return []
    if step['action'] == 'files.report@1':
        names = list(prior)
        if a.get('decision') and a['decision'] not in names:
            names.append(a['decision'])
        return names
    return [a['source']] if 'source' in a else []

def validate_args(action, args):
    if action not in SCHEMAS or not isinstance(args, dict):
        raise ValueError('unknown action or invalid arguments')
    required, optional = SCHEMAS[action]
    if not set(required) <= args.keys() or args.keys() - (required.keys() | optional.keys()):
        raise ValueError('missing or unknown action argument')
    for key, value in args.items():
        if type(value) is not (required | optional)[key]:
            raise ValueError('argument type: ' + key)
        if key in {'source', 'target', 'snapshot', 'digest', 'review', 'decision'}:
            filename(value)
        if isinstance(value, str) and not value:
            raise ValueError('empty argument: ' + key)
    if action == 'csv.validate@1':
        cols = args['columns']
        if not cols or any(not isinstance(x, str) or not x for x in cols) or len(set(cols)) != len(cols) or args['key'] not in cols:
            raise ValueError('invalid CSV columns/key')
        for field in ['integers', 'nonempty']:
            if any(not isinstance(x, str) or x not in cols for x in args[field]):
                raise ValueError('invalid CSV constraint')
        for key, choices in args['enums'].items():
            if key not in cols or not isinstance(choices, list) or not choices or any(not isinstance(x, str) for x in choices):
                raise ValueError('invalid enum')
    if action == 'csv.select@1' and any(not isinstance(k, str) or not isinstance(v, str) for k, v in args['where'].items()):
        raise ValueError('invalid equality filter')
    if action == 'csv.aggregate@1' and args['sum_key'] == 'count':
        raise ValueError('sum key collides with count')
