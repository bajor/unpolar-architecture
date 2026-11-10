---
type: Architecture View
status: Proposed
---
# 23. Local verification skills, living maps and formal assurance

**[design choice]** Every executable application repository owns one application
verification skill, for example `.agents/skills/verify-unpolar/`. Generic skills
remain pinned shared payloads; app-specific scenarios and expected behavior are
never maintained in the generic repository.

## Feature map with one source of truth

Each feature's `features/<id>/verification.json` is its authoritative scenario
source. The local skill contains a generated feature-map index linking those
sources and orchestrating application-specific run/doctor/journey/cleanup recipes.
Generated indexes are infrastructure exceptions; feature-specific tests, fixtures,
contracts and scenario definitions remain within their one owning feature root.
Independent requirements remain normative even if source-derived observations differ.

| Entry fields | Contract |
|---|---|
| Identity/ownership | Stable feature ID, one canonical owner directory, platform targets and owner |
| Intent/access | What it does, user entry points, approved requirement IDs and expected observable behavior |
| Contracts | Owned/consumed contract IDs, semantic/schema versions and state-machine properties |
| Execution | Launch, doctor, fixtures, commands, prerequisites, tests and cleanup/recovery |
| Devices/tools | Required simulator/device/OS/configuration, shared skill IDs and negotiated capabilities |
| Observation/debugging | Success assertions, side effects, diagnostic recipes and failure states |
| Performance | Scenario IDs, workload/model digest, build/hardware and approved comparison policy |
| Evidence | Required result schemas/artifact kinds, test/scenario identities and input digest rules |

A draft example is [machine-readable](specs/feature-verification.example.json).
Its empty executed-evidence set and blocked status are deliberate. A future empty
repository cannot claim pstack generated and verified an application workflow.
Use create-verification-skill only once runnable code exists; complete its executed
launch, doctor, journey, evidence and cleanup proof before product admission.

## PR-triggered maintenance automation

1. The trusted planner computes affected features from source/build/contract/shared
   dependencies, config, tests and renamed/deleted files. It compares inventory
   to independent requirements; zero affected features is not an agent assertion.
2. Explicitly invoke the adapted maintain-verification-skill workflow in a sandbox.
   Give it source/contracts and approved expectations, not write access to policy,
   secrets, release controls or product implementation.
3. The maintenance agent proposes affected map/workflow/test-reference updates only.
   A mismatch with requirements is a defect or proposed requirement change, not
   permission to redefine expected behavior to make the implementation pass.
4. Execute relevant verification on an immutable candidate including the proposed
   map. Gather native/debug/performance evidence when applicable. Failed or missing
   prerequisites produce blocked work and leave sync markers unchanged.
5. The deterministic map gate validates ownership, scenario/test references,
   requirement versions and freshness digests. Independent review examines changed
   expectations. If the agent creates a commit, the new SHA needs new verification.
6. Attach the proposed diff/report to the PR. A bot cannot self-approve changed
   requirements, merge its own repair or silently publish product changes.

A scheduled full run covers every feature, not only recently changed paths. Its
failure opens findings/update proposals and blocks an affected release. PR checks
still require current affected-feature evidence; last night's passing run is not
a substitute. No timestamp-only freshness or authored verified=true field is trusted.

## Freshness calculation

Hash source closure, contracts, approved requirements, scenario definitions,
tests/generators, dependency locks, compiler/runtime, shared skill lock, verifier,
policy, device/configuration and input fixtures. Exclude generated result fields
from self-referential hashes. CI binds the input digest to actual source/base SHAs
and a collector-controlled attempt/nonce. Changed dependencies invalidate consumers.
Unknown analysis expands the closure or blocks. Deleted scenarios are compared
with the independently required scenario inventory.

## Formal verification with purpose

Apply adapted create-formal-verification-skill/maintain-formal-verification-skill
only to consequential invariants. Choose the smallest appropriate method. A bounded
state-machine property test may suffice; TLA+/TLC is appropriate for interleavings,
and SMT is appropriate for bounded arithmetic/serialization constraints. No tool
is installed or proof run by writing this specification.

| Candidate model | Required properties | Implementation mapping and assumptions |
|---|---|---|
| Model activation/rollback | Never activate an unvalidated/mismatched tuple; at most one active generation; interrupted swap retains a recoverable tuple | Pure activation transition plus actual transactional shell; bounded artifacts, crashes and concurrent commands |
| Feedback/sync | Idempotent replay, convergence under eventual delivery, explicit undo/conflict semantics, no clock-based preference winner | Event projection, store transaction and sync adapter; bound devices/events and state fairness assumptions |
| Consent/account/erasure | No upload without current destination consent; no cross-account reassignment; tombstone prevents resurrection | Pure authority transitions and actual effect reauthorization/store mapping; controlled destinations only |
| Cancellation/retry | Stale generations cannot apply effects; bounded retry preserves operation identity | Request/queue state machines plus cancellation checks at effect execution |

Feature-specific formal models, properties and fixtures remain under their unique
feature owner. Local skills orchestrate those sources or contain generated
projections; a system-wide model needs an explicitly registered shared owner.

Every formal artifact records property IDs, independent requirement IDs, tool and
version/digests, assumptions, bounds, fairness, exact verification command, mapped
symbols/source closure, verified versus unmodeled scope, result and counterexample.
A successful abstract model is design evidence; implementation assurance also
needs refinement/conformance properties against actual transitions and adapter tests.

1. Pin and provision the checker/runtime before CI. Resolve complete optional
   statechart dependencies if selected; do not allow a moving first-run download.
2. Run every registered property and check nonempty explored-state/property counts.
   Timeout, truncated exploration or unchecked properties are nonpassing.
3. Introduce a known broken guard/update in an isolated real-code variant and
   demonstrate the relevant assertion/counterexample. Compile failure is not proof.
4. Revalidate after mapped code/contracts/adapters or assumptions change. Protect
   property removals, reduced bounds and source-mapping omissions independently.
5. Keep the prior sync revision when work is blocked. Review model updates that
   change expected behavior rather than merely expand implementation coverage.

**Acceptance:** missing scenario, omitted affected feature, changed requirement,
old evidence, weakened property, unmapped state write and reduced proof bounds
fail the gate. A fresh map or diagram cannot conceal a product regression.
[Property/mutation strategy](27-functional-core-verification.md) and
[trusted automation](24-buildkite-automation.md) provide complementary assurance.
