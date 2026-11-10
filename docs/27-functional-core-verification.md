---
type: Architecture View
title: Functional core and verification of domain behavior
status: proposed
timestamp: 2026-11-09
---

# 27. Functional core and verification of domain behavior

**[design choice]** First-party domain logic uses pure functions and immutable
values. Property-based testing and mutation testing are mandatory CI gates for
meaningful domain behavior. This document specifies future infrastructure; none
of its proposed `make` targets, checkers or Buildkite jobs exists in this
documentation repository. No product behavior or test result is claimed.

## 27.1 Pure transitions and explicit effects

**[design choice]** A pure function returns the same result for the same explicit
inputs, leaves its inputs unchanged and performs no observable side effects.
The domain transition contract is
`transition(state: ImmutableState, command: Command) -> Decision`, where
`Decision = Accepted(nextState, effects) | Rejected(error)`. Rejection leaves the
prior state unchanged and emits no effects. Contracts requiring another failure
transition must name it explicitly, such as recording an unsuccessful attempt.

State is an immutable value representing a domain fact, not a mutable object or
hidden process variable. A transition returns a new value; it does not update a
store. An effect is a typed data description, never an executable closure. Its
operation ID, destination capability and permitted payload are explicit. Domain
code cannot execute an effect or access a service locator.

Time, random draws, identifiers, device capabilities and model outputs arrive as
validated command values. Tests supply those values directly. The shell obtains
them through injected clock, random, inference and IO ports. Passing a clock or
network callback into the core does not make its execution pure. Deterministic
random generation may instead take and return an explicit immutable seed.

**[design choice]** Each resource has one declared shell owner: for example, an
actor owns an Apple store or model session, and a browser adapter owns its DOM
handles. Owners serialize accepted operations, persist transitions where required
and execute declared effects. Effect outcomes become new commands. There are no
mutable domain globals, singletons, ambient caches or hidden shared state.
UI framework state belongs to a feature's admitted UI shell, never its domain.

An irreversible effect follows durable authorization. Persist the state change
and pending effect atomically when crash recovery requires both; retries reuse
the operation ID. Cancellation invalidates future work through an explicit
generation or operation state. It cannot undo an effect already acknowledged by
an external system. Model execution and operating-system scheduling are effects,
so determinism of the core does not promise deterministic native inference.
Before dispatching a queued effect, the shell submits its current authorization
and operation generation to the pure transition again. Revoked consent or an
obsolete generation cannot be bypassed by an earlier authorization decision.

## 27.2 Compiler and syntax-aware enforcement

**[design choice]** Every feature registers its pure targets and shell targets.
Pure targets import only admitted immutable contract types, approved pure standard
operations and other pure targets in the allowed dependency graph. The protected
policy records admitted types, calls and shell capabilities outside the candidate
PR's authority. Unresolved calls, reflection and unclassified files fail closed.

| Language | Enforced core subset | Limits and additional verification |
|---|---|---|
| Swift | Separate compiler targets; structs/enums with immutable stored properties and transitively admitted value fields; no reference captures, mutable globals, property wrappers, `inout`, mutating APIs, unsafe pointers or IO imports. SwiftSyntax checks declarations and syntax; compiler-resolved dependency information qualifies call targets. | `let` can contain a reference to mutable data. Strict concurrency and `Sendable` do not prove purity. Unresolved dispatch and macros need an approved expansion/source analysis or remain outside the core. |
| TypeScript | Strict compiler configuration; recursively readonly contracts; compiler-resolved AST checks reject assignments/mutators, mutable captures, ambient globals, DOM/network/time/random APIs, dynamic evaluation, unchecked casts and unapproved imports. | `readonly` is not runtime or deep immutability. Boundary decoding creates owned values; tests freeze reachable inputs and detect alias mutation. `any`, assertions and JavaScript dependencies cannot establish purity. |
| Python | Strict type checking; immutable records and tuples; AST plus resolved import analysis rejects global/nonlocal writes, mutable defaults/fields, dynamic imports/evaluation, IO and ambient clock/random access. Calls are restricted to approved pure functions. | Frozen dataclasses are shallow and can be bypassed. Decorators, descriptors, native extensions and monkey-patching require explicit qualification; unsupported dynamic behavior is excluded from the core. |

**[verified]** TypeScript documents modification through aliasing despite
`readonly`; Python documents frozen records as emulated immutability. SwiftSyntax
provides source parsing and transformation, not a general purity theorem.
See [TypeScript object types](https://www.typescriptlang.org/docs/handbook/2/objects.html),
[Python dataclasses](https://docs.python.org/3/library/dataclasses.html#frozen-instances)
and [SwiftSyntax](https://github.com/swiftlang/swift-syntax).

**[design choice]** The checker enforces a deliberately restricted subset; it does
not decide arbitrary program purity. Compiler/type checks, source dependency
checks, repeated execution, input-alias checks and effect-denial tests complement
one another. Tests alone do not prove absence of effects. Unknown behavior blocks
classification as pure; it does not silently expand the admitted subset.

## 27.3 Mandatory property-based testing

**[design choice]** A property states an observable contract over generated inputs
or command sequences. Generators cover valid values, malformed boundary payloads,
limits, duplicate IDs, clock skew, reordered delivery and cancellation races.
Shrinking reduces a failure to a smaller reproducing input or trace without
violating its required preconditions. Do not compare an implementation with a
second copy of the same algorithm as the only oracle.

| Contract | Required observable property and generated scenarios |
|---|---|
| All domain transitions | Equal explicit inputs produce equal decisions; earlier state/input values remain unchanged; accepted states satisfy construction invariants; rejected commands produce no unauthorized effects. |
| Sync and feedback | Permitted delivery permutations and duplicate deliveries converge; revocations received before marks remain effective; retries do not duplicate durable capture. Generate disconnected devices, skewed timestamps and reconnect order. Convergence assumes eventual delivery, not permanent disconnection. |
| Cancellation and retry | Canceled generations cannot apply late results; retries preserve operation identity and respect the contract's retry budget. Generate cancel/complete ordering and crash/replay. An acknowledged external effect is reported accurately. |
| Model activation | Only a validated compatible artifact can become active; failed or interrupted staging preserves the prior usable model; rollback restores a compatible artifact. Generate base/tokenizer/criteria mismatch, missing files and interrupted activation. |
| Personal preference and rhetoric | Minus is never a rhetoric label or an implicit positive for other content; disabled or mismatched personal adaptation cannot affect the decision; reveal and filtering disablement remain effective. |
| Presentation | Results for another page, content revision, policy revision or model generation cannot change current presentation. Generate recycled DOM identities, navigation and reveal during inference. |
| Export and privacy | Revoked captures are excluded; absent consent cannot create an external-upload effect; exported metadata and permitted content follow the pinned contract. Generate replay and consent revocation boundaries. |

**[verified]** [fast-check](https://fast-check.dev/docs/introduction/) supports
JavaScript/TypeScript generation and shrinking;
[Hypothesis](https://hypothesis.readthedocs.io/en/latest/) supports Python generated
properties and [stateful tests](https://hypothesis.readthedocs.io/en/latest/stateful.html).
[SwiftCheck](https://github.com/typelift/SwiftCheck) supplies Swift property testing.
**[design choice]** Qualify and pin compatible versions before bootstrap succeeds.
SwiftCheck's suitability for the selected Swift/Xcode version is unverified here;
an unavailable compatible runner blocks the Swift property gate, not its removal.

**[design choice]** Every run records source and policy digests, tool versions,
property IDs, generators, example budgets, seed/replay information, exclusions and
results. Save the shrunk counterexample and command trace; preserve a replay
corpus. Replay needs the pinned tool version and serialized input, not a seed
alone. Persisted sensitive inputs stay in access-controlled evidence; CI normally
uses synthetic fixtures. Convert a real defect into a focused regression example.

PRs run the affected dependency closure with a fixed replay corpus and fresh
recorded generation seeds. Scheduled runs explore the complete domain with larger
approved budgets. Failure, flaky reproduction, excessive discarded cases, missing
properties, an empty suite or exhausted mandatory budgets blocks the gate.
Passing finite generation is evidence of tested cases, not a proof for all states.

## 27.4 Mandatory mutation testing

**[design choice]** A mutant deliberately changes one behavior to assess whether
tests detect it. Run a clean baseline first. Mutate domain predicates, transition
guards, identity comparisons, emitted effects, bounded retries and failure paths.
An unrelated harness crash does not demonstrate detection of the changed behavior.

| Language | Selected workflow and limitations |
|---|---|
| TypeScript | Pin StrykerJS and its compatible existing test-runner integration. Upstream documents `npx stryker run`; CI uses the installed locked executable without fetching packages. Verify TypeScript checking and test selection on deliberate defects. [verified: StrykerJS usage](https://stryker-mutator.io/docs/stryker-js/usage/) |
| Python | Pin `mutmut`; upstream documents `mutmut run` and requires fork support. Use an isolated CPU/POSIX worker with pytest and explicit feature-local source/test paths. Do not initialize CUDA/native model contexts in mutation workers. Validate its actual mutation inventory; unsupported source forms require explicit seeded defects. [verified: mutmut documentation](https://mutmut.readthedocs.io/en/latest/) |
| Swift | No maintained native mutation runner is claimed verified. Design a narrowly scoped, pinned SwiftSyntax transformation runner for approved guard/boolean/comparison/effect changes. Compile each candidate, then run the relevant native tests through official Apple CLI tooling. This custom runner remains an infrastructure deliverable requiring its own acceptance evidence. [verified transformation capability: SwiftSyntax](https://github.com/swiftlang/swift-syntax) |

**[design choice]** Record each mutant's source location, operator, patch digest,
compiled status, selected tests, execution status and detecting assertion.
Compile-invalid/type-invalid mutants are invalid, not killed. Timeouts, crashes,
skipped mutants and infrastructure errors are unresolved until classified and
reproduced; they cannot inflate the effective kill result. No executed valid
mutants is a failure where the source has mandatory mutation obligations.

Every contract-critical valid mutant must be killed by a relevant behavioral
failure. A survivor blocks merge. A claimed equivalent mutant needs a human
approved, externally protected explanation tied to its exact source/policy
digest. Noncritical survivor budgets must be explicitly approved before the run;
this specification invents no percentage. Report full counts and the changed
behavior, not only aggregate scores. New or expired exclusions block approval.
Zero-comment policy prohibits inline mutation/type/linter suppression directives;
approved exceptions live in protected policy, not source comments.

## 27.5 Required Buildkite gates and evidence

**[design choice]** These are proposed command contracts for the product repo.
Protected Buildkite jobs invoke the approved verifier on the exact candidate
revision. The candidate cannot replace the runner, shrink its scope, edit the
baseline or approve its own exclusions. Evidence binds the source, requirements,
contracts, feature map, tests, dependency locks, runner and policy revisions.

| Rule | Mechanism | Proposed command | Required gate | Evidence | Failure behavior |
|---|---|---|---|---|---|
| Pure immutable core | Compiler targets, typed call/type allowlist, AST and alias checks | `make verify-purity` | `purity` | Owned-source inventory, resolved edges, diagnostics, negative fixtures | Unknown call, mutation or forbidden effect blocks merge. |
| Domain properties | Generated values/sequences, shrinking and replay | `make test-properties` | `property-swift`, `property-typescript`, `property-python` as applicable | Suite inventory, seeds, budgets, minimal failures, replay results | Missing applicable language job, stale evidence or failed property blocks merge. |
| Tests detect broken behavior | Clean baseline, valid mutants and seeded semantic defects | `make test-mutation` | `mutation-swift`, `mutation-typescript`, `mutation-python` as applicable | Baseline, candidate inventory, patches, classifications, relevant assertions | Critical survivor, unresolved status or missing runner blocks merge. |
| Candidate cannot weaken tests | Protected scope/exclusion policy and trusted test inventory comparison | `make verify-test-policy` | `test-policy` | Scope diff, removed/changed properties, human approvals, verifier digest | Unapproved weakening or empty selection blocks merge. |

Run language jobs in parallel only after baseline/type checks. PR mutation scope
includes changed behavior and dependent contract-critical predicates; scheduled
full runs cannot substitute for missing PR evidence. Requirement, contract,
generator, test or dependency changes invalidate affected cached results.
Properties and mutation complement native smoke tests and formal models; they
cannot establish native UI performance, hardware behavior or model quality.

## 27.6 Deliberate-failure acceptance and unresolved work

**[design choice]** Before the safeguards authorize product development:

1. The infrastructure author demonstrates pure-target rejection of an aliased
   mutable collection, hidden clock read and re-exported IO call in every language.
2. The verifier removes the stale-generation guard, consent check and duplicate
   operation check in isolated candidates. Each defect yields a meaningful failed
   property/test and a replayable minimal trace; the unmodified baseline passes.
3. The verifier supplies a compile-invalid Swift mutant and a timed-out worker.
   Neither counts as killed; unresolved worker failure makes CI nonpassing.
4. Independent review attempts an empty test selector, source-file exclusion,
   all-discarded generator, changed expectation and forged old green report.
   Protected policy and evidence validation reject every attempt.
5. The maintainer records compatible toolchain pins and approved runtime budgets.
   Missing Swift qualification or mutation tooling remains an explicit blocker.

Acceptance requires reproducible passing baselines, detection of every prescribed
defect, replayable failures and trusted exact-revision evidence linked from Entire.
This document records a verification design, not completed implementation.

# References

Primary sources inspected on 2026-11-09 UTC:

- Microsoft. [TypeScript object types](https://www.typescriptlang.org/docs/handbook/2/objects.html).
- Python Software Foundation. [Dataclasses](https://docs.python.org/3/library/dataclasses.html#frozen-instances).
- Swift project. [SwiftSyntax](https://github.com/swiftlang/swift-syntax).
- Dubien, Nicolas. [fast-check introduction](https://fast-check.dev/docs/introduction/).
- Hypothesis team. [Documentation](https://hypothesis.readthedocs.io/en/latest/) and [stateful tests](https://hypothesis.readthedocs.io/en/latest/stateful.html).
- TypeLift. [SwiftCheck](https://github.com/typelift/SwiftCheck).
- Stryker team. [StrykerJS usage](https://stryker-mutator.io/docs/stryker-js/usage/).
- Mutmut maintainers. [mutmut documentation](https://mutmut.readthedocs.io/en/latest/).
