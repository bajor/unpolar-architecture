# AGENTS.md: unpolar

unpolar is a privacy-preserving Safari extension and Apple app that lets each
user filter content they find polarizing. Requirements: `docs/architecture/02-product-business-architecture.md`.
The user writes the filters (a question, the answers that hide an item and a
threshold); only basal decision models run, on the device, asked at run time;
filtered content is always revealable.
Release scope is `docs/architecture/25-roadmap.md` section 25.4. Until the
owner's talk in June 2027, R1 is inference only: it filters with local
inference and the prebuilt defaults (ADR-0034, ADR-0055). Collection,
imported sites, model import, export and training are R2, the release
after the talk; never build them, nor run a `Deferred` or `Withdrawn` card.
R1 has no iCloud sync, and no setting syncs in any release; from R2 iCloud
carries only Premium collected data (ADR-0063). Respect
protected `modules.yaml` `target_release` and
REL-01; never import later-release modules to implement an earlier milestone.

## Before you change anything

1. Run `make impact`. It lists the modules your change affects and why.
2. Read the nested AGENTS.md of every directory you will edit.
3. Find the owning module in `modules.yaml`. New code goes inside that module's
   path. If no module fits, stop and ask; do not create shared folders.

## While you work

- Domain and Application targets are pure: immutable values in, new values and
  effect descriptions out. No clocks, randomness, IO, singletons or platform
  frameworks there. Effects run only in Adapters.
- Only basal models run (REQ-BASAL-MODELS): stock pico on Mac and its derived
  model on iPhone and iPad. Never add a non-basal model, a category head or a
  question baked into weights; every question comes from the user's filters at
  run time through the pinned DecisionKit engine (REQ-RUNTIME-PROMPTS, DEC-02).
- Only the Mac model is trained, and not before R2. The iPhone and iPad model
  is derived from it by `decisions derive` in `et/unpolar/unpolar-inference`
  (ADR-0055); never add a separate iOS training path and never add training
  code to this repository (ADR-0036).
- A release may carry a measurement record for a model the training pipeline
  trained (architecture section 8.9, ADR-0047). Show it, and show a model
  without one as not measured. A record may hold a comparison with earlier
  releases (ADR-0048): show its labels and its previous and best marks as
  the record states them, and keep model lists ordered by date. Never
  accept, refuse, activate, preselect, hide or remove a model because of a
  record's values, a label, a mark or a record's absence (MEAS-02,
  REQ-USER-MODELS, REQ-MODEL-COMPARISON).
- The decision engine and the model import contract come from
  `et/unpolar/unpolar-inference`, pinned by tag in `Package.resolved`
  (ADR-0037). Never add llama.cpp, a format-2 rule or a copy of the contract
  here. The pin moves only in its own change: `unpolar-pin-bump` moves it to
  each newer release, merges a MINOR one when every gate passes and leaves a
  MAJOR one to a maintainer (PIN-01, ADR-0052). Never move it in a feature
  change or weaken a gate so that a bump passes. Each move reruns the pinned
  `decisions check` on the bundled defaults (MODEL-08).
- Filters belong to the user (REQ-USER-FILTERS). Never preset, enable or edit a
  filter for the user, and compare a probability with a threshold only in
  `FilterGate.covers` (FILTER-01).
- Captured text is stored, synced, exported and logged only as `RedactedText`
  (section 31.2, PRIV-01). Never add a field, log line or diagnostic that
  carries raw page text, author names, handles or profile links, and never
  send user data to the developer (REQ-NO-COLLECTION).
- Treat captures, filters, trained and suggested filter lists, snapshots,
  personal models and the model choice as political-opinion data (section 31.1): protection `complete`,
  excluded from backups, no printable description, and no export or upload
  without a confirmation each time (PRIV-03).
- Keep collection retention off by default. Only the user's confirmed policy
  authorizes expiry; use `feedback-collection`'s existing erasure path and
  `docs/architecture/09-data-architecture.md` section "Retention policy" (VIEW-01).
- A change to what unpolar reads, stores, syncs or sends updates the Privacy
  Policy, the privacy label answers and, if needed, the consent screens in the
  same change (section 31.6, LEGAL-01). Never add a second agreement: a new
  data use goes into the one agreement, whose new version is shown again.
- Local filtering stays free (FREE-01). All collection and fine-tuning product
  features belong to Premium in R2 or later (REQ-PREMIUM-DATA-TRAINING,
  ADR-0058): no collection prompt, minus/undo, OK-sample pool, capture store,
  export or training workflow in the free host. The closed package owns them;
  never make the public repository depend on it (OSS-01). Users' own
  basal-derived models that meet the decision contract must keep importing and
  running (REQ-USER-MODELS).
- Domain decisions are written once, in Swift. TypeScript extracts page text,
  applies presentation commands and relays messages. It does not decide.
- Site plugins come from `et/unpolar/unpolar-sites`, pinned in
  `pnpm-lock.yaml` (ADR-0038); this repository bundles one only through a
  `sites` entry in `modules.yaml`, and writes no plugin code. The host here
  keeps every plugin inert until the background says its site is on, and
  turning a site off reveals what it dimmed (SITE-01).
  Never add `<all_urls>`, a host outside the site catalog or a second list of
  sites. A new plugin that reads only item text needs no Privacy Policy
  change; reading anything else is a change to what unpolar reads (31.6).
- Use domain types and enums so invalid states cannot be constructed.
- Write no comments of any kind, including TODO and lint or type suppressions.
  Explain intent with names, types, tests and Markdown in `docs/`.
- Tag every test that covers a requirement with its REQ ID.
- Do not add dependencies, change lock files, lint or compiler settings,
  `.buildkite/`, `.githooks/`, `tools/repo/`, `perf/budgets.yaml` or any
  AGENTS.md unless the task asks for it. These are protected; CI blocks until a
  maintainer approves.
- Never delete or weaken a test, property, budget or check to make a build pass.
  Fix the code, or stop and report the conflict.
- Generic skills in `.agents/skills/` are pinned copies. Do not edit them; change
  them in `github.com/bajor/skills` and run `make skills-sync`.

## Performance is correctness

- Every byte charged to the Safari extension handler counts against a hard
  cap: iOS 130 MB and macOS 730 MB peak handler footprint
  (`perf/budgets.yaml`), with the engine's share and the model artifact caps
  (iOS 600 MB, macOS 900 MB) taken from the pinned contract. Add a
  `perf/memory-ledger.yaml` entry for every new allocation outside the engine;
  caches use the shared bounded cache type.
- Model weights are only mapped read-only: never read a model file into memory
  in app code (PERF-05). The engine's settings (no repacking, no `mlock`, no
  Metal on iPhone and iPad, every layer on the GPU on the Mac, one sequence
  per `llama_decode`) come only from the pinned contract's envelope and are
  enforced in the inference repository (PERF-08);
  never pass the engine a setting from anywhere else, and a setting outside the
  envelope needs a measurement there.
- Never shorten the item text below the storage window, skip a filter or
  shorten a question to save time (REQ-RUNTIME-PROMPTS); speed comes from
  visible-first scheduling, the probability cache, reading the state once and
  covering an item as soon as one filter hides it (DEC-02, PERF-06). Never write a
  budget number without a measurement record (BUDGET-03).
- Send page items to native code only through the batching module, visible
  items first, and only from the active tab under its activation token
  (section 30.2, active-tab scheduling). Never one native message per visible item,
  never `scroll` listeners.
- Run the `perf-check` skill when `make impact` reports the perf closure
  (modules with `device_perf: true` and their dependencies). A cap or budget
  that blocks you is a finding to report, not a number to change.
- Before creating an R1 trail/change or pushing an update, follow section 29.8.1
  and PERF-09. Use the qualified local `perf-check` skill; before it exists, run
  the same maintained native procedure. App-affecting changes need physical
  baseline/candidate evidence, not a promise that CI will measure later.

## Before you say you are done

1. `make check` passes. It runs every Buildkite PR task except simulator,
   device, mutation and formal-model steps, which only CI runs.
2. You ran the behavior you changed, using the `verify-unpolar` skill.
3. Before any push, you ran every verification skill in `.agents/skills/`
   that covers this change: the root skills always, and each affected
   component's skills. `architecture-diagram` regenerates
   `docs/architecture/diagrams/architecture.svg`; commit the regenerated
   diagram in the same change when it differs (DIAG-01).
4. Record PERF-09's performance outcome before publication. An app-affecting
   change with missing/inconclusive required evidence is blocked; docs-only or
   pre-app non-applicability needs affected-path evidence (section 29.8.1).
5. Report what you did not verify. Never use `--no-verify`.

## Commands

| Command | Use |
|---|---|
| `make bootstrap` | Install toolchains and git hooks |
| `make impact` | Show affected modules and tasks for your diff |
| `make check-fast` | Pre-commit checks (seconds) |
| `make check` | Pre-push checks for the affected closure |
| `make check-r1-performance` | PERF-09 physical comparisons and scoped exploration before R1 publication |
| `make check-all` | Everything, as on `main`; on Linux the Apple-only tasks are listed as left out and run on macOS |
| `make check-all-portable` | Tasks that need no Apple framework (Linux nightly) |
| `make skills-sync REF=<commit>` | Update vendored generic skills |
