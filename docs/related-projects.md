# Related projects and research

Reviewed on 1 December 2026 using Agentic Ecosystem Map, public repository sources and official documentation. This is a source review. No competing project's runtime or security boundary was tested in this pass.

**Calcifier and SLC/Playbook are the closest compilation references. SOPkit and Devkit provide reusable execution patterns. Sanna and in-toto address authenticated evidence.** These cover different parts of DPR's problem. This review does not establish an equivalent that translates arbitrary prose, preserves its full meaning and prevents a hostile worker from forging completion.

DPR's initial lab compared SLC/Playbook with a fixed Python runner. The projects below are references for further work. DPR's runtime uses its own Python engine and the standard library.

## What counts as an equivalent

A candidate needs more than a step list or a successful tool call:

1. Convert a procedure into an inspectable executable contract, with unresolved requirements exposed before approval.
2. Enforce the approved order and conditions outside the worker's control.
3. Observe effects and check postconditions independently of the worker's claims.
4. Protect the evidence issuer and trust anchor from that worker, bind evidence to the expected run and input, and reject replay.
5. Recover after a crash without silently repeating an uncertain effect or declaring it complete.

Compilation fidelity, deterministic control flow and authentic execution evidence are separate properties. A signature authenticates its issuer's statement. Its value depends on what that issuer observed and which authority the worker could reach.

## Compilation and execution candidates

Confidence below concerns the project's relevance to this comparison. It does not certify its security.

| Project | Relevant mechanism and source | Qualification needed for DPR's use case | License / last push checked |
| --- | --- | --- | --- |
| [Calcifier](https://github.com/trailofbits/calcifier) | Compiles `SKILL.md` into reviewable Python recipes, with typed agent responses. The [README](https://github.com/trailofbits/calcifier/blob/2b9b094573eb3256948180fe936ecd6076b02ac8/README.md) explicitly separates mechanical checks from task correctness. High relevance. | Use `--require-compiled` to reject its whole-skill agent fallback. Generated Python runs on the host. Review the recipe, effect permissions and evidence isolation. | MIT / 2026-11-25 |
| [SLC](https://github.com/sublang-ai/slc) + [Playbook](https://github.com/sublang-ai/playbook) | Prose → GEARS requirements → XState machine → executable runtime. [SLC's compilation contract](https://github.com/sublang-ai/slc/blob/5252cc9ef15d1a33e7aeb536ed4bc1b375fa0ea1/README.md) exposes intermediates and mechanical checks. High relevance. | Agent work inside a state still needs effect checks and an authority boundary. Mechanical completion does not prove semantic equivalence with the source. | Apache-2.0 / both 2026-11-30 |
| [SOPkit](https://github.com/s0912758806p/agentic-sop-to-work) | Python runner, declared tool steps, bounded graph edges and deterministic output gates. The [kit reference](https://github.com/s0912758806p/agentic-sop-to-work/blob/11ac66b3c849f734c4d5bb7989888851a2790557/plugins/agentic-sop-kit/kit/README.md) describes schema, trace and recomputation checks. High relevance. | Content gates are configured per step. A manifest and recomputation check do not by themselves establish a protected evidence issuer. Qualify worker access to tools, checks and run artifacts. | MIT / 2026-10-30 |
| [Devkit](https://github.com/5uck1ess/devkit) | YAML workflows, MCP state and host hooks. Its [advance handler](https://github.com/5uck1ess/devkit/blob/38f32859e160cb3861f857f0265188de2c6beffc/src/mcp/tools.go#L364) executes command steps in the engine, while prompt steps accept agent output and validate configured requirements. High relevance. | Separate engine-observed command results from agent-supplied summaries. Host hooks and configured gates need their own bypass tests. Protected, independently issued completion evidence remains unqualified here. | MIT / 2026-11-25 |
| [FlowForge](https://github.com/kagura-chen/flowforge) | YAML graph, SQLite state and CLI transitions. In the reviewed [engine](https://github.com/kagura-chen/flowforge/blob/4ca57aeda388c1b83c9b6ba5ccdc4f3ab9d1c217/src/engine.ts), `next()` advances the current node and records an optional supplied result. Medium relevance. | That transition function does not execute or verify the task described by the node. Sequential `next` calls are insufficient evidence that the underlying tasks happened. This is a code observation, not an executed bypass test. | MIT / 2026-08-27 |

For example, DPR's invoice contract requires S02 to validate rows before S03 produces `normalized.csv`. A graph can record S02 → S03 correctly while accepting a fabricated S02 summary. The relevant comparison is whether the trusted executor actually validated the approved input and whether the verifier can authenticate that observation.

## Evidence and recovery references

| Project | Relevant mechanism and source | Boundary to preserve | License / last push checked |
| --- | --- | --- | --- |
| [Sanna](https://github.com/sanna-ai/sanna) | Policy enforcement and Ed25519 receipts with offline verification. Its [threat model](https://github.com/sanna-ai/sanna/blob/bea0573ae8bf17023b52f04c6165d300aabd1e8d/README.md#threat-model) covers trusted signer keys and explicitly excludes bypassing the gateway or decorated functions. High relevance for evidence. | Signing keys, policy and the enforcement route need protection. A receipt does not prove outcome correctness. Coverage of the entire approved playbook needs a separate contract and verifier. | AGPL-3.0 / 2026-11-30 |
| [in-toto](https://github.com/in-toto/in-toto) | Signed layouts, authorized step signers, input/output metadata and verification inspections. The [official walkthrough](https://in-toto.io/docs/getting-started/) explains these checks. High relevance for provenance. | Secure the signers and explicitly declare artifact rules. Attestations alone do not confine a hostile agent or compile a prose procedure. Public-key verification is an alternative to DPR's host-private HMAC model. | Apache-2.0 / 2026-08-27 |
| [Temporal](https://github.com/temporalio/temporal) | Durable workflow execution and replay against recorded event history, described in the [execution overview](https://docs.temporal.io/workflow-execution). High relevance for recovery. | Replay consistency concerns workflow control. External effects still require activity design, [idempotency](https://docs.temporal.io/activity-definition#idempotency) and appropriate checks. A hostile worker and authenticated business evidence require additional controls. | MIT / 2026-12-01 |

The 2019 paper [in-toto: Providing farm-to-table guarantees for bits and bytes](https://www.usenix.org/conference/usenixsecurity19/presentation/torres-arias), by Torres-Arias and colleagues, is a research reference for checking a declared process against authenticated step metadata. It addresses software supply chains, rather than Markdown-to-runner compilation.

## Adjacent results and retrieval errors

[Agentic SWE](https://github.com/agentic-swe/agentic-swe) governs a coding pipeline and renders receipts from work artifacts. [LACP](https://github.com/0xNyk/lacp) wraps coding-agent runs with policy gates, evidence and recovery controls. Their [receipt description](https://github.com/agentic-swe/agentic-swe#what-receipt-looks-like) and [run contract](https://github.com/0xNyk/lacp#what-lacp-controls) make them relevant to operator workflows. This pass did not establish equivalence with DPR's protected file-operation broker.

[Booping](https://github.com/A/claude-booping) supplies Markdown playbooks and project state for a development loop. Its README announces a final public release with future development private. That maintenance statement matters even though GitHub does not mark the repository archived.

Broad corpus queries also returned Figma SOP documentation, a bibliography repository and repositories whose descriptions contained license text. Matching “SOP”, “compiler” or “state machine” in separate passages did not make them workflow executors. These were discarded after relevance screening.

## How the map was searched

Four text searches returned 94 distinct candidate identities before manual screening. Required groups covered:

- playbook / runbook / SOP / workflow with Markdown / deterministic / compiler / state machine
- agent / LLM / worker with attestation / receipt / audit trail / evidence / provenance
- playbook / runbook / SOP with compile / compiles / compilation / compiler
- deterministic workflow / deterministic execution / workflow enforcement / state machine

Optional terms covered protected effects and evidence. Two searches explicitly excluded awesome lists and tutorials. No canonical category filter or semantic search was used. The map supplied SOPkit, Devkit, FlowForge, Sanna, Agentic SWE, LACP and Booping as leads. Their public sources were refreshed. SLC/Playbook and Calcifier came from the initial lab, while Temporal and in-toto were checked as adjacent infrastructure.

All four searches reported partial coverage because matching routes hit result caps. The map's collection queries bias coverage, README coverage is incomplete, commercial or closed products are underrepresented, and metadata can be stale. Automated audit labels are not human validation. Absence from this corpus is not absence from the market. Public-source review here does not replace an adversarial runtime evaluation.

## What to compare next

Prioritize Calcifier for Python generation, SLC/Playbook for prose-to-state-machine compilation, and Sanna/in-toto for verifiable evidence. Reuse DPR's [acceptance scenarios](../tests/fixtures/scenarios.json) to test skipped steps, supplied fake results, old-run replay, wrong input, signing-oracle access, output tampering, unavailable proof storage and uncertain recovery. Adapt the harness without weakening the expected refusals.

The [Perplexity research prompt](perplexity-research-prompt.md) asks for other candidates, papers, source-level evidence and a build-versus-reuse recommendation. No Perplexity query was executed for this review.
