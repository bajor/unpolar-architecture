# 17. Entire.com Architecture

This section separates **verified Entire capabilities** (checked against the
installed CLI, `Entire CLI 0.12.3-nightly`, and `entire agent-help`) from
**suggested conventions**. Verify commands against the installed `entire
agent-help <command>` before running; do not invent flags. Official sources:
https://entire.com · https://docs.entire.com · https://github.com/entireio/cli

## 17.1 Git hosting strategy — recommendation: Entire-native, one project

Options compared:

| Option | Verdict | Notes |
|---|---|---|
| **Entire-native repos, one project** | **chosen** | all repos under the `unpolar` project; cross-repo Trails, project-wide search/Graph, and shared review come for free; single canonical origin |
| GitHub as source of truth + Entire mirror | viable later | adds a second canonical location to keep in sync; use only if GitHub reach is required for contributors |
| Mixed | avoid | duplicated/unclear ownership of the canonical repo |

**[verified]** Projects own repositories (`entire project create`, `entire repo
create --project ...`); this project `unpolar` and the repo
`unpolar-architecture` were created this way. Trails are **project-scoped**
and a project trail **spans repositories, each change being a branch in one repo**
(`entire agent-help trail`). `entire repo mirror` manages cross-cluster mirrors.

**Monorepo-like awareness without a monorepo (user requirement):** keep all repos
in the one `unpolar` project and lean on project-scoped Entire features —
**cross-repo Trails**, **`entire search` / checkpoint search across the project**,
and shared **review profiles** — so an agent working in one repo can discover
contracts, prior decisions, and context from siblings. Technically N repos;
operationally one project view.

## 17.2 Session capture and checkpoint privacy

**Critical constraint:** source repos are **public**, but agent transcripts may
contain private prompts, local paths, debugging output, and sensitive data. Public
code does **not** imply public transcripts.

**[verified] controls (from `entire configure` / `entire enable`):**
- `--checkpoint-remote <provider:owner/repo>` — store checkpoints in a **separate**
  repo (e.g. a **private** `unpolar-checkpoints`), not in the public source
  repo.
- `--checkpoint-push-policy manual` — checkpoints stay local until an explicit
  `entire checkpoint push`; nothing auto-uploads on `git push`.
- `--skip-push-sessions` — do not auto-push session logs on `git push`.
- `--telemetry=false` — opt out of anonymous analytics.
- `.entire/settings.local.json` (via `--local`) — developer/machine-local settings,
  git-ignored; `.entire/settings.json` — shared, committed policy.
- `entire agent add <claude-code|codex|opencode|pi|...>` — install capture hooks
  per agent.

**Recommended policy (per repo):**

| Setting | Value | Why |
|---|---|---|
| Capture | **enabled** | keep Trail/checkpoint traceability |
| Checkpoint remote | **private** `unpolar-checkpoints` | transcripts never land in public source repos |
| Push policy | **manual** | nothing leaves the machine until a deliberate push |
| Session push | **skipped** on git push | avoid accidental upload |
| Telemetry | **off** | privacy default |
| Machine-specific config | `.entire/settings.local.json` | never committed |

Redaction is a **backstop, not the control** (brief §17): the private remote +
manual push is the control. Review a checkpoint before pushing it.

## 17.3 Per-repository Entire configuration

| Repo | Capture | Checkpoint remote | Push policy | Agents |
|---|---|---|---|---|
| unpolar | on | private shared | manual | all four as needed |
| unpolar-contracts | on | private shared | manual | all four |
| unpolar-plugins | on | private shared | manual | all four |
| unpolar-training | on | private shared | manual | all four + ML review |
| unpolar-architecture | on | private shared | manual | all four |

All V1 repos share one private checkpoint repo so cross-repo work stays correlated
while remaining private. `unpolar-cloud` (future) inherits the same policy
when created.

## 17.4 Cross-repository Trail workflow

A contract change can touch `unpolar-contracts` plus the app, plugins, and
training repos. One **project Trail** groups the intent; each affected repo gets its
own **change** (a branch). This keeps repositories independently reviewable and
releasable while the work is one logical item (docs/15 §15.3).

```text
  Project Trail "Taxonomy v2: split fearmongering" (in project unpolar)
     |-- change: unpolar-contracts/<n>   (branch)  <- merge first
     |-- change: unpolar/<n>             (branch)
     |-- change: unpolar-plugins/<n>     (branch)  (only if UI labels change)
     |-- change: unpolar-training/<n>    (branch)
  Each change: own review + tests + release; contracts merges before consumers.
```

```mermaid
flowchart TB
  TR[Project Trail\nspans repos] --> c1[change contracts/n]
  TR --> c2[change unpolar/n]
  TR --> c3[change plugins/n]
  TR --> c4[change training/n]
  c1 --> m[(merge contracts first)]
  m --> c2 & c3 & c4
```

**[verified]** selectors: a project trail is `<P>`; a change is `<repo>/<n>`; map a
pasted URL to a selector per `entire agent-help trail` (do not pass a URL to a
command). Use `entire trail create` to publish a branch and create/extend a trail;
`entire trail show` prints the URL.

## 17.5 Review agents and merge gates

**[verified]** `entire review` runs several reviewer agents in parallel and a judge
consolidates the verdict; profiles are saved (`--configure --set-agents
--set-judge --set-output local|trail`). Keep a **small** set (brief: avoid
redundant agents).

Recommended minimal review set:

| Agent | Applies to | Inspects | Serious finding | Blocks merge? |
|---|---|---|---|---|
| **Architecture boundary** | all repos | ownership-boundary violations, cross-repo leakage, policy↔DOM↔model coupling | a module reaches outside its boundary or imports a sibling's internals | yes |
| **Contract compatibility** | contracts + consumers | SemVer correctness, silent breaking changes, taxonomy-version impact | an undeclared breaking change | yes |
| **Security & privacy** | all repos | trust-boundary weakening, data exfiltration, artifact supply-chain, secrets | user data path to us without opt-in; unvalidated artifact activation | yes |
| **ML review** | training only | data leakage, license misuse, calibration, overclaimed metrics | restricted data in a shipped model; invented numbers | yes |
| **General + complexity** | all repos | correctness, tests, unnecessary complexity / cognitive debt | untested behavior claimed done; speculative abstraction | no (advisory) |

Keep **test-quality** inside the general agent rather than a separate agent (avoid
redundancy). Do not treat Entire review scores as proof of correctness: contract
compatibility and policy behavior need **deterministic tests**; boundary,
complexity, and ML-claims review benefit from **LLM-assisted** review.

### Merge gates (small and meaningful)

1. Repo's **deterministic checks pass** (build, tests, contract-compatibility
   tests). 2. **Boundary** and **contract-compatibility** review: no blocking
   finding. 3. **Security/privacy** review: no blocking finding. 4. For training:
   **ML review** passes. 5. Findings addressed or explicitly justified on the
   Trail.

### Ready-to-copy review prompts

- **Architecture boundary:** "Review only for ownership-boundary and coupling
  violations per docs/04-07 and the repo's AGENTS.md. Flag any module reaching
  outside its boundary, any import of a sibling repo's internals, and any coupling
  between the policy engine, the DOM/plugins, and the model. Report file:line and
  the violated invariant. Do not comment on style."
- **Contract compatibility:** "Review only contract changes against SemVer and the
  compatibility rules in docs/07. Flag undeclared breaking changes, missing major
  bumps, and taxonomy-version impacts on shipped models. State whether each change
  is additive (minor) or breaking (major) and what consumers must do."
- **Security & privacy:** "Review only for privacy/trust-boundary and supply-chain
  risk per docs/03 and docs/13. Flag any path that sends user data off-device
  without explicit opt-in, any CloudKit/Premium coupling, any unvalidated model
  activation, and any secret in code or transcript. Severity + remediation only."
- **ML review:** "Review only the training change per docs/08 and docs/14. Flag
  restricted-license data entering a redistributed model, train/test leakage,
  missing calibration, and any invented or unsupported metric. Require
  dataset→model traceability."

## 17.6 Reusable Entire instructions for future agents

Before starting work in any repo, an agent should:
1. Run `entire status --json` and `entire agent-help` to confirm integration and
   current commands (do not assume flags).
2. Find prior context: `entire search "<task>" --json --compact` and
   `entire checkpoint list` / `entire checkpoint explain <id> --no-pager`.
3. Understand prior decisions: read this repo's docs/ADRs and relevant sibling
   contracts (project-wide search).
4. Work within one coherent Trail; keep changes small and traceable.
5. Preserve review traceability; inspect findings with `entire trail finding`
   (read `entire agent-help trail finding` first); address or justify each.
6. Before completion, report remaining risks on the Trail.

Do not run setup commands as part of an architecture task; verify exact commands
against the installed `entire agent-help` at the time of use.
