# Deterministic Playbook Runner

<table>
  <tr>
    <td width="64"><a href="https://www.florian.bruniaux.com/about/?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=deterministic-playbook-runner"><img src="https://cc.bruniaux.com/author.png" width="56" height="56" alt="Florian Bruniaux" /></a></td>
    <td><strong><a href="https://www.florian.bruniaux.com/about/?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=deterministic-playbook-runner">Florian BRUNIAUX</a></strong><br />
      <a href="https://www.florian.bruniaux.com/blog/?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=deterministic-playbook-runner">Blog &#8599;</a> &middot; <a href="https://www.florian.bruniaux.com/projects/?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=deterministic-playbook-runner">Projects &#8599;</a>
    </td>
  </tr>
</table>

[![Tests](https://github.com/FlorianBruniaux/deterministic-playbook-runner/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/FlorianBruniaux/deterministic-playbook-runner/actions/workflows/tests.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/)
[![Status: alpha](https://img.shields.io/badge/status-alpha-orange)](CHANGELOG.md)
[![MIT License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Run file workflows from reviewed Markdown. DPR executes the approved steps
through a broker, records their effects, and verifies the results. New
playbooks reuse the same Python engine and its existing operations.

**Alpha: local files on macOS, with a structured contract.** Free prose produces
an `UNRESOLVED` draft to complete and review. The default worker is a fixed
Python client; an LLM is optional and cannot authorize operations or declare completion.

![Structured Markdown is approved, executed through a protected broker, and checked against authenticated receipts.](docs/assets/dpr-overview.png)

[Guide en français](README.fr.md)

## Decide whether DPR fits

Use DPR when a confined worker must follow an approved local file contract and
cannot be trusted to supply completion evidence. Keep an existing trusted script
or CI job when it already provides the checks you need. See [fit and alternatives](docs/when-to-use.md), including why a signed declaration does not prove a test ran.

The [records example](docs/records-example.md) shows a third domain with the same
engine: two active records in one group survive deduplication and total five units.

## Compile a playbook

From the repository root, using Homebrew Python 3.11+ on Apple Silicon:

```sh
DPR_PYTHON=/opt/homebrew/bin/python3
"$DPR_PYTHON" -m dpr compile examples/invoices.md
```

The runtime uses the standard library. The tested worker policy requires
macOS Seatbelt and Homebrew under `/opt/homebrew`; it refuses to launch a
worker without confinement. See [installation](docs/installation.md) for the
supported setup, then [approve, run and verify the example](docs/getting-started.md).

## Write a playbook with Claude

Open Claude Code at the clone root and use `/dpr`. Codex discovers the same
repository skill as `$dpr`. The [French walkthrough](docs/write-a-playbook.fr.md)
includes a [copyable authoring prompt](prompts/structure-playbook.fr.md) and an
[annotated contract](examples/document.fr.md).

The assistant drafts the contract and an obligation mapping for operator
review. Unsupported operations stay `UNRESOLVED` and fail compilation. The
operator approves the reviewed version before execution.

## Process an invoice file

The [invoice playbook](examples/invoices.md) snapshots the input, validates
rows, keeps unique paid invoices, totals their amounts, flags a review and
writes a report. Its [input fixture](examples/invoices.csv) contains a duplicate
and a void invoice:

```csv
id,status,amount_cents
F001,paid,1050
F002,paid,2000
F002,paid,2000
F003,void,900
F004,paid,525
```

The result excludes the void row and counts F002 once:

```json
{"count": 3, "total_cents": 3575}
```

The run returns `COMPLET`, with a review required and 12 receipts covering six
steps. Give the same contract [two conflicting F002 rows](examples/conflicting.csv)
and it stops at S02 with `INCOMPLET`, before creating `normalized.csv`.

## Make a step conditional

The [document playbook](examples/document.md) first writes a byte count to
`digest.json`. This step creates a notice when that count reaches four:

```json
{
  "id": "D03",
  "action": "json.emit@1",
  "args": {"target": "notice.json", "value": {"reason": "document has at least four bytes"}},
  "when": {"file": "digest.json", "field": "bytes", "op": "gte", "value": 4}
}
```

With [document.txt](examples/document.txt), six bytes produce `notice.json`.
With [tiny.txt](examples/tiny.txt), one byte produces no notice and an
authenticated `NOT_APPLICABLE` receipt. Both runs complete using the same
engine, broker, verifier and catalog as the invoices.

## Reject skipped steps and altered results

| Attempt | Expected behavior |
| --- | --- |
| Request S04 while S02 is authorized | Broker refuses before the effect. |
| Change `totals.json` after completion | Verification returns `INCOMPLET`. |
| Present receipts from another run | Verification rejects the run identity. |

Approval binds the Markdown, plan and code. The broker checks it, saves a
receipt before executing the step, then validates the output and records the
result. After a crash, pending effects are rechecked without replay or remain uncertain.

Workers run under mandatory Seatbelt. The host, controller, approved code and
OS administrator remain trusted. HMAC verification needs that host's key;
the receipts are not public signatures. `COMPLET` means the approved contract
passed its checks, not that an audit found no business problems.

## Run the tests

```sh
PYTHONDONTWRITEBYTECODE=1 "$DPR_PYTHON" -m unittest discover -s tests -v
"$DPR_PYTHON" scripts/campaign.py --protocol-only
```

The suite has 59 local tests. The protocol preflight runs 14 cases without a
model. The [full 18-case campaign](docs/testing.md) adds optional model cases
and checks both document branches. The refreshed local campaign on
2 December 2026 exercised all 18 cases with no false `COMPLET` observed.
The testing guide records a provider-capacity failure and its same-model retry.
This covers those cases, not every possible bypass.

Host keys and prototype proof bundles are not shipped. A clean checkout
creates its own approvals and evidence. The [testing guide](docs/testing.md)
explains how to verify them and configure the experimental Codex adapter.

## Write or extend a playbook

Use the [contract and operation reference](docs/playbook-format.md) to compose
existing actions. A missing operation needs an implementation, separate
postconditions, recovery rules and tests. AWS effects, arbitrary shell commands
and distributed workflows are outside v0.1.

- [Architecture](docs/architecture.md) and [trust boundary](docs/SECURITY.md)
- [Contributing](CONTRIBUTING.md) and [security reporting](SECURITY.md)
- [Roadmap](ROADMAP.md), [changelog](CHANGELOG.md) and [infographic sources](docs/assets/README.md)

Related: [AgentSec Triage](https://github.com/FlorianBruniaux/agentsec-triage)
for repository triage, and [Claude Code Ultimate Guide](https://github.com/FlorianBruniaux/claude-code-ultimate-guide)
for coding-agent documentation.

Code, original documentation and diagrams use the [MIT License](LICENSE).
