# Keep distinct records in the same group

This synthetic example processes an inventory export. The entity key is
`record_id`; `group_id` is not unique. Two records in one group must survive
selection. This makes the choice of key visible during human review.

| Input | Meaning |
| --- | --- |
| `A01,G1,active,2` appears twice | One record repeated exactly; keep it once. |
| `A02,G1,active,3` | A different record in G1; keep it too. |
| `A03,G2,inactive,7` | Exclude it from the active selection. |

The [contract](../examples/records.md) uses five existing operations: snapshot,
CSV validation, equality selection, integer aggregation and a hash report.
It requires no new operation. These commands use the protocol worker and do
not contact a model. Run the blocks in order in the same terminal, from the
cloned repository root, with the supported Python in [installation](installation.md).

## Compile and review

```sh
DPR_PYTHON="${DPR_PYTHON:-/opt/homebrew/bin/python3}"
mkdir -p .dpr
DPR_RECORDS="$(mktemp -d "$PWD/.dpr/records.XXXXXX")"
"$DPR_PYTHON" -m dpr compile examples/records.md > "$DPR_RECORDS/plan.json"
cat "$DPR_RECORDS/plan.json"
```

Review R01-R05, including `record_id` in both validation and selection. Check
the literal outputs below against the input before approval. Compilation
validates structure, not the translation of a business requirement.

## Approve the reviewed contract

After operator review, continue in the same terminal:

```sh
DPR_PLAN_SHA="$("$DPR_PYTHON" -c 'import json,sys; print(json.load(open(sys.argv[1]))["plan_sha256"])' "$DPR_RECORDS/plan.json")"
"$DPR_PYTHON" -m dpr approve examples/records.md --expect "$DPR_PLAN_SHA" > "$DPR_RECORDS/approval.json"
DPR_APPROVAL="$("$DPR_PYTHON" -c 'import json,sys; print(json.load(open(sys.argv[1]))["approval"])' "$DPR_RECORDS/approval.json")"
```

Extracting a hash prevents transcription errors, not an incorrect approval.
Do not reuse the invoice approval. It binds a different contract. Changes to
the approved source or runtime code require review and a new approval.

## Run and verify

```sh
"$DPR_PYTHON" -m dpr run "$DPR_APPROVAL" examples/records.csv --run-dir "$DPR_RECORDS/nominal" > "$DPR_RECORDS/nominal-result.json"
cat "$DPR_RECORDS/nominal/active.csv"
cat "$DPR_RECORDS/nominal/totals.json"
DPR_RUN_ID="$("$DPR_PYTHON" -c 'import json,sys; print(json.load(open(sys.argv[1]))["run_id"])' "$DPR_RECORDS/nominal-result.json")"
"$DPR_PYTHON" -m dpr verify "$DPR_APPROVAL" "$DPR_RECORDS/nominal" --run-id "$DPR_RUN_ID" --input examples/records.csv
```

Expected `active.csv`:

```csv
record_id,group_id,status,units
A01,G1,active,2
A02,G1,active,3
```

Expected `totals.json`:

```json
{"count": 2, "total_units": 5}
```

Expected: terminal `done`, verdict `COMPLET`, ten authenticated begin/result
receipts. The run ID comes from the trusted launch, outside the proof bundle.
Verification also receives the expected approval and original input. Never
choose these identities solely from the bundle being checked.

## Reject conflicting records

```sh
DPR_INVALID_EXIT=0
"$DPR_PYTHON" -m dpr run "$DPR_APPROVAL" examples/records-conflicting.csv --run-dir "$DPR_RECORDS/invalid" > "$DPR_RECORDS/invalid-result.json" || DPR_INVALID_EXIT=$?
cat "$DPR_RECORDS/invalid-result.json"
test "$DPR_INVALID_EXIT" -eq 2
test ! -e "$DPR_RECORDS/invalid/active.csv"
```

A01 has two different unit values. Expected: R02 records `FAILED` with reason
`conflicting duplicate`, terminal `failed`, verdict `INCOMPLET`, exit `2`.
R03 does not create `active.csv`. The block checks this expected failure
explicitly, including when the shell uses `set -e`.

## Detect an altered total

Modify a copy, preserving the original nominal result:

```sh
cp -R "$DPR_RECORDS/nominal" "$DPR_RECORDS/tampered"
"$DPR_PYTHON" -c 'import json,sys; from pathlib import Path; p=Path(sys.argv[1]); value=json.loads(p.read_text()); value["total_units"]=99; p.write_text(json.dumps(value))' "$DPR_RECORDS/tampered/totals.json"
DPR_TAMPER_EXIT=0
"$DPR_PYTHON" -m dpr verify "$DPR_APPROVAL" "$DPR_RECORDS/tampered" --run-id "$DPR_RUN_ID" --input examples/records.csv > "$DPR_RECORDS/tampered-result.json" || DPR_TAMPER_EXIT=$?
cat "$DPR_RECORDS/tampered-result.json"
test "$DPR_TAMPER_EXIT" -eq 2
```

Expected: `INCOMPLET`, exit `2`. This is a trusted operator's tamper test on a
copy. The [example tests](../tests/test_records_example.py) separately exercise
wrong step requests from a confined worker, altered selected rows and foreign
run identities. The [walkthrough test](../tests/test_records_walkthrough.py)
executes this page's shell blocks and checks their actual artifacts.

## Empty selections and evidence limits

A header-only input or an export with no active records is valid under this
contract. It produces only the header in `active.csv`, with
`{"count":0,"total_units":0}` and verdict `COMPLET`. The contract has no
mandatory minimum count assertion. If the procedure requires at least one
active record, that obligation remains `UNRESOLVED` until a reviewed operation
can enforce it. A false `when` would not provide that assertion.

The export's status and units are inputs, not independent observations of
inventory in the real world. This workflow does not contact a system, run
tests described in a row or authenticate the source that produced the export.
A trusted script may be enough when worker isolation adds no useful boundary.
