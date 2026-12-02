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
It changes no runtime code.

From the cloned repository root, using the supported Python in
[installation](installation.md):

```sh
DPR_PYTHON=/opt/homebrew/bin/python3
"$DPR_PYTHON" -m dpr compile examples/records.md
```

Review all five steps and their arguments. Then follow the
[approval/run/verify walkthrough](getting-started.md), replacing the source
with `examples/records.md` and the input with `examples/records.csv`. Use fresh
run directories and obtain the expected run ID from the trusted launch.
Do not reuse the invoice approval: it binds a different contract.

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

The nominal result is `COMPLET`, with ten authenticated begin/result receipts.
With [records-conflicting.csv](../examples/records-conflicting.csv), A01 has
conflicting unit values. R02 fails, the verdict is `INCOMPLET` and R03 produces
no `active.csv`. A trusted operator can also alter a copy of the nominal totals:
verification with the original expected run/input/approval must reject it.
The [example tests](../tests/test_records_example.py) exercise these outcomes.

The export's status and units are inputs, not independent observations of
inventory in the real world. This workflow does not contact a system, run
tests described in a row or authenticate the source that produced the export.
A trusted script may be enough when worker isolation adds no useful boundary.
