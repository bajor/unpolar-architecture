---
type: Architecture View
status: Proposed
---
# 24. Modular Buildkite verification and automation

**[design choice]** Buildkite is the primary CI/CD platform. Define reusable
pipelines, check modules, planning and evidence interfaces once in
[bajor/buildkite-pipelines](https://github.com/bajor/buildkite-pipelines).
Repositories reference an approved immutable revision and provide declarative
repository/target configuration and locally owned scenarios. They do not copy
shared job bodies, gate logic or verification scripts.

## 24.1 Existing mechanism and prepared extension

**[verified, local source and tests]** The existing repository is a Buildkite
plugin with `pipeline` and `check` selectors. Its upload helper substitutes
`__PLUGIN__` with the original plugin reference, keeping child checks at that
same revision. Existing Python ML templates and checks remain available.
The inspected base is `9d33fc2440f82af8f80afaf0e4e8bd3158e42d68`.

A separate draft adds `pipelines/verification.yml`, `checks/verification.sh` and
`lib/verification.sh`. It reuses hygiene/secrets and sends an environment-cleared
protocol 2 request from outside the candidate checkout through fixed worker paths. Candidate revision, policy digest,
build and job IDs are untrusted hints. Missing capability/identity, invalid pins
and backend failures are nonpassing. The adapter does not inspect Git, run
candidate tests, validate receipts, upload artifacts or authorize merges.

The proposed `request-and-wait` backend independently authenticates identity,
materializes a fresh private source snapshot, isolates execution and publishes
protected evidence. It is not installed. Candidate checkout status, ignored files,
Git configuration, plugin labels and queue names cannot establish trusted source
or admission. Fixture tests prove request/failure propagation only. Protected
worker binaries/parents, hooks/environment policy, job authority and collector
remain separate acceptance work. A missing queue can wait before runtime timeout;
the trusted scheduler must enforce a start deadline and deny expired/missing jobs.

Future consumer shape, intentionally requiring a real approved commit before use:

```yaml
steps:
  - label: Upload approved shared verification
    plugins:
      - https://github.com/bajor/buildkite-pipelines#APPROVED_FULL_COMMIT:
          pipeline: verification
```

The placeholder is not a pin and is not deployable configuration. Do not point
consumers at the inspected base: it does not contain the new draft. The ordinary
consumer upload is a convenience; protected admission independently checks the
actual approved pipeline/module revision and expected job inventory.

## 24.2 Reusable module contract

One approved module defines ID/version, supported platform, required capabilities,
input/output schema, worker image/tool pins, command, timeout, dependencies,
artifact kinds, applicability and failure policy. Modules cannot change requirements
or choose their own pass criteria. A profile composes module IDs; it does not copy
module implementations. [The rule matrix](20-enforcement-matrix.md) is the required
catalog. A [draft machine-readable profile](specs/verification-profile.example.json)
illustrates configuration without pretending the verifier is implemented.

| Module group | Inputs | Required output and denial behavior |
|---|---|---|
| Inventory/impact | Approved metadata, actual target/build/source graph, base/candidate | Complete affected-feature/target closure; unknown coverage expands or blocks |
| Structural | Source closure, owner registry, compiler/parser pins | Ownership/registration/dependency/purity/comment diagnostics; any violation blocks |
| Contracts/build | Schemas, released consumers, locks and compiler configuration | Compatibility pairs, generated-binding drift, warning-free builds/lint; missing target blocks |
| Behavior/properties | Independent scenario/property inventory, fixtures/generators | Nonempty expected IDs, unit/integration/generated sequence results and replay artifacts |
| Mutations/formal | Approved critical operators/properties/bounds, passing baseline | Valid-mutant classifications, relevant failures, complete proof logs; survivor/timeout is nonpassing |
| Native/device | Target/scenario/device matrix and pinned Xcode image | Real xcresult/journeys/logs and destination identities; absent required hardware blocks |
| Performance/model | Frozen baseline/evaluation policy and candidate artifacts | Physical samples/traces or model slice results with uncertainty; missing/undefined budget blocks release |
| Security/package | Source/dependency/artifact inventories and threat policy | Secret/license/supply-chain/privacy/entitlement/package checks; unauthorized data/code fails |
| Evidence/admission | Complete job plan and collected outputs | Authenticated manifest for exact revision/attempt and storage receipts; missing/fake/stale output fails |

Static and build jobs precede behavior jobs; mutation runs need a passing baseline.
Parallelize only independent modules and exclusive-resource-safe destinations.
The collector checks actual job completion, not whether uploaded YAML contains a
step name. Application test commands are untrusted workloads, never admission
or signing authority. No candidate-provided dynamic pipeline can delete a gate.

```text
Legend: --> approved control or evidence flow; [ ] trust boundary

[native host event] --> [trusted planner + approved module catalog]
                              |
                       frozen source/base + job plan
                              v
                  [isolated untrusted execution workers]
                              |
                         raw observations
                              v
                [independent collector + manifest validator]
                              |
                 exact-attempt result + human review
                              v
                    [protected host merge decision]
```

```mermaid
flowchart TB
  E[Native host event] --> P[Trusted planner and module catalog]
  P --> W[Isolated execution workers]
  W --> C[Independent collector]
  C --> A[Manifest validation and host admission]
  H[Human review] --> A
```

## 24.3 Protected verification architecture

1. A trusted coordinator authenticates host/repository identity and resolves full
   candidate and current base SHAs. It checks out immutable source and freezes
   a plan from approved policy, independent requirements and detected targets.
2. Keep verifier binaries/modules, policy, required scenario/property inventory,
   parser versions, baseline selection and exceptions outside candidate authority.
   Implementation credentials cannot promote those artifacts or modify host gates.
   A policy change is a separate reviewed promotion before it governs product work.
3. Run candidate builds/tests in fresh isolated processes/VMs with no signing,
   promotion or privileged check-writing secrets. Candidate code can execute, so
   queue labels alone are not a security boundary. Separate hosts/clusters and
   credential scopes where required; enforce filesystem and network restrictions.
4. Trusted drivers run independent tests/observations and validate expected IDs.
   Candidate-created JUnit, JSON or screenshots alone are not proof of execution.
   Observe actual process/binary/device state across the declared trust boundary.
5. Collect outputs with run/attempt/nonce, verify source/binary identity and seal
   evidence outside candidate-writable storage. Do not sign arbitrary candidate
   reports. Unknown/empty/missing/skipped/canceled mandatory outcomes block.
6. The final aggregator requires the exact planned job set and accepted attempt.
   It checks signatures/digests/storage receipts, privacy/retention and approved
   applicability exceptions. Wrong SHA/base, replayed artifacts or a newer failed
   attempt cannot inherit yesterday's passing result.
7. Host admission requires current-head/current-base evidence, independent review
   and no blocking findings. Prove atomic freshness and non-bypass behavior on the
   actual forge; `--dry-run` alone does not eliminate a check-to-merge race.

**[verified]** Buildkite signed pipelines support self-hosted agents and do not
coexist with pipeline templates. Signatures protect step definitions rather than
all script contents or worker environment. Therefore choose signed approved module
uploads on self-hosted verification workers, not simultaneous pipeline templates.
Other hosted test jobs can contribute evidence but cannot assume that signing
feature. [Signed pipelines](https://buildkite.com/docs/agent/self-hosted/security/signed-pipelines),
[external controls](https://buildkite.com/docs/platform/security/enforcing-security-controls).

## 24.4 Native Entire integration and hostile green states

**[verified, provider documentation]** Native Entire/Buildkite CI is in preview.
The provider emits one aggregate check per pipeline, not proof for each child job.
It may inject an unversioned Entire checkout plugin; signed definitions need an
explicit approved plugin pin. Preinstall official Entire CLI/git helper on macOS;
do not assume the plugin's Linux installer provisions Mac tools.
[Buildkite Entire integration](https://buildkite.com/docs/pipelines/source-control/entire).

The same guide documents blocked/passing and canceled-rebuild cases that can leave
misleading native check states. Require the trusted final job/evidence inventory,
not only the displayed aggregate green. The Entire and Buildkite guides differ on
check selector spelling and missing-result defaults; capture the selector from a
controlled real run, configure explicit required checks, then test absence,
pre-integration commits, pending, failed, canceled and wrong-SHA results.
[Entire check guide](https://docs.entire.com/guides/ci/checks).

Use scoped worker checkout credentials and `ENTIRE_GIT_NO_LOGIN_FALLBACK=true`.
No personal login, automatic auth repair, unpinned checkout injection, `--force`
merge or candidate access to required-check administration. If the provider cannot
enforce exact-revision admission, product work remains blocked until an approved
host-side control closes that gap. Do not invent a supported host API or claim
this draft provisioned the necessary control.

## 24.5 Automations and ownership

All schedules below are **[design choice]** UTC defaults, not configured builds.
The infrastructure owner approves cost/concurrency, identities and notification
routes before activation. Bots propose changes/findings; they do not self-merge.

| Event/profile | Automation | Required acceptance and failure action |
|---|---|---|
| PR open/update and base movement | Trusted impact planner selects mandatory structural/build/behavior/property/mutation/formal/native modules; invalidates changed inputs | All affected checks on current revision; missing impact/selector blocks |
| Application-code PR | Explicit pstack-based maintenance proposes local feature map/verification changes, then reruns against the resulting revision | Independent requirements cannot be weakened; blocked maintenance leaves stale marker and blocks affected feature |
| Shared-skill/catalog release | Updater verifies provenance/integrity, opens per-repo pinned update PRs and runs discovery/canaries | Incompatible metadata/tool capability reported; no direct fleet rewrite |
| Shared pipeline/module release | Render/test supported profiles, run negative fixtures, propose per-repo immutable pin updates | Preserve child module pin; changed required-gate scope needs independent promotion |
| Repository creation/target change | Bootstrap plus metadata/actual-target audit chooses Apple/non-Apple profile and enrolls required checks | No executable feature admission until skills/map/tooling/CI and denial tests pass |
| Daily 01:00 UTC | Fleet inventory checks pins, drift, AGENTS/skill discovery, actual platforms and CI configuration | Missing visibility is incomplete audit, never fleet green; open actionable findings/update PRs |
| Daily 02:00 UTC | Full map/property/contract/security checks and extended simulator/device compatibility | Missing mandatory rows and stale requirements block relevant release; preserve failure artifacts |
| Sunday 04:00 UTC | Full mutation/formal regression and controlled physical performance baselines/candidate comparisons | Never auto-promote noisy baseline, weaken properties or exclude survivors |
| Release request | Exact Release archive, signing/entitlements/package, physical matrix/performance/model gates and rollback drill | Separate authorization for publication; PR green alone cannot release |
| Repeated defect | Correction workflow maps cause to prevention/check/property/mutant and demonstrates rejection | Prose-only correction does not close the defect class |

Use idempotency keys for repository/SHA/profile/policy/attempt. Replayed events
cannot duplicate update PRs or reuse stale evidence. Bound infrastructure retries;
retry agent loss separately from deterministic failures. Cancel superseded PR runs,
but maintain nonpassing admission until the replacement completes. Record rerun
reasons and flaky tests; retries cannot erase a meaningful failure silently.

## 24.6 macOS worker contract

Pin immutable worker image, Xcode build/SDK, simulator runtimes, tool licenses,
architecture and effective DEVELOPER_DIR. Preflight destinations/physical pairing,
GUI session for Mac UI tests, disk and available Instruments templates. Use one
run-owned simulator/DerivedData/result path and serialize exclusive devices.
Do not rely on a previously booted simulator or a developer's signed-in session.

Separate unsigned PR verification from privileged release/signing workers. Short-
lived signing access and temporary keychains require approved scope; never expose
those secrets to untrusted PR scripts. Synthetic accounts/fixtures isolate CloudKit,
Safari permissions/profiles and network conditions. Control background workload,
power/thermal state and concurrency for profiling; archive symbols with traces.
Cleanup affects only run-owned simulators/processes/files/keychains. Collect before
cleanup; failed cleanup quarantines the worker rather than contaminates the next run.

## 24.7 Evidence and retention

The manifest binds repository ID, full source/base/tree/binary revisions,
requirements/contracts/maps/tests/generator/skill/pipeline/verifier/policy digests,
Buildkite build/job/attempt, collector nonce, actual scenario IDs, commands/exits,
seeds/bounds/sample method, worker/tool/device/OS/configuration, artifacts and their
hashes, collector identity/signature, privacy class and retention expiry.
Detailed result parsing must reject empty tests, traces, proof exploration or
model slices. Preserve failing raw outputs and counterexamples too.

**[design choice]** Keep private ordinary PR evidence 30 days and accepted
release/policy/gate-denial evidence at least one year; redact secrets/user data and
honor deletion/privacy constraints. Use approved private object storage when the
Buildkite plan cannot meet this policy. Retention is an infrastructure/storage
cost decision and remains unprovisioned. Public Trail links expose only an approved
summary and access-controlled evidence reference, not raw private logs.

**Acceptance:** each applicable module has a passing baseline and meaningful
failing mutation/violation; removed jobs, no-op scripts, altered checker+policy,
empty tests, old results, changed expectations, wrong SHA/base, canceled attempts,
missing devices and forged receipts all deny admission. Existing draft dispatcher
checks are only one prerequisite; no operational protected pipeline is claimed.
