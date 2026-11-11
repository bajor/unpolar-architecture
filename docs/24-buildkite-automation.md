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

| Buildkite pipeline | Trigger | Steps file | Scope |
|---|---|---|---|
| `unpolar` | Every push to a trail branch and to `main` | `.buildkite/pipeline.yml` then generated `.buildkite/steps.yml` | Affected closure on branches; everything on `main` |
| `unpolar-nightly` | Schedule, 02:00 UTC | `.buildkite/nightly.yml` | Everything, full mutation, full device matrix, PERF-02 |
| `unpolar-release` | Manual | `.buildkite/release.yml` | Archive, signing, App Store validation, required device rows, battery sustained runs, ML-01, human block steps |
| `unpolar-model-artifact` | Manual, or triggered by a derivation run with the candidate URL, SHA-256 and profile | `.buildkite/model-artifact.yml` | One model candidate: MODEL-01, MODEL-04, MODEL-05, LIC-01, load increment, ML-01, PERF-01 on the floor devices, approval block |

Drafts that pass the Buildkite schema validator (runtime behavior not
executed): [PR steps](specs/steps.example.yml), [nightly](specs/nightly.example.yml),
[release](specs/release.example.yml), [model artifact](specs/model-artifact.example.yml).
Each device step runs the `device-perf` protocol; each nightly and release
device group starts with the `handler-limit-probe` idle reading, so an OS
update that changes the limit fails before benchmarks run.

All three live in the monorepo because their steps name unpolar modules,
devices and budgets. Only generic checks come from the shared plugin.

## 24.2 How selection works

```text
Legend: --> runs; [ ] Buildkite step or file.

[pipeline.yml: plan step]
   |  tools/repo changed-files > .ci/changed-files.txt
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
- Each group's `if_changed` lists its own path and the paths of every module it
  depends on, transitively. This equals the reverse-dependency closure that
  `make impact` prints locally.
- The changed-file list comes from `tools/repo changed-files`, the same function
  `make impact` uses, and is passed with `--changed-files-path`. Local and CI
  selection therefore use one diff computation. Buildkite's own diff
  (`git diff --merge-base`) is not relied on, which also avoids the documented
  stale-base and shallow-clone cases.
- On `main` and scheduled builds the list is every tracked file, so every step
  runs. A change to the `root` set (section 5.4) also produces the full list.
- Docs-only changes select only the `docs` module: link and format checks.

**[verified, Buildkite documentation, 2026-11-10]** `if_changed` is applied
during `buildkite-agent pipeline upload` by default from agent 3.103; glob lists
need 3.109; `--changed-files-path` needs 3.115. It works on command, group and
trigger steps, not block steps, and a skipped step shows as skipped.
[Using if_changed](https://buildkite.com/docs/pipelines/configure/dynamic-pipelines/if-changed).
**[design choice]** Pin agents at 3.117 or later.

Validated example: [steps.example.yml](specs/steps.example.yml) (passes the
Buildkite pipeline schema; runtime behavior is not executed).

## 24.3 Queues and hardware

| Queue | Agents | Runs |
|---|---|---|
| `linux` | Buildkite hosted Linux | Repo checks, TypeScript, Python, contracts (TS side), mutation for TS and Python |
| `macos` | Buildkite hosted macOS or a self-hosted Mac | `swift test`, `xcodebuild` simulator tests, smoke journeys, Swift mutation |
| `device-lab` | One self-hosted Apple silicon Mac with the floor iPhone, iPad and Mac (agent tag `device=floor-iphone`, `floor-ipad`, `floor-mac`); informational devices get their own tags | PERF-01, PERF-02, MODEL-05 on device, sustained runs, handler probes ([section 29](29-device-performance.md)). The agent user may run `sudo log collect --device-udid` and nothing else as root, to collect kernel termination records |
| `release` | Separate self-hosted Mac with signing access | Archive, sign, validate; never runs PR code |

Device steps use `concurrency: 1` with a `concurrency_group` per physical device
so two builds never share a device. Release signing credentials exist only on
the `release` queue.

## 24.4 Protected-path block

The `policy-gate` step has `if_changed` set to the protected paths in
[section 20.4](20-enforcement.md#204-protected-paths). Its command lists the
changed protected files and uploads a block step with `allowed_teams:
[maintainers]`. The build stays blocked, and therefore not passing, until a
maintainer unblocks it. Agent API tokens are not members of that team.

## 24.5 Shared and local pipeline code

| Lives in | Contents |
|---|---|
| `bajor/buildkite-pipelines` (pinned tag, for example `v1.4.0`) | Generic checks used as plugin steps: `secrets`, `repo-hygiene` (no weights, datasets or files over 5 MiB in git) |
| `unpolar/.buildkite/` | `pipeline.yml`, generated `steps.yml`, `nightly.yml`, `release.yml` |
| `unpolar/tools/repo/` | `changed-files`, `gen-steps`, `policy-gate` and the check commands |

`make check-fast` runs the same shared scripts locally from a cached checkout of
the pinned tag, so HYG-01 behaves identically in hooks and CI. Add a check to
the shared repository only when a second repository needs it.
The model artifact bundled in R1 is fetched at build time from a pinned location
and verified by SHA-256; it is never committed (HYG-01).

## 24.6 Settings

From the shared repository's documented consumer settings, plus:

- Skip and cancel intermediate builds on branches other than `main`.
- `timeout_in_minutes` on every step; automatic retry only for a lost agent
  (`exit_status: -1`). Test failures are never retried automatically.
- No `soft_fail` on any step listed in section 20.3. The only exception is
  informational device rows (section 29.5), which `tools/repo device-inventory`
  uploads with `soft_fail` only for devices that are connected.
- Upload JUnit results to Buildkite Test Engine for flaky-test detection. A
  flaky test is fixed or removed through a protected change, never auto-muted.
- `artifact_paths` keep `.xcresult` bundles, perf JSON and traces for failed
  builds. Perf steps post a candidate-versus-baseline table with
  `buildkite-agent annotate`; baselines come from the latest `main` build on
  the same device. MODEL-02 runs after the app build on the `macos` queue. Retention follows the Buildkite plan; no private user data is in CI.

## 24.7 Entire integration

The `unpolar` pipeline connects to the Entire repository. Buildkite adds the
`entire` checkout plugin to each job. **[verified, provider documentation]** The
integration is in preview and reports one aggregate check per pipeline.
[Buildkite Entire integration](https://buildkite.com/docs/pipelines/source-control/entire).
Before the first product merge, record the check name from a real run, make it
required for trail merges, and confirm with `entire trail merge --dry-run --json`
that a failing, blocked or missing build prevents the merge.

**Acceptance:** a contract-only change runs `shared-contracts` and its two
consumers and skips unrelated groups; a docs-only change runs only repo checks;
a `main` build runs everything; a protected-path change leaves the build blocked;
the same change run through `make check` locally selects the same modules.
