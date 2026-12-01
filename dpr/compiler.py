"""Deterministic parser for the v1 structured Markdown subset."""
import re
from .catalog import inputs, outputs, validate_args
from .io import canon, load_json, sha


def compile_markdown(text):
    if not isinstance(text, str) or len(text.encode()) > 1_000_000:
        raise ValueError('source size/type')
    lines = text.splitlines()
    blocks, headings = [], []
    active = None
    for i, line in enumerate(lines):
        if active is not None:
            if line == '```':
                blocks.append((active[0], active[1], '\n'.join(active[2])))
                active = None
            else:
                active[2].append(line)
            continue
        match = re.fullmatch(r'## ([A-Z][A-Z0-9_-]{0,31})(?: .*|)', line)
        if re.match(r'^ {0,3}##(?:[ \t]|$)', line) and not match:
            raise ValueError('every H2 heading must declare a valid structured step ID')
        if match:
            headings.append((match[1], i + 1))
        if line.startswith('```'):
            if line not in {'```dpr-playbook', '```dpr-step'}:
                raise ValueError('unsupported fenced block')
            active = [line[3:], i + 1, []]
    if active:
        raise ValueError('unclosed block')
    metas = [b for b in blocks if b[0] == 'dpr-playbook']
    if len(metas) != 1:
        raise ValueError('exactly one playbook declaration required')
    meta = load_json(metas[0][2])
    if not isinstance(meta, dict) or set(meta) != {'schema', 'id', 'steps'} or type(meta['schema']) is not int or meta['schema'] != 1 or not isinstance(meta['id'], str) or not re.fullmatch(r'[a-z][a-z0-9-]{0,63}', meta['id']):
        raise ValueError('invalid playbook declaration')
    ids = [h[0] for h in headings]
    if not ids or len(ids) > 128 or len(set(ids)) != len(ids) or meta['steps'] != ids:
        raise ValueError('declared steps and headings differ')
    if metas[0][1] >= headings[0][1]:
        raise ValueError('declaration must precede steps')
    step_blocks = [b for b in blocks if b[0] == 'dpr-step']
    if len(step_blocks) != len(ids):
        raise ValueError('one structured block per step required')
    steps, available, all_outputs = [], set(), set()
    for index, ((identifier, heading_line), (_, block_line, raw)) in enumerate(zip(headings, step_blocks)):
        next_line = headings[index + 1][1] if index + 1 < len(headings) else len(lines) + 1
        if not heading_line < block_line < next_line:
            raise ValueError('step block outside its heading')
        s = load_json(raw)
        if not isinstance(s, dict) or not {'id', 'action', 'args'} <= s.keys() or s.keys() - {'id', 'action', 'args', 'when'} or s['id'] != identifier:
            raise ValueError('invalid step declaration')
        if not isinstance(s['action'], str):
            raise ValueError('invalid action')
        validate_args(s['action'], s['args'])
        for source in inputs(s, available):
            if source not in available:
                raise ValueError('unknown or forward artifact reference: ' + source)
        condition = s.get('when')
        if condition is not None:
            if not isinstance(condition, dict) or set(condition) != {'file', 'field', 'op', 'value'} or condition['file'] not in available or condition['op'] not in {'eq', 'gte', 'gt', 'lte', 'lt'} or not isinstance(condition['field'], str) or not condition['field']:
                raise ValueError('invalid condition reference/operator')
            if type(condition['value']) not in {str, int} or (condition['op'] != 'eq' and type(condition['value']) is not int):
                raise ValueError('invalid condition type')
        names = outputs(s)
        if len({n.casefold() for n in names}) != len(names) or {n.casefold() for n in names} & all_outputs:
            raise ValueError('output overwritten by multiple steps')
        all_outputs.update(n.casefold() for n in names)
        available.update(names)
        steps.append({**s, 'when': condition, 'source_line': heading_line, 'source_block_sha256': sha(raw.encode())})
    return {'schema': 1, 'id': meta['id'], 'source_sha256': sha(text.encode()), 'steps': steps}


def plan_hash(plan):
    return sha(canon(plan))
