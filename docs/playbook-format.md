# Structured Markdown and operation reference

The executable contract consists of JSON blocks. Prose is explanatory. Every
H2 heading must have a valid uppercase step ID and own exactly one step block.
The declaration's ordered IDs must match those headings. Compilation refuses
unsupported fields/operations, duplicate JSON keys, forward references,
output reuse and case aliases of reserved artifacts.

## Minimal complete contract

````markdown
# Document digest

```dpr-playbook
{"schema":1,"id":"digest","steps":["D01","D02"]}
```

## D01 Snapshot

```dpr-step
{"id":"D01","action":"files.snapshot@1","args":{"snapshot":"copy.txt","digest":"copy.sha256"}}
```

## D02 Digest

```dpr-step
{"id":"D02","action":"files.digest@1","args":{"source":"copy.txt","target":"digest.json"}}
```
````

Save it as a new Markdown file, compile, review, approve, then run it against
one input file. No engine change is required. IDs match `[A-Z][A-Z0-9_-]{0,31}`;
playbook IDs use lowercase letters, digits and hyphens, beginning with a letter.
Contracts are bounded to 128 steps and one megabyte of source.

## Versioned operations

| Action | Required arguments | Result |
| --- | --- | --- |
| `files.snapshot@1` | `snapshot`, `digest` | Original bytes and SHA-256 text |
| `csv.validate@1` | `source`, `columns`, `key`, `enums`, `integers`, `nonempty` | Validation only; identical duplicates permitted, conflicting duplicates fail |
| `csv.select@1` | `source`, `target`, `key`, `where` | Equality filtering, deduplication and key ordering |
| `csv.aggregate@1` | `source`, `target`, `field`, `sum_key` | Row count and nonnegative integer sum |
| `json.threshold@1` | `source`, `target`, `field`, `threshold`, `review` | Invoice review decision and optional review file |
| `files.digest@1` | `source`, `target` | SHA-256 and byte count |
| `json.emit@1` | `target`, `value` | The declared JSON object |
| `files.report@1` | `target`, optional `decision` | Hashes of previous artifacts, optionally a previous decision |

See the complete [invoice contract](../examples/invoices.md) for CSV argument
types. `json.threshold@1` retains the invoice format, including
`threshold_cents`; it is not a generic policy language. A new domain requires
a reviewed operation and checker implementation, not a model-generated import.

Artifacts are flat ASCII filenames, not paths. Different steps cannot overwrite
the same artifact, including case aliases on macOS. Input references must name
previously declared outputs. Host files such as `events.jsonl`, `manifest.json`
and `checkpoint.json` are reserved.

## Conditions

```json
{
  "id": "D03",
  "action": "json.emit@1",
  "args": {"target": "notice.json", "value": {"reason": "at least four bytes"}},
  "when": {"file": "digest.json", "field": "bytes", "op": "gte", "value": 4}
}
```

A condition references an earlier JSON artifact and scalar field. `eq` accepts
matching string or integer operands. `gt`, `gte`, `lt`, `lte` require integers.
Booleans are not integers for this contract. No `eval`, arbitrary expression,
shell command or Python import is accepted.

A false condition produces begin/result receipts with `NOT_APPLICABLE` and
no action outputs. The verifier rechecks the observed value. Dependent steps
with the same false guard do not read missing action inputs. If a guard itself
needs an unavailable artifact, execution refuses rather than guessing.

A false condition is not a failed assertion. The run can still complete when
the guarded effect is not applicable. Do not encode a mandatory equality check
as `when`; there is no generic two-artifact comparison primitive.

`json.emit@1` verifies a declared object, not the truth of events named in it.
`files.report@1` binds artifact bytes, not their business quality. See
[fit and evidence limits](when-to-use.md).

## Importing free prose

```sh
"$DPR_PYTHON" -m dpr draft /path/to/existing.md > candidate.md
```

The draft preserves headings and preamble and emits `UNRESOLVED` operations.
It cannot compile until an operator resolves them and reviews the mapping.
An external LLM may propose that mapping, but no automatic semantic-equivalence
proof or automatic checker generation is implemented.

## Adding an operation

A new operation needs an explicit argument contract in `dpr/catalog.py`, a
host implementation in `dpr/operations.py`, separately implemented
postconditions in `dpr/checks.py`, meaningful success/failure/partial-effect
tests, and a reviewed reconciliation policy. Update the documentation and
reapprove affected contracts because trusted code hashes change.
