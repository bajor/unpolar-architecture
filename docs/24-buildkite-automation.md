---
type: Architecture View
status: Proposed
---
# 24. Buildkite: run only what a change can break

**[design choice]** Buildkite is the merge authority. A pull request (here: an
Entire trail change) runs only the steps for modules in its affected closure
([section 5.5](05-monorepo.md#55-affected-closure)), using Buildkite's native
`if_changed` attribute. Git hooks run the same `make` targets first, so most
failures never reach Buildkite ([section 20](20-enforcement.md)).

## 24.1 Pipelines

**[design choice]** Generate each pipeline for protected `modules.yaml`
`target_release` and `target_tier` and the [applicable gate cases](20-enforcement.md#203-gate-catalog).
`UNPOLAR_RELEASE` and the sealed payload must match that registry value;
`release-verify` runs REL-01 and all applicable release gates, including BUDGET-04.
Examples below show the R1 pipeline target (`steps.example.yml`,
`nightly.example.yml`, `release.example.yml`) alongside the free R2 registry
shape (`modules.example.yaml`). Earlier releases omit future steps/dependencies
rather than run empty suites. R1 measures inference and browsing, never
collection. Free builds never select collection, capture sync, export or
training steps; only eligible R2+ Premium builds do (ADR-0058, REL-01). R1
validates its bundled defaults inline via `071a`/`072a`, while `.buildkite/model-artifact.yml`
and the training framework activate in R2+.

| Buildkite pipeline | Trigger | Steps file | Scope |
|---|---|---|---|
| `unpolar` | Every push to a trail branch and to `main` | `.buildkite/pipeline.yml` then generated `.buildkite/steps.yml` | Affected closure on branches (R1-Essential gates; docs-only selects `docs` only, never device runs); everything including `PERF-09` on `main`, `perf/*` and `bump/*` ([ADR-0064](adr/0064-architecture-review-hardening.md)) |
| `unpolar-nightly` | Schedule, 02:00 UTC | `.buildkite/nightly.yml` | Everything, full mutation (`MUT-01`), formal checks (`FORM-01`), full device matrix, PERF-02 and PERF-09 |
| `unpolar-release` (parameterized by `UNPOLAR_TARGET=ios|macos`, matching P17 `unpolar-ios-delivery` / `unpolar-macos-delivery`) | Manual or release tag from `main` (never auto-uploading on every `main` merge, [ADR-0064](adr/0064-architecture-review-hardening.md)) | `.buildkite/release.yml` (run independently per target platform) | Archive, signing, Apple beta/store validation, internal TestFlight upload (`P17`), required device rows including PERF-09, 300 s sustained + 2,100 s battery runs, human block steps, and TestFlight external beta publication (`065`, [ADR-0069](adr/0069-r1-testflight-beta-and-website-invitations.md)) |
| `unpolar-model-artifact` | Manual or R2+ derivation trigger (in R1, `071a` runs `tools/repo fetch-artifact` + `MODEL-02`, and `072a` runs `decisions check` / `make check-conformance` directly in `unpolar` and `unpolar-release`; `.buildkite/model-artifact.yml` activates for R2+ new/derived model candidates) | `.buildkite/model-artifact.yml` | One model candidate: the pinned `decisions check` (MODEL-01, MODEL-04, DEC-02, DEC-01, MODEL-05, TOK-01), the measurement record of a trained model (MEAS-01), BUDGET-03, LIC-01, load increment, PERF-01 on the floor devices in this product's handler, approval block |
| `unpolar-pin-bump` | Manual or scheduled weekly (not hourly, avoiding continuous full-repo root-set rebuilds; [ADR-0064](adr/0064-architecture-review-hardening.md)) | `.buildkite/pin-bump.yml` | Stops when no DecisionKit release on the inference `main` is newer than the pin; otherwise moves the pin to the newest one on `bump/decisionkit`, whose own `unpolar` build runs everything, and merges a MINOR bump that PIN-01 accepts through `entire trail merge` once that build passes ([ADR-0052](adr/0052-engine-releases-flow-into-the-app.md)). `tools/repo bump-pin sites` checks `github.com/bajor/unpolar-site-releases` manually/weekly and opens a `POL-01` maintainer-blocked `bump/sites` change ([ADR-0068](adr/0068-sites-repository-in-r1-and-github-releases.md)) |

Drafts that pass the Buildkite schema validator (runtime behavior not
executed): [PR steps](specs/steps.example.yml), [nightly](specs/nightly.example.yml),
[release](specs/release.example.yml), [model artifact](specs/model-artifact.example.yml).
Each device step runs the `device-perf` protocol; `handler-limit-probe` is an
optional diagnostic run after major OS upgrades (not a blocking R1 prerequisite
since `33.4` verified the real `SafariWebExtensionHandler` limit in `M-2026-12-09`).

All five live in the monorepo because their steps name unpolar modules,
devices and budgets. Only generic checks come from the shared plugin. The
training repository has its own pipeline, with its Python, license, privacy and
TOOL-01 steps on the `linux-small`/`linux-medium` and `macos-26-medium` queues, its MODEL-08 pin check and a
pin-bump pipeline like this repository's (PIN-01); it
never runs this repository's device or release steps
([section 20.7](20-enforcement.md#207-the-training-repository),
[ADR-0036](adr/0036-separate-training-repository.md)). The inference repository
has its own pipeline too: its Swift checks and `ios-decision` `decisions check` on the
`macos-26-medium` queue, `macos-decision` Metal `decisions check` and DEC-01 against `basal-selfcheck` on the `device-lab` (`floor-mac`) queue, its device harness on the
`device-lab` queue under the per-device locks of 24.3, and the release step
that tags a DecisionKit release from each green merge to its `main` that
changes a shipped path, a contract raise as a MAJOR (REL-02,
[ADR-0052](adr/0052-engine-releases-flow-into-the-app.md))
([section 20.8](20-enforcement.md#208-the-inference-repository),
[ADR-0037](adr/0037-inference-repository.md)). It never runs this
repository's steps; this repository reruns its checks only through the pinned
command. The sites repository (`et/unpolar/unpolar-sites`) also runs its own
R1 pipeline (`unpolar-sites`, [specs/sites-pipeline.example.yml](specs/sites-pipeline.example.yml))
on the `linux-small` queue via Entire: TypeScript `strict` checks, `LINT-01`,
`PURE-01`, `SITE-01` `plugin.json` validation, EN+PL synthetic DOM fixtures
(`BDD-01`, `BUDGET-04`), `HYG-01` via `bajor/buildkite-pipelines#v1.6.0`,
`policy-gate`, and green-`main` `REL-02` publishing to
`github.com/bajor/unpolar-site-releases`
([section 20.9](20-enforcement.md#209-the-sites-repository),
[ADR-0068](adr/0068-sites-repository-in-r1-and-github-releases.md)).

**Release payload [design choice].** The release pipeline builds once, and
every later step uses that build:

1. The `archive` step writes `build/release/`: the signed `.xcarchive`, its
   App Store Connect / TestFlight export, a device-lab export of the same archive, the engine
   benchmark test products built from the same commit
   (`xcodebuild build-for-testing`), and `release-manifest.json` with the
   SHA-256 of every file and every bundled model artifact, plus `target_release`.
2. `tools/repo release-payload seal` uploads the payload as Buildkite
   artifacts and stores the manifest's SHA-256 in build meta-data.
3. Every later step starts with `tools/repo release-payload fetch --component <name>`
   (or `--manifest-only` when only `release-manifest.json` is needed), which
   fails unless the manifest matches that digest and every fetched component file
   matches the manifest (avoiding multi-gigabyte duplicate GGUF copies per step).
4. Release `make` targets take `PAYLOAD=build/release`, use only what it
   contains and fail instead of building.
5. Each perf result records the manifest digest, and `perf-summary` fails on a
   result with another digest or a missing required row.
6. Validation and upload send the App Store Connect / TestFlight distribution export from the same payload (`TESTFLIGHT_GROUP=internal` in `P17`, then `make release-beta-publish ... TESTFLIGHT_GROUP=external` behind `approve` in `065` for R1 per [ADR-0069](adr/0069-r1-testflight-beta-and-website-invitations.md)).

**[assumption]** The device-lab export differs from the App Store Connect / TestFlight export only
in its signature. Check this when the release pipeline (`P17`) is built. If it does
not hold, the device steps install the internal TestFlight build of the same distribution
export instead, which moves the internal upload before device validation and keeps external TestFlight beta publication (`065`) behind the approval block.

## 24.2 How selection works

```text
Legend: --> runs; [ ] Buildkite step or file.

[pipeline.yml: plan step]
   |  tools/repo affected --changed-files > .ci/changed-files.txt
   |  (all tracked files on main, on schedule, or when a root-set file changed)
   v
buildkite-agent pipeline upload --changed-files-path .ci/changed-files.txt
   |
   v
[steps.yml] each group has if_changed = its module paths + dependency paths
   |
   +--> matching groups run; others show as skipped in the build
```

- `steps.yml` is generated from `modules.yaml` by `tools/repo gen-steps` and
  committed. GEN-01 fails when it is stale. The generated file depends only on
  the registry, not on the diff, so agents and reviewers can read exactly what
  each module runs.
- Each group's `if_changed` lists its own path, the paths of every module it
  depends on, transitively, and any declared `extra_inputs` on that module in
  `modules.yaml`. This equals the reverse-dependency closure that
  `make impact` prints locally.
- Steps that test the shipped product (APL-01, SMK-01, SEC-01) select on the
  **product closure**: both `platform` modules and every module they depend
  on, transitively. The Apple app bundles the web extension, so a change under
  `platform/web-extension/` runs Safari smoke.
- Performance steps (MODEL-02, MODEL-05, PERF-01) select on the
  **perf closure**: every module with `device_perf: true` and every module
  those depend on, transitively. In the example registry that includes every
  product/perf module while `docs`, `tokens`, `website`, `consent` and
  `filter-settings` carry `device_perf: false` (their transitive dependents
  `content-filtering`, `platform-apple*`, `platform-web-extension` and `perf`
  still run when downstream contracts/settings change).
- Five steps have no `if_changed` and run on every build: `make check-fast-portable`
  (`repo-checks-portable`), `make check-repo` (`repo-trace`, where TRACE-01, TINV-01,
  CHG-01 and static BDD-01 tags read the whole repository), the two
  shared-plugin checks (`secrets`, `repo-hygiene`) and `policy-gate` (24.4).
  (`repo-checks-swift` carries `if_changed` over Swift/Apple/manifest paths so
  docs-only changes never spin up a `macos-26-medium` VM.)
- The `secure-delivery` group (inactive in R1, commented out in
  [steps.example.yml](specs/steps.example.yml#L89-L91)) runs the section 32
  stage-B gates in R2+ for the union of the product closure and the
  training-export dependency closure.
  Contract/policy/schema changes select the consumers too; GEN-01 checks labels.
- The generator writes no path list by hand; every list above comes from
  `modules.yaml` (`depends_on` closure plus any `extra_inputs`). GEN-01 also fails when a gate with stage B in
  [section 20.3](20-enforcement.md#203-gate-catalog) has no step.
- The changed-file list comes from `tools/repo affected --changed-files` (aliased as `changed-files`), the same function
  `make impact` uses, and is passed with `--changed-files-path`. Local and CI
  selection therefore use one diff computation. Buildkite's own diff
  (`git diff --merge-base`) is not relied on, which also avoids the documented
  stale-base and shallow-clone cases.
- On `main` and scheduled builds the list is every tracked file, so every step
  runs. A change to the `root` set (section 5.4) also produces the full list.
- Docs-only changes select only the `docs` module: link and format checks.

PERF-09 selects on the product/performance closure, including indirect build,
resource and dependency inputs, and runs the two required floor rows
(`floor-mobile` + `floor-mac`, ADR-0065) on `main`, nightly, release,
`perf/*` and `bump/*` branches (`docs-only` and local `pre-push` excluded,
[ADR-0064](adr/0064-architecture-review-hardening.md),
[section 29.8.1](29-device-performance.md#2981-r1-pre-publication-regression-check)).

**[verified, Buildkite documentation, 2026-11-10]** `if_changed` is applied
during `buildkite-agent pipeline upload` by default from agent 3.103; glob lists
need 3.109; `--changed-files-path` needs 3.115. It works on command, group and
trigger steps, not block steps, and a skipped step shows as skipped.
[Using if_changed](https://buildkite.com/docs/pipelines/configure/dynamic-pipelines/if-changed).
**[design choice]** Pin agents at 3.117 or later.

## 24.3 Queues and hardware

| Queue | Agents | Runs |
|---|---|---|
| `linux-small` / `linux-medium` | Buildkite hosted Linux (`Default cluster`) | Repo checks, TypeScript, portable Python (`tools/repo`), contracts (TS side), mutation for TS |
| `macos-26-medium` | Buildkite hosted macOS VM (`Default cluster`, no Metal GPU compute) | `swift test`, `xcodebuild` simulator tests, smoke journeys, Swift mutation, `ios-decision` CPU `decisions check` / host `TOK-01` via Metal-free `decisions-reference` |
| `device-lab` | One self-hosted Apple silicon Mac with **one** required mobile floor device (`floor-ipad` or `floor-iphone`, agent tag `device=floor-mobile`, [ADR-0065](adr/0065-single-mobile-floor-device.md), connected via USB cable or over the local network via paired `devicectl`) plus `floor-mac` (`device=floor-mac`); no other required device rows (section 29.5) | PERF-01, PERF-02, MODEL-05 on device and Metal `macos-decision` `decisions check` / DEC-01 `basal-selfcheck` (requiring Metal GPU compute absent from hosted VMs), unprivileged `IOPSCopyPowerSourcesInfo` + `caffeinate -dimsu` battery runs, sustained runs, handler probes ([section 29](29-device-performance.md)), BDD-01's `@device` scenarios of the affected closure (task P15), and the inference repository's harness runs, which take the same per-device locks. The agent user may run `sudo log collect --device-udid` and nothing else as root, to collect kernel termination records |
| `release` | Separate self-hosted Mac with signing access (task `017c`, gating only `P17`/`063`) | Archive, sign, validate; never runs PR code |

Device steps use `concurrency: 1` with a `concurrency_group` per physical device
so two builds never share a device. Release signing credentials exist only on
the `release` queue.

**[design choice]** The product owner supplies hardware, signing and authorized
worker access; the executor of [task 017a](r1-delivery/tasks/017a-device-lab-readiness.md)
verifies local `devicectl` and shared OS lockfile readiness on `floor-mobile` and `floor-mac`, [task 017b](r1-delivery/tasks/017b-buildkite-device-lab-workers.md) qualifies the Buildkite `device-lab` queue (`P09`+), and [task 017c](r1-delivery/tasks/017c-buildkite-release-signing-worker.md) qualifies the isolated `release` signing worker before `P17`/`063`. A missing
worker, required device, GUI session, signing route or authorized diagnostic access
blocks its consuming gate. The signing worker never executes unreviewed PR code.
Task 017a also qualifies the executor's pre-publication invocation on the lab host
as the approved agent user. Both that invocation and CI acquire one shared OS lock
per physical device via the canonical CLI wrapper `tools/device-lock acquire --device <floor-mobile|floor-mac> -- <command>` (advisory `flock`/`fcntl` lock under `/tmp/unpolar-device-locks/<device>.lock`); queue concurrency is not a substitute for local/CI exclusion.

## 24.4 Protected-path block

The `policy-gate` step runs on every build and has no `if_changed`: a second
copy of the protected patterns would drift from the checker's. Its command
compares the changed files with `tools/repo/protected-paths.yaml`
([section 20.4](20-enforcement.md#204-protected-paths)), adds tests that the
TINV-01 inventory diff reports as removed, and uploads a block step with
`allowed_teams: [maintainers]` when either list is not empty. The build stays
blocked, and therefore not passing, until a maintainer unblocks it. Agent API
tokens are not members of that team.

## 24.5 Shared and local pipeline code

| Lives in | Contents |
|---|---|
| `bajor/buildkite-pipelines` (pinned tag, for example `v1.6.0`) | Generic checks used as plugin steps: `secrets` (with cached `gitleaks` and `--staged` mode for pre-commit), `repo-hygiene` (with `--staged` mode for pre-commit; no weights, datasets or files over 5 MiB in git; `CMT-01` superseded by `LINT-01` suppression bans per [ADR-0064](adr/0064-architecture-review-hardening.md)), used by `unpolar`, `unpolar-inference`, and `unpolar-sites` |
| `unpolar/.buildkite/` | `pipeline.yml`, generated `steps.yml`, `nightly.yml`, `release.yml`, `pin-bump.yml` (`078c`, R1), and `model-artifact.yml` (R2+) |
| `unpolar-sites/.buildkite/` | `pipeline.yml` (`036a`, `036g`, R1 stage `S` checks + immutable `REL-02` publish to `github.com/bajor/unpolar-site-releases`) |
| `unpolar/tools/repo/` | `affected` (`--changed-files`), `gen-steps`, `check-pins`, `gen-sites`, `policy-gate` with `protected-paths.yaml`, `release-payload` and the check commands |

`make check-fast` runs the same shared scripts locally from a cached checkout of
the pinned tag, so HYG-01 behaves identically in hooks and CI. Add a check to
the shared repository only when a second repository needs it.
`@unpolar/sites` is fetched as an immutable HTTPS tarball from
`github.com/bajor/unpolar-site-releases` pinned in `package.json` and
`pnpm-lock.yaml` (`PIN-01`, `OSS-01`, zero `entire://` credentials in CI,
[ADR-0068](adr/0068-sites-repository-in-r1-and-github-releases.md)).
The prebuilt R1 model artifacts bundled by card `071a` are fetched at build time
through `tools/repo fetch-artifact --from-lock perf/bundled-models.lock.json`
(digest-pinned stock `pico` from Hugging Face + `pico-t` from
`github.com/bajor/unpolar-inference-releases` with `SHA-256` and `LIC-01`
verification); in R2+ (`MODEL-06`), user/project releases use the
[authenticated Ed25519 release protocol](32-secure-training-model-delivery.md#324-signed-release-and-trust).
Model weights are never committed (`HYG-01`).

## 24.6 Settings

From the shared repository's documented consumer settings, plus:

- Skip and cancel intermediate builds on branches other than `main`.
- `timeout_in_minutes` on every step; automatic retry only for a lost agent
  (`exit_status: -1`). Test failures are never retried automatically.
- No `soft_fail` on any blocking R1-Essential or release gate listed in
  section 20.3 (advisory/weekly checks in `nightly.yml` such as `STYLE-01` may
  use `soft_fail: true`).
- Upload JUnit results to Buildkite Test Engine for flaky-test detection. A
  flaky test is fixed or removed through a protected change, never auto-muted.
- `artifact_paths` keep `.xcresult` bundles, perf JSON and traces for failed
  builds. Perf steps post a candidate-versus-baseline table with
  `buildkite-agent annotate`; baselines come from the latest `main` build on
  the same device. MODEL-02 runs after the app build on the `macos-26-medium` queue.
  Retention follows the Buildkite plan; no private user data is in CI.

## 24.7 Entire integration

The `unpolar` and `unpolar-sites` pipelines connect to their Entire
repositories. Buildkite adds the `entire` checkout plugin to each job.
**[verified, provider documentation]** The
integration is in preview and reports one aggregate check per pipeline.
[Buildkite Entire integration](https://buildkite.com/docs/pipelines/source-control/entire).
Before the first product merge, record the check name from a real run, make it
required for trail merges, and confirm with `entire trail merge --dry-run --json`
that a failing, blocked or missing build prevents the merge.

[Task P01](r1-delivery/tasks/P01-monorepo-and-architecture-import.md) (which
absorbed task 006) owns this initial connection, unconditional foundation
checks and the protected-path block, including PKG-01.
Tasks 012/013 extend and qualify the same pipeline; they do not defer protection
until after earlier foundation merges. Task 001 records staged gate applicability;
the first build runs real current checks, not empty future suites.

**Acceptance:** `tools/repo` selection fixtures show that a contract-only change
runs `shared-contracts` and every module that depends on it, transitively; a
docs-only change runs only the five unconditional steps; a change under
`platform/web-extension/` runs its TypeScript checks, Safari smoke and the
host performance steps (and runs `PERF-01`/`PERF-09` on `main`, nightly, release
and `perf/*` branches); a change under `features/filter-settings/` runs the
host performance steps (and `PERF-01`/`PERF-09` on `main`, nightly, release and
`perf/*` branches); a `main` build runs everything; a protected-path change
leaves the build blocked; the same change run through `make check` locally
selects the same modules; removing a stage-B gate's step fails GEN-01.
