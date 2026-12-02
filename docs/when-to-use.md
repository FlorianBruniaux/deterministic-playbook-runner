# Decide whether DPR fits

DPR is an experimental runner for approved local file contracts. Its distinct
purpose is to keep an untrusted worker from choosing effects, skipping required
steps or supplying its own completion evidence. Start with the process you
need to protect, then check the operation catalogue.

## Check the fit

| Question | Decision |
| --- | --- |
| Can the workflow use the existing file/CSV/JSON operations with one input? | It can be represented without extending the engine. Check the exact schemas. |
| Must a confined worker be prevented from inventing results or advancing early? | DPR's broker and authenticated evidence may add a useful boundary. |
| Does a trusted script or required CI job already execute and check the whole process? | Keep it unless a missing trust boundary is demonstrated. |
| Does the task require cloud effects, shell commands, multiple inputs or native client tests? | These operations are absent. An adapter needs reviewed effects, independent checks and recovery rules. |
| Can the assistant edit the controller, approve code or read the host key? | That assistant remains trusted. Wrapping its commands does not isolate it. |

A compatible CSV task is not automatically a reason to adopt DPR. A small Python
script is often sufficient when the whole program is trusted. The reusable
Markdown contract and the worker/broker separation solve different needs.

## Three different kinds of evidence

A report containing `{"tests":"passed"}` proves none of the tests ran.
`json.emit@1` can establish that this declared JSON was written. It cannot
establish the external event described by the JSON.

`files.report@1` inventories hashes of previous artifacts. A hash binds bytes;
it does not prove a PDF is readable, a deployment is healthy, a review is sound
or a browser test happened. Those claims require corresponding observations
and checkers outside the untrusted worker.

For supported CSV operations, the broker executes the transformation and the
verifier recomputes its expected outputs. An original CSV containing human
statements still remains a statement about the outside world.

## A condition is not an assertion

A false `when` makes a step `NOT_APPLICABLE`; the run can still be `COMPLET`.
Use it to describe a genuinely optional effect. Do not use it as an equality
assertion that must stop a run. The current catalogue has no generic comparison
of two artifacts. Missing obligations stay `UNRESOLVED`.

`COMPLET` means the approved contract passed its implemented checks. A wrong
approved threshold or the wrong deduplication key can pass those checks while
violating the original requirement. Review the mapping and literal expected
outputs before approval.

## Choose an example

- [Invoices](../examples/invoices.md): validate, deduplicate paid rows, sum integer cents and record a review decision. [Run and tamper with a copy](getting-started.md).
- [Records](../examples/records.md): preserve separate records in the same group, deduplicate exact repeated records and sum units. [Expected results and failure case](records-example.md).
- [Document](../examples/document.md): count bytes and record both applicable and non-applicable notice branches. [French authoring walkthrough](write-a-playbook.fr.md).

These are synthetic local examples, not evidence of production adoption or a
measured productivity improvement. DPR remains limited to its documented
[trust boundary](SECURITY.md) and [operation catalogue](playbook-format.md).
