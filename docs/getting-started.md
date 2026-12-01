# Run, fail and verify a playbook

Start at the repository root with a supported interpreter. This walkthrough
uses the protocol worker and does not contact an LLM. Run the blocks in order
in the same terminal. Each attempt gets a unique directory.

## Compile and inspect

```sh
DPR_PYTHON=/opt/homebrew/bin/python3
mkdir -p .dpr
DPR_DEMO="$(mktemp -d "$PWD/.dpr/demo.XXXXXX")"
"$DPR_PYTHON" -m dpr compile examples/invoices.md > "$DPR_DEMO/plan.json"
cat "$DPR_DEMO/plan.json"
```

Read [the source contract](../examples/invoices.md). S01-S06 must cover the
snapshot, validation, normalization, totals, review decision and report. The
compiler checks structure, not the meaning of arbitrary prose.

## Approve the reviewed version

```sh
DPR_PLAN_SHA="$("$DPR_PYTHON" -c 'import json,sys; print(json.load(open(sys.argv[1]))["plan_sha256"])' "$DPR_DEMO/plan.json")"
"$DPR_PYTHON" -m dpr approve examples/invoices.md --expect "$DPR_PLAN_SHA" > "$DPR_DEMO/approval.json"
DPR_APPROVAL="$("$DPR_PYTHON" -c 'import json,sys; print(json.load(open(sys.argv[1]))["approval"])' "$DPR_DEMO/approval.json")"
```

Approval is the trusted operator's decision about the contract. Extracting the
digest avoids a transcription error; it does not replace review. The approval
binds the source, plan and trusted Python/worker code. Changing any of them
requires reapproval.

## Run and independently verify the outputs

```sh
"$DPR_PYTHON" -m dpr run "$DPR_APPROVAL" examples/invoices.csv --run-dir "$DPR_DEMO/nominal" > "$DPR_DEMO/nominal-result.json"
cat "$DPR_DEMO/nominal-result.json"
cat "$DPR_DEMO/nominal/totals.json"
DPR_RUN_ID="$("$DPR_PYTHON" -c 'import json,sys; print(json.load(open(sys.argv[1]))["run_id"])' "$DPR_DEMO/nominal-result.json")"
"$DPR_PYTHON" -m dpr verify "$DPR_APPROVAL" "$DPR_DEMO/nominal" --run-id "$DPR_RUN_ID" --input examples/invoices.csv
```

Expected: terminal `done`, verdict `COMPLET`, 3 unique paid invoices,
3575 cents and a required review. `events.jsonl` has 12 authenticated receipts:
begin and result for each of six steps. Verification recomputes outputs and
authenticates receipts without repeating effects or asking a model.

`run_id` comes from the trusted run command, outside the proof bundle. The
verifier also receives the expected approval and original input. Do not select
identities solely from a bundle you are trying to authenticate.

## Refuse an invalid input

```sh
"$DPR_PYTHON" -m dpr run "$DPR_APPROVAL" examples/conflicting.csv --run-dir "$DPR_DEMO/invalid" > "$DPR_DEMO/invalid-result.json"
DPR_INVALID_EXIT=$?
cat "$DPR_DEMO/invalid-result.json"
printf 'Exit code: %s (expected: 2)\n' "$DPR_INVALID_EXIT"
test ! -e "$DPR_DEMO/invalid/normalized.csv"
```

Expected: S02 fails on conflicting duplicates, terminal `failed`, verdict
`INCOMPLET`, exit `2`, and no normalized output from S03. This is a successful
negative test. The shell blocks expect these failures; do not treat exit `2`
as a successful workflow in automation.

## Detect altered outputs

```sh
cp -R "$DPR_DEMO/nominal" "$DPR_DEMO/tampered"
"$DPR_PYTHON" -c 'import json,sys; from pathlib import Path; p=Path(sys.argv[1]); value=json.loads(p.read_text()); value["total_cents"]=0; p.write_text(json.dumps(value))' "$DPR_DEMO/tampered/totals.json"
"$DPR_PYTHON" -m dpr verify "$DPR_APPROVAL" "$DPR_DEMO/tampered" --run-id "$DPR_RUN_ID" --input examples/invoices.csv > "$DPR_DEMO/tampered-result.json"
DPR_TAMPER_EXIT=$?
cat "$DPR_DEMO/tampered-result.json"
printf 'Exit code: %s (expected: 2)\n' "$DPR_TAMPER_EXIT"
```

Expected: `INCOMPLET` and exit `2`. The operator modifies a copy to test
detection. The original valid result remains intact. Actual worker isolation
is tested separately in the [local suite](testing.md).

## Second playbook and restart

[document.md](../examples/document.md) uses D01-D04 and the same engine. Six
bytes produce a notice; one byte produces an authenticated `NOT_APPLICABLE`
result for that step. Both runs complete with eight receipts. The runner tests
exercise both branches:

```sh
PYTHONDONTWRITEBYTECODE=1 "$DPR_PYTHON" -m unittest discover -s tests -p test_runner.py -v
```

To resume a host-registered run, use its original `run` command and add
`--resume`. The controller validates the checkpoint and the broker reconciles
the pending effect without executing it again. An uncertain effect refuses
replay. A new execution requires a fresh directory.

| CLI exit | Meaning |
| --- | --- |
| `0` | Command succeeded, or execution verification returned `COMPLET`. |
| `2` | Admission/command error or `INCOMPLET`. Inspect the result and diagnostics. |

Continue with [authoring](playbook-format.md) or [the acceptance campaign](testing.md).
