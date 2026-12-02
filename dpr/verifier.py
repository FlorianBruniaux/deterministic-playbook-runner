"""Authenticate the execution prefix and recompute host postconditions."""
import hmac
from pathlib import Path
from .approval import load_approval, mac
from .catalog import inputs
from .checks import condition, validate
from .io import load_json, read, sha


def manifest_for(run_id, original, approval):
    return {'schema': 3, 'run_id': run_id, 'input_path': str(Path(original).resolve()), 'input_sha256': sha(read(original)), 'spec': approval['plan']['source_sha256'], 'oracle': approval['digest']}


def observed_inputs(step, context, input_sha):
    evidence = condition(step, context['run'])
    active = evidence is None or evidence['result']
    result = {'original': input_sha} if active and step['action'] == 'files.snapshot@1' else {}
    names = inputs(step, context['prior']) if active else []
    if step.get('when') and step['when']['file'] not in names:
        names.append(step['when']['file'])
    result.update({name: sha(read(context['run'] / name)) for name in names})
    return result


def audit(run, run_id, original, approval, key):
    run, original = Path(run), Path(original).resolve()
    current = load_approval(approval['trust'], approval['digest'])
    if current != approval:
        raise ValueError('approval identity')
    expected = manifest_for(run_id, original, approval)
    if load_json(read(run / 'manifest.json').decode()) != expected:
        raise ValueError('request identity')
    journal = run / 'events.jsonl'
    events = [load_json(line) for line in read(journal).decode().splitlines()] if journal.exists() else []
    context = {'run': run, 'input': original, 'prior': []}
    completed, pending, failed, previous = [], None, False, None
    # Authenticate every record before examining business results.
    for i, event in enumerate(events):
        if not isinstance(event, dict):
            raise ValueError('invalid receipt structure')
        body = {k: v for k, v in event.items() if k != 'auth'}
        if not hmac.compare_digest(event.get('auth', ''), mac(key, 'dpr.receipt.v1', body)):
            raise ValueError('receipt authentication')
        if event['seq'] != i + 1 or event['prev'] != previous or any(event[k] != expected[k] for k in ['run_id', 'input_sha256', 'spec', 'oracle']):
            raise ValueError('receipt target/order/chain')
        previous = event['auth']
    for event in events:
        if failed or len(completed) >= len(approval['plan']['steps']):
            raise ValueError('progression after terminal state')
        step = approval['plan']['steps'][len(completed)]
        if event['step_id'] != step['id'] or event['inputs'] != observed_inputs(step, context, expected['input_sha256']):
            raise ValueError('receipt step or input observations')
        if pending is None:
            if event['phase'] != 'begin' or event['validation'] != 'PENDING' or event['outputs'] != {}:
                raise ValueError('durable begin required')
            pending = step['id']
            continue
        if event['phase'] not in {'result', 'reconciled'}:
            raise ValueError('result required')
        pending = None
        if event['validation'] == 'FAILED':
            failed = True
            continue
        evidence = condition(step, run)
        skipped = evidence is not None and not evidence['result']
        expected_status = 'NOT_APPLICABLE' if skipped else 'OK'
        outputs = validate(step, context, skipped=skipped)
        if event['validation'] != expected_status or event['outputs'] != outputs or event.get('condition') != evidence:
            raise ValueError('receipt result observations')
        context['prior'].extend(outputs)
        completed.append(step['id'])
    return {'events': events, 'completed': completed, 'pending': pending, 'failed': failed, 'context': context}


def verify(run, expected_run_id, expected_input, approval, key):
    reasons = []
    try:
        state = audit(run, expected_run_id, expected_input, approval, key)
        if state['failed'] or state['pending'] or len(state['completed']) != len(approval['plan']['steps']):
            raise ValueError('all applicable steps require authenticated begin/result pairs')
    except (ValueError, OSError, KeyError, TypeError, IndexError) as error:
        reasons.append(str(error))
    return {'run_id': expected_run_id, 'verdict': 'INCOMPLET' if reasons else 'COMPLET', 'reasons': reasons}
