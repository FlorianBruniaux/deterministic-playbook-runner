# Architecture and evidence flow

The contract is data interpreted by a fixed Python runtime. A new playbook
using existing operations changes Markdown, not orchestration code.

```mermaid
sequenceDiagram
    participant O as Trusted operator
    participant R as Runner
    participant W as Confined worker
    participant B as Protected broker
    participant V as Host verifier
    O->>R: Reviewed, version-bound approval and input
    loop Each ordered step
        R->>B: Authorize current step (host capability)
        R->>W: Request this step
        W->>B: Run ID, input hash, step ID only
        B->>B: Recheck approval and persist begin
        B->>B: Evaluate guard, execute if applicable, validate
        B->>B: Persist authenticated result
        B-->>R: Broker-owned progression state
    end
    R->>V: Expected identity, original input, approval, proofs
    V->>V: Authenticate chain and recompute postconditions
    V-->>O: COMPLET or INCOMPLET
```

## Canonical components

| Module | Responsibility |
| --- | --- |
| `dpr/compiler.py`, `catalog.py` | Closed contract parser and versioned action schemas |
| `dpr/approval.py` | Private approval anchor and trusted code/source identity |
| `dpr/runner.py` | Sequence, host registration, checkpoint, worker launch and resume |
| `dpr/broker.py` | Authorize, execute, persist observations and reconcile |
| `dpr/operations.py`, `checks.py` | Reviewed file effects and separate postconditions |
| `dpr/verifier.py` | Authenticate the successful prefix and final business outputs |
| `dpr/isolation.py` | Mandatory worker process boundary |
| `dpr/server.py` | Broker transport and optional inference-only gateway |
| `worker/` | Public clients and fixed adversarial probes |

## Approval and authority

Approval is a trusted host action, stored separately from proof bundles. It
binds the complete source, compiled plan and runtime/worker code. The broker
checks the approval again before admitting an operation. Control endpoints
require a separate random capability that workers do not receive.

A worker cannot request arbitrary paths or results: it submits only identities.
The broker obtains arguments from the approved contract, performs the file
operations and records its own observations. Worker stdout, native model logs
and a textual claim of success cannot advance execution.

## Evidence and crash recovery

Receipts bind run/input identity, source and approval versions, sequence,
previous authentication, step, phase, observed hashes and condition. HMAC
approval and receipt domains are separate. A begin is persisted before effect;
a result follows successful host validation. False branches have explicit
NOT_APPLICABLE evidence.

The broker authenticates the journal on restart and recomputes the successful
prefix. A pending effect is observed through its postconditions without replay.
If the evidence cannot establish it, the state stays uncertain. A controller
lock protects registration before a broker lock protects the run.

The prototype crash test exits the broker after S03 writes, before its result
receipt. A fresh controller resumes after reconciliation and checks that
hash, inode and mtime are unchanged with one S03 worker. This is a local-file
recovery test, not exactly-once execution for arbitrary services.

## Meaning of the verdict

`COMPLET` means all applicable steps in the approved contract have authenticated
begin/result coverage and passing recomputed checks. `INCOMPLET` covers failed,
missing or unauthenticated execution evidence. Completion does not certify
business compliance or the translation from prose. A future audit contract
could complete while reporting findings if its approved semantics say so.

The verifier is outside the untrusted worker but is part of the trusted host
implementation. It was written by the same author as the runtime; separate
code is not a formal independent proof. Read the [trust assumptions](SECURITY.md)
and [test coverage](testing.md).
