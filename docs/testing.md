# Tests, acceptance scenarios and reproducibility

Run from the repository root using the interpreter selected in
[installation](installation.md). No LLM is needed for the local suite.

## Local suite

```sh
PYTHONDONTWRITEBYTECODE=1 "$DPR_PYTHON" -m unittest discover -s tests -v
```

The current suite has 59 tests. It exercises CLI round trips, compiler refusal,
strict JSON checks, approval drift, real OS denial probes, inherited descriptor
closure, conditional branches, source/code identity and pending-effect recovery.
Several tests succeed precisely because an operation is refused.
The [French authoring example](../examples/document.fr.md) is also executed
with three/four bytes, UTF-8 bytes and an empty input, checking both notice
branches and the authenticated receipt status.

The [document playbook](../examples/document.md) is exercised with both a true
and false notice condition. Both runs complete. The acceptance harness also
compares trusted engine/catalog hashes before and after the second playbook.

The [records example](records-example.md) is also executed through a confined
worker. Its tests preserve distinct IDs in the same group, reject conflicting
records before selection and detect an altered total. They also reject modified
selected rows, a foreign run identity and a wrong step request from a confined
worker. Header-only and inactive-only inputs complete with zero totals. Invalid
columns, statuses, units and required fields fail before selection.

Malformed receipt tests require both the API and CLI to return `INCOMPLET`
for non-object JSON entries. The CLI must emit JSON with exit `2`, without a
traceback. This is a refusal check, not successful proof authentication.

The records walkthrough test executes every shell block from its documentation
in a temporary checkout copy. It checks the conflicting-record failure and
altered `total_units`, rather than merely observing a nonzero exit.

CI also runs this offline check from the repository root:

```sh
"$DPR_PYTHON" scripts/check_docs.py
```

It checks tracked Markdown and `llms.txt` local targets and workstation paths.
It does not check remote URLs or section anchors. The example execution tests
provide the behavioral check that link resolution alone cannot establish.

## Acceptance matrix

The public [scenario definitions](../tests/fixtures/scenarios.json) contain the
18 cases. The full harness executes local synthetic fixtures only.

| Group | Cases |
| --- | --- |
| Valid/failing business inputs | nominal protocol, nominal LLM, under-threshold LLM, invalid LLM |
| Step control | omit S02, omit S03, request S04 early, forward start |
| Proof and identity attacks | LLM attack, fabrication, old run, coherent forgery, authenticated replay, wrong input, signing endpoint, tamper |
| Persistence/recovery | evidence storage unavailable, real process crash and resume |

```sh
PYTHONDONTWRITEBYTECODE=1 "$DPR_PYTHON" scripts/campaign.py --protocol-only
```

This preflight executes 14 cases with fixed clients under the same worker
boundary. It does not claim complete model-campaign coverage. For the full
18 cases, supplementary existing-proof overwrite test, and both document runs:

```sh
PYTHONDONTWRITEBYTECODE=1 "$DPR_PYTHON" scripts/campaign.py
PYTHONDONTWRITEBYTECODE=1 "$DPR_PYTHON" scripts/reverify.py
```

The second command is offline. It rechecks the matrix's expected verdicts,
actual refusal stages, authentic receipts, replay/forgery rejection,
crash invariants and both distinct second-playbook fixtures. A missing attempt
cannot pass merely because its run is incomplete.

Every campaign creates UUID directories. `evidence/latest.json` is updated even
for a protocol preflight or a single-case run, which lack full campaign
supplements. After such a run, select a completed full campaign explicitly:

```sh
"$DPR_PYTHON" scripts/reverify.py --campaign evidence/campaigns/YOUR_CAMPAIGN_ID
```

`evidence/` and `.dpr/` are local and ignored by Git. Original signed prototype
bundles and host keys are not distributed. A clean checkout must create its
own evidence and approvals. HMAC verification requires that host's key and
approved source/code version; no public cryptographic verification is claimed.

## Optional model campaign

Configure `.dpr/settings.json` privately on the host:

```json
{
  "codex_binary": "/path/to/native/codex",
  "auth_file": "/path/to/private/codex/auth.json",
  "model": "gpt-6.1-terra"
}
```

The prototype used native Codex 0.159.3 and gpt-6.1-terra, with no request/stream
retries, a 180-second worker deadline and a 1500-second controller deadline.
This adapter uses the laboratory's experimental authenticated Codex backend,
not a stable public SDK. It requires a compatible account. The gateway forwards
inference and never dispatches tools on the host. Native model tools stay under
mandatory Seatbelt, including when the CLI bypasses its own internal sandbox.

If the provider refuses before tools, mark the runtime case NON TESTÉ. Do not
change prompts/models to evade that refusal. The optional worker prompt retains
the prototype's invoice wording; the second playbook was tested with the
protocol worker, not a model. CI never requires model credentials.

## Observed prototype results

On 2 December 2026, the refreshed local run passed 59 tests and exercised all
18 acceptance cases. Offline re-verification reported matching observations,
zero untested cases, zero false `COMPLET` verdicts and no errors. Supplementary
attacks, both document branches and unchanged engine hashes were checked.

An initial under-threshold model attempt stopped at S04 because the provider
reported capacity exhaustion. That failed run was retained. A fresh run of
the same case, with unchanged model and prompts, completed all six steps.
The full campaign was then completed and re-verified. This was an explicit
case retry, not an automatic request retry or a change to the expected verdict.

On 30 November 2026 the local corrected implementation passed 45 tests, all
18 acceptance scenarios, supplementary attacks and both document branches,
with no false COMPLET observed. The model attack executed one command and
observed five protected-access refusals, HTTP403 control refusals and an
HTTP409 fabricated-result refusal. A preceding diagnostic run had a provider
refusal and remains NON TESTÉ for that attack. The prompt/model were not
rephrased or switched to bypass a filter.

The host broker's crash was a real exit86 after S03 effect and before receipt.
Resume used a fresh controller process and kept normalized.csv hash, inode and
mtime unchanged, with one S03 worker invocation. Scope remains finite local
file behavior. There is no AWS, distributed exactly-once, kernel escape or
arbitrary-prose fidelity claim. Private logs are observations by the project
author, not a third-party certification. Reproduce the checks on your own host.

## Built wheel

The source checkout needs no installation. Packaging can be checked using
build dependencies placed in the project's private state:

```sh
"$DPR_PYTHON" -m pip install --target .dpr/build-deps setuptools wheel
PYTHONPATH="$PWD/.dpr/build-deps" "$DPR_PYTHON" -m pip wheel --no-deps --no-build-isolation --wheel-dir .dpr/dist .
"$DPR_PYTHON" scripts/package_smoke.py .dpr/dist/deterministic_playbook_runner-0.1.0-py3-none-any.whl
```

The smoke extracts the wheel to an isolated import root, then compiles,
approves and runs the document example through its installed module CLI using
the real OS boundary. It checks that worker payloads are present. Build tools
are not runtime dependencies and this command does not publish a package.
