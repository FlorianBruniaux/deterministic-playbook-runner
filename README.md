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

**Execute an approved playbook and verify the evidence for every step.**

DPR turns structured Markdown into a reviewed execution plan for one reusable
Python runner. A protected broker authorizes each operation, records its
observed effects, and produces authenticated receipts. A host verifier checks
the results and decides whether the run is complete.

The default worker is a fixed protocol client. An LLM is optional, and its text
has no authority to authorize a step or declare the final verdict.

![DPR workflow: structured Markdown becomes an approved plan, a protected broker executes authorized steps, and a host verifier checks the outputs and authenticated evidence. Workers remain confined and cannot approve results.](docs/assets/dpr-workflow.png)

[Lire le guide en français](README.fr.md)

Version **0.1 is an alpha for local files on macOS**. Natural-language
translation is not automatic: free prose becomes an unresolved draft that a
human must map to supported operations and review. No PyPI release or hosted
service is provided.

## Start here

| Goal | Command or guide | Result |
| --- | --- | --- |
| Run from a checkout | [Installation](docs/installation.md) | No runtime dependency installation |
| Check the implementation | `"$DPR_PYTHON" -m unittest discover -s tests -v` | Local suite, including actual OS isolation tests, without an LLM |
| Run a real example | [Guided quickstart](docs/getting-started.md) | Valid run, invalid input, and detected output tampering |
| Write another playbook | [Playbook format and operations](docs/playbook-format.md) | A new contract using the same engine |
| Understand the guarantees | [Architecture](docs/architecture.md) and [trust boundary](docs/SECURITY.md) | Responsibilities, evidence and limits |

From the cloned repository root on an Apple Silicon Mac with Homebrew Python:

```sh
DPR_PYTHON=/opt/homebrew/bin/python3
"$DPR_PYTHON" --version
PYTHONDONTWRITEBYTECODE=1 "$DPR_PYTHON" -m unittest discover -s tests -v
"$DPR_PYTHON" -m dpr compile examples/invoices.md
```

Use a compatible Homebrew Python 3.11 or newer. The tested worker policy allows
Homebrew under `/opt/homebrew`; it does not support arbitrary interpreter
locations. Missing OS confinement refuses worker execution. See
[interpreter and platform requirements](docs/installation.md).

## When to use DPR

Use DPR for a repeated file workflow whose operations and checks can be stated
explicitly, especially when an agent must not skip steps or self-attest success.

| Need | Current support |
| --- | --- |
| Reuse one engine for several local playbooks | Yes. Invoice processing and document checks are included. |
| Control step order and conditionally applicable operations | Yes. Only the current approved step can execute. |
| Detect forged evidence, replay or changed outputs | Yes, within the confined-worker and trusted-host model. |
| Compile arbitrary prose into a proven equivalent program | No. Translation still needs human review. |
| Run AWS operations, distributed workflows or arbitrary shell commands | No. New domains need reviewed operations and their own acceptance tests. |

## What the runtime enforces

| Control | Implementation |
| --- | --- |
| Approved contract | Approval binds source, plan and Python/worker code versions. The broker rechecks it before effects. |
| Controlled execution | Workers submit only run identity, input hash and step identity. They cannot submit results to sign. |
| Host-owned evidence | A durable begin precedes the effect, followed by a checked result receipt. HMAC links receipts to run, input, versions and sequence. |
| Bounded worker authority | Mandatory macOS Seatbelt, scratch writes, sanitized environment, closed extra descriptors and broker-only application TCP/IP. |
| Conservative restart | Pending effects are revalidated without replay, or remain uncertain. False branches require authenticated condition evidence. |

The runner chooses the next step from the approved contract and verified broker
state. "Deterministic" refers to that controlled progression, not identical
bytes across runs: inputs, run IDs and observation timestamps can differ.

`COMPLET` means the approved execution contract passed verification. It is not
a certificate of business compliance or a proof that free prose was translated
faithfully. The host, controller, approved code and OS administrator remain
trusted. HMAC verification requires the host key; these are not publicly
verifiable signatures.

## Concrete examples

| Playbook | Input | Expected result |
| --- | --- | --- |
| [Invoices, S01–S06](examples/invoices.md) | [Synthetic invoices](examples/invoices.csv) | 3 unique paid invoices, 3575 cents, review required, 12 receipts |
| Same invoice contract | [Conflicting duplicate](examples/conflicting.csv) | Failure at S02, no normalization, `INCOMPLET` |
| [Document, D01–D04](examples/document.md) | [Six bytes](examples/document.txt) | Snapshot, digest, notice and report, 8 receipts |
| Same document contract | [One byte](examples/tiny.txt) | Notice absent, authenticated `NOT_APPLICABLE`, 8 receipts |

The second playbook uses the same engine, broker, verifier and catalog. It is
a parameterized contract, not another Python program.

## Tests and evidence

The project includes 45 local tests and an [18-scenario acceptance contract](tests/fixtures/scenarios.json).
The documented local prototype campaign exercised all 18 cases, including a
native LLM attack, with no false `COMPLET` observed. Both document branches
completed with unchanged engine hashes. These are bounded observations, not a
universal security guarantee.

Signed prototype bundles and host keys remain private and are not shipped.
A clean checkout can create its own evidence. See [testing and reproduction](docs/testing.md)
for the offline suite, 14-case protocol preflight, optional full LLM campaign,
and verification of evidence generated on your host.

## Documentation

| Need | Document |
| --- | --- |
| Choose Python and run from source | [Installation](docs/installation.md) |
| Execute and verify a playbook | [Guided quickstart](docs/getting-started.md) |
| Author steps, conditions and operations | [Playbook reference](docs/playbook-format.md) |
| Understand approval, execution and proof flow | [Architecture](docs/architecture.md) |
| Run tests and interpret acceptance coverage | [Testing](docs/testing.md) |
| Review the trusted-host model | [Trust boundary](docs/SECURITY.md) |
| Report a vulnerability | [Security policy](SECURITY.md) |
| Contribute | [Contributing](CONTRIBUTING.md) |
| Review scope and shipped changes | [Roadmap](ROADMAP.md) and [changelog](CHANGELOG.md) |
| Regenerate the infographic | [Visual assets](docs/assets/README.md) |

## Related projects

- [AgentSec Triage](https://github.com/FlorianBruniaux/agentsec-triage): repository-local supply-chain and coding-agent triage.
- [Claude Code Ultimate Guide](https://github.com/FlorianBruniaux/claude-code-ultimate-guide): guides and examples for working with coding agents.

## License

Project code, original documentation and generated diagrams use the [MIT License](LICENSE).
