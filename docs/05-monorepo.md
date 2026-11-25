---
type: Architecture View
status: Proposed
---
# 5. Repositories and the product monorepo

**[design choice]** All product code lives in one monorepo, `et/unpolar/unpolar`,
except the training framework, which is its own repository pinned to the
product repository's model import contract
([ADR-0036](adr/0036-separate-training-repository.md)). One module registry
describes every module of the monorepo and its dependencies. Git hooks,
Buildkite and agents all read that registry, so "what does this change break?"
has one answer everywhere. Decision record: [ADR-0019](adr/0019-product-monorepo.md).

## 5.1 Repository set

| Repository | Host | Purpose | Agent instructions |
|---|---|---|---|
| `unpolar` | Entire, `et/unpolar/unpolar` | Product: Apple app, Safari extension, site plugins, contracts, the model import contract, perf harness, repo tooling, app-specific skills and pipelines. No training code | [root template](../agents/unpolar/AGENTS.md) plus nested templates |
| `unpolar-training` | Entire, `et/unpolar/unpolar-training` | The open-source training framework, `local-training`: `scrub`, `cluster`, `train`, `derive`, `check`, `package`, their fixtures, guide and pipelines. Pins `unpolar` in `model-import.lock.json` and runs its checks (MODEL-08, TOOL-01). Produces the R1 iOS default and, from R3, personal models ([ADR-0036](adr/0036-separate-training-repository.md)) | [template](../agents/unpolar-training/AGENTS.md) |
| `unpolar-architecture` | Entire, `et/unpolar/unpolar-architecture` | This repository. Architecture under review. Moves to `unpolar/docs/architecture/` in bootstrap PR [1/8], then is archived read-only | [AGENTS.md](../AGENTS.md) |
| `unpolar-premium` | Entire, `et/unpolar/unpolar-premium`, private | All Premium code, closed: the service (ingest, orchestration, managed compute, delivery, billing) and the in-app Premium Swift package, which plugs in through the public provider contracts. Assembles the Premium App Store build from a public release tag. Runs the public training and derivation pipeline pinned by tag ([ADR-0027](adr/0027-free-app-closed-premium-service.md)). Not created until Premium is built | Its own AGENTS.md |
| `skills` | GitHub, `github.com/bajor/skills` | Source of truth for generic skills. Copied into `unpolar` with a lock file | Its own repository policy |
| `buildkite-pipelines` | GitHub, `github.com/bajor/buildkite-pipelines` | Generic Buildkite plugin checks (secrets, repository hygiene). Pinned by tag | Its own repository policy |

The two shared repositories stay on GitHub because Buildkite agents fetch plugins
with plain `git clone`, and Entire requires authentication even for public
repositories (stated in the `buildkite-pipelines` README). The skills
distribution rules are in [section 21](21-skills.md).

Why the architecture moves into the monorepo: requirement IDs in
[section 2](02-product-business-architecture.md) are checked against tests by the
traceability gate (TRACE-01 in [section 20](20-enforcement.md)). The check is a
local file read when both live in one tree. Across repositories it needs a pinned
cross-repository fetch and can silently test against an old requirement set.
`unpolar-training` is the one repository that pays that cost, and it pays it
explicitly: its protected `model-import.lock.json` names the product commit
whose REQ table and contract it was checked against, and MODEL-08 fails a
missing, stale or edited pin ([ADR-0036](adr/0036-separate-training-repository.md)).

## 5.2 Why one repository

| Concern | Multi-repository | Monorepo (selected) |
|---|---|---|
| Contract change touching Swift and TypeScript | Two PRs, non-atomic, mixed-version window | One PR, both sides tested together |
| "What does this break?" | Needs a cross-repository graph and pins | One registry, one command |
| Agent context | Agent must know which repository owns what | One root AGENTS.md, nested rules by path |
| CI cost | Each repository runs only its own checks | Must select affected modules (section 5.5) |

The monorepo cost is CI selection. Sections 5.5 and [24](24-buildkite-automation.md)
solve it with the registry and Buildkite `if_changed`.

The training framework sits outside this table, row by row. **Contract change:**
none of its own crosses Swift and TypeScript, and no module of either
repository imports the other at run time. **"What does this break?":** it
crosses the pin, because `check` and `scrub` build the app's own checker and
redactor from the product commit its lock names, so a contract change here is
answered on that repository's next build (MODEL-08), not by a registry query.
**Agent context:** it gets its own root instructions,
[agents/unpolar-training/AGENTS.md](../agents/unpolar-training/AGENTS.md),
instead of a nested template, which is why the path-scoped rules no longer have
to cover Python training inside the app's tree. **CI cost:** its build is its
own and selects nothing here
([section 20.7](20-enforcement.md#207-the-training-repository), ADR-0036).

## 5.3 Layout

```text
Legend: / is a directory; text after a name is its purpose.

unpolar/
  AGENTS.md  CLAUDE.md           agent entry (CLAUDE.md imports AGENTS.md)
  Makefile                       the only supported entry points
  modules.yaml                   module registry (section 5.4)
  Package.swift                  SwiftPM targets for every Swift module
  package.json  pnpm-workspace.yaml   TypeScript workspace
  pyproject.toml  uv.lock        Python workspace (tooling deps only)
  skills.lock.json               pinned copies of generic skills
  docs/architecture/             this repository's content after PR [1/8]
  features/<id>/
    swift/{Domain,Application,Adapters,UI,Composition,Tests}
    ts/{src,test}                only when the feature has browser code
    sites/<site>/                content-filtering only: one bundled plugin each
    fixtures/
  platform/apple/                Xcode project: app and Safari extension
  platform/web-extension/        manifest, background, content and popup entries
  shared/contracts/              message schemas, golden fixtures, site catalog,
                                 site-document schema, model import contract
  perf/                          device benchmarks, fixture pages, budgets
  tools/repo/                    Python CLI; YAML boundary exception below
  .agents/skills/                vendored generic skills and local skills
  .buildkite/                    pipeline.yml, steps.yml (generated), others
  .githooks/                     pre-commit, pre-push
```

**[design choice]** Repository tooling uses the Python standard library except
for one approved, pinned maintained YAML parser at the configuration boundary.
Task 005 selects the parser and minimum foundation runtime pins; task 006 qualifies
them before its first policy-gated merge. Do not write a partial YAML parser.
Task 007 extends the same bootstrap to Apple/browser tools, not a second parser.

SwiftPM requires target sources inside the package root, so `Package.swift` sits
at the repository root and points each target at its feature directory.
`platform/*` contain composition only: they wire each feature's `Composition`
entry point to the others and hold no decisions. Domain decisions are written once, in
Swift. TypeScript is a thin adapter for DOM extraction, presentation and
messaging (section 5.6).

## 5.4 Module registry

`modules.yaml` is the single source for ownership and dependencies. Example:
[modules.example.yaml](specs/modules.example.yaml).

**[design choice]** The example is the full R3 target, not the R1 bootstrap input.
Root `target_release` is the protected current milestone (R1 or R3; R2 is retired,
[ADR-0034](adr/0034-inference-ships-in-r1.md)). The live
registry lists only implemented requirement portions and real imports: R1 has no
device-sync dependency and no training module at all
([ADR-0036](adr/0036-separate-training-repository.md)), and its
`model-management` edge appears
only when inference ships ([ADR-0034](adr/0034-inference-ships-in-r1.md)); add
those edges only
when their capability ships. `release` means the module's first functionality,
not completion of every capability. REL-01 and TRACE-01 enforce this staging.

| Field | Meaning | Rule |
|---|---|---|
| `id` | Stable module name | Lowercase kebab case; never reused |
| `path` | Owned directory | Exactly one module owns each tracked file |
| `kind` | `feature`, `platform`, `shared`, `perf`, `tool`, `docs` | Kind decides allowed edges (section 5.6) |
| `languages` | Subset of `swift`, `typescript`, `python` | Decides which tasks run. Modules cannot pick their own gates |
| `depends_on` | Module IDs this module imports | Must equal real imports (DEP-01) |
| `requirements` | REQ IDs this module implements | Each needs at least one tagged test (TRACE-01) |
| `release` | `R1` or `R3` | Unreleased modules may exist only as empty skeletons; `R2` is retired and no module may declare it (ADR-0034) |
| `device_perf` | `true` when changes can affect on-device cost | Adds device benchmark steps (section 29) |
| `sites` | Bundled site plugins, only on `content-filtering`: `id`, `name`, `matches`, `reads`, `release`; each plugin's directory is `sites/<id>` inside the module. Imported sites are not registry entries ([ADR-0035](adr/0035-imported-site-plugins.md)) | Generates the site catalog and the manifest's content-script entries (GEN-01); protected (section 20.4); no `<all_urls>` (SITE-01); [section 6](06-plugin-architecture.md#site-plugins) |

Files outside every module path belong to the `root` set: `Makefile`,
`modules.yaml`, lock files, lint and compiler configuration, `tools/repo/**`,
`.buildkite/**`, `.githooks/**`. Two files inside `perf/` are also in the `root`
set, `perf/budgets.yaml` and `perf/memory-ledger.yaml`, because gates and runtime
code in several modules read them. A change to the `root` set selects every module.

## 5.5 Affected closure

`tools/repo affected` computes what a change can break. Steps:

1. Changed files: `git diff --name-only --merge-base origin/main` plus staged
   and unstaged files for local runs. CI writes the same list to a file and
   passes it to Buildkite with `--changed-files-path` (section 24).
2. Map each file to its owning module by longest path prefix. A file owned by no
   module and not in the `root` set fails OWN-01.
3. If any file is in the `root` set, select all modules and stop.
4. Add every module that depends on a selected module, transitively.
5. Emit the tasks for the selected modules' languages plus the always-run
   repository checks.

Example, using the [example registry](specs/modules.example.yaml): a change to
`features/filter-settings/` selects `filter-settings`, then `content-filtering`
(it depends on `filter-settings`), then `platform-apple`, `platform-web-extension`
and `perf` (they depend on `content-filtering`). A change to
`features/consent/` selects `consent`, then `filter-settings` and everything
above it. A change under `shared/contracts/model-import/` selects
`model-management` here and nothing in the training repository: that repository
sees it on its own next build, through the pin, and MODEL-08 is what fails
there if the pin no longer matches (section 5.2).

Agent commands, all defined in the `Makefile`:

| Command | Purpose |
|---|---|
| `make impact` | Print affected modules, the dependency path that selected each one, and the tasks that will run |
| `make check` | Run the pre-push task set for the affected closure: `make check-repo` (TRACE-01, TINV-01) and `make module-check` for each affected module and language (TYPE-01, TEST-01, PROP-01, CON-01 and the module's gate tests). Buildkite runs the same targets as separate steps, plus simulator, device, mutation and formal-model steps |
| `make check-fast` | Run the pre-commit set (seconds): ownership, graph, format, lint, comments |
| `make check-all` | Run every module's tasks, as on `main`. On a Mac this includes the Apple-only tasks; on Linux it runs the portable set and prints the tasks it left out |
| `make check-all-portable` | Run only the tasks that need no Apple framework: the Linux nightly run |

## 5.6 Allowed dependencies

Each feature has five layers: `Domain`, `Application`, `Adapters`, `UI` and
`Composition`. In Swift each layer is its own SwiftPM target, so the compiler
rejects a wrong import. TypeScript and Python use directories of the same names
under `src`, and DEP-01 checks them.

```text
Legend: --> allowed import; anything not drawn is forbidden.
        "dep Domain" is the Domain of a feature named in `depends_on`.

[platform/apple]  [platform/web-extension]  [perf]
        |                  |                   |
        +------------------+-------------------+
                           v
        [features/<id> Composition]   (only entry point from outside)
                           |
                           v
 [Adapters, UI] --> [Application] --> [Domain] --> [shared/contracts]
        |                 |              |
        +-----------------+--------------+--> [dep Domain]
```

| Importer | May import |
|---|---|
| `Domain` | `shared/*` and dep Domain |
| `Application` | Its own `Domain`, dep Domain and `shared/*` |
| `Adapters`, `UI` | `Application`, `Domain`, dep Domain, `shared/*`, platform frameworks |
| `Composition` | Its own feature's layers only |
| `platform/*`, `perf` | Each feature's `Composition` and `shared/*` |
| Anything | Never `platform/*` or `perf` |

- A feature never imports another feature's `Application`, `Adapters`, `UI`
  or `Composition`. It imports another feature's `Domain` only when
  `depends_on` names it, and only types and pure functions, so PURE-01 still
  holds.
- A feature defines the ports it needs. The provider that satisfies a port from
  another feature is wired in `platform/*` through the providing feature's
  `Composition`.
- No training code or training dependency exists in this repository
  ([ADR-0036](adr/0036-separate-training-repository.md)). DEP-01 and the
  package step still fail any training dependency reaching a signed app.
- `Domain` and `Application` have no platform frameworks, IO, clocks or
  randomness (PURE-01). The feature graph is acyclic.

DEP-01 compares declared edges with real imports: SwiftPM target dependencies
from `swift package describe --type json`, TypeScript imports resolved by the
compiler, Python imports resolved from the AST. An import the tool cannot
resolve fails the gate. It is not treated as "no edge".

**Acceptance:** `make impact` on a contract-only change lists both language
consumers; an undeclared cross-feature import, an unowned file and a dependency
cycle each fail `make check-fast` and the Buildkite `repo-checks` step.
