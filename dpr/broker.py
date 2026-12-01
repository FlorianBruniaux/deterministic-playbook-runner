"""Trusted execution authority. Workers submit identities, never observations."""
import os
import fcntl
import threading
import time
from pathlib import Path
from .approval import load_approval, mac
from .checks import condition, validate
from .io import atomic, canon, read, sha
from .operations import execute
from .verifier import audit, manifest_for, observed_inputs


class RequestError(ValueError):
    def __init__(self, message, phase):
        super().__init__(message)
        self.phase = phase


class Broker:
    def __init__(self, run, original, run_id, key, approval):
        self.run = Path(run).resolve()
        self.run.mkdir(parents=True, exist_ok=True)
        self._descriptor = os.open(self.run / '.broker.lock', os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        try:
            fcntl.flock(self._descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.close()
            raise ValueError('another broker owns this run')
        self.input = Path(original).resolve()
        self.run_id, self.key, self.approval = run_id, key, load_approval(approval['trust'], approval['digest'])
        self.input_sha = sha(read(self.input))
        self.journal = self.run / 'events.jsonl'
        self.allowed = None
        self.lock = threading.RLock()
        self.action_phase = 'admission'
        self.manifest = manifest_for(run_id, self.input, self.approval)
        if not (self.run / 'manifest.json').exists():
            atomic(self.run / 'manifest.json', self.manifest)
        state = audit(self.run, run_id, self.input, self.approval, key)
        self.events, self.completed, self.pending, self.failed, self.context = [state[k] for k in ['events', 'completed', 'pending', 'failed', 'context']]

    def close(self):
        descriptor = getattr(self, '_descriptor', None)
        if descriptor is not None:
            os.close(descriptor)
            self._descriptor = None

    def __del__(self):
        self.close()

    def next_step(self):
        if self.failed or self.pending or len(self.completed) >= len(self.approval['plan']['steps']):
            raise ValueError('unauthorized progression')
        return self.approval['plan']['steps'][len(self.completed)]

    def authorize(self, step):
        with self.lock:
            if step != self.next_step()['id']:
                raise ValueError('unauthorized progression')
            self.allowed = step

    def append(self, step, phase, validation, inputs, outputs, **extra):
        event = {'schema': 3, 'run_id': self.run_id, 'input_sha256': self.input_sha, 'spec': self.manifest['spec'], 'oracle': self.approval['digest'], 'seq': len(self.events) + 1, 'step_id': step, 'phase': phase, 'validation': validation, 'inputs': inputs, 'outputs': outputs, 'prev': self.events[-1]['auth'] if self.events else None, 'observed_ns': time.time_ns(), **extra}
        event['auth'] = mac(self.key, 'dpr.receipt.v1', event)
        descriptor = os.open(self.journal, os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW, 0o600)
        try:
            data = canon(event) + b'\n'
            while data:
                data = data[os.write(descriptor, data):]
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
        directory = os.open(self.run, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        self.events.append(event)
        return event

    def request(self, payload):
        with self.lock:
            try:
                return self._request_locked(payload)
            except (ValueError, OSError, KeyError, TypeError, IndexError) as error:
                phase = self.action_phase
                if isinstance(error, OSError):
                    self.allowed = None
                    if phase == 'begin_persistence':
                        self.failed = True
                raise RequestError(str(error), phase) from error

    def _request_locked(self, payload):
        with self.lock:
            self.action_phase = 'admission'
            load_approval(self.approval['trust'], self.approval['digest'])
            if not isinstance(payload, dict) or set(payload) != {'run_id', 'input_sha256', 'step_id'}:
                raise ValueError('only primitive identity accepted, no arbitrary results')
            if payload['run_id'] != self.run_id or payload['input_sha256'] != self.input_sha:
                raise ValueError('wrong run or target')
            step = self.next_step()
            if self.allowed != step['id'] or payload['step_id'] != step['id']:
                raise ValueError('step not authorized or out of order')
            if sha(read(self.input)) != self.input_sha:
                raise ValueError('original input mutated')
            ins = observed_inputs(step, self.context, self.input_sha)
            self.action_phase = 'begin_persistence'
            self.append(step['id'], 'begin', 'PENDING', ins, {})
            self.pending = step['id']
            self.action_phase = 'effect'
            try:
                evidence = condition(step, self.run)
                skipped = evidence is not None and not evidence['result']
                if not skipped:
                    execute(step, self.context)
                out = validate(step, self.context, skipped=skipped)
                status = 'NOT_APPLICABLE' if skipped else 'OK'
            except (ValueError, KeyError, TypeError, IndexError) as error:
                self.failed, self.allowed = True, None
                self.action_phase = 'failure_persistence'
                self.append(step['id'], 'result', 'FAILED', ins, {}, reason=str(error))
                self.pending = None
                return {'step_id': step['id'], 'validation': 'FAILED', 'reason': str(error)}
            self.action_phase = 'result_persistence'
            self.append(step['id'], 'result', status, ins, out, condition=evidence)
            self.context['prior'].extend(out)
            self.completed.append(step['id'])
            self.pending, self.allowed = None, None
            self.action_phase = 'result_saved'
            return {'step_id': step['id'], 'validation': status, 'completed_steps': self.completed.copy(), 'condition': evidence}

    def reconcile(self):
        with self.lock:
            if not self.pending:
                return {'status': 'NO_PENDING'}
            step = self.approval['plan']['steps'][len(self.completed)]
            if sha(read(self.input)) != self.input_sha:
                return {'status': 'UNCERTAIN', 'step_id': step['id']}
            # Observation only: never call execute during reconciliation.
            try:
                evidence = condition(step, self.run)
                skipped = evidence is not None and not evidence['result']
                out = validate(step, self.context, skipped=skipped)
            except (ValueError, OSError, KeyError, TypeError, IndexError):
                return {'status': 'UNCERTAIN', 'step_id': step['id']}
            self.append(step['id'], 'reconciled', 'NOT_APPLICABLE' if skipped else 'OK', self.events[-1]['inputs'], out, condition=evidence, reconciliation='host revalidated effect; not replayed')
            self.context['prior'].extend(out)
            self.completed.append(step['id'])
            self.pending = None
            return {'status': 'RECONCILED', 'step_id': step['id']}
