---
type: Issue
id: "BYOM-02"
trail: BYOM
repository: github.com/bajor/unpolar-inference
depends_on: ["BYOM-01", "ENG-03", "ENG-05", "O15"]
status: Deferred
release: R3
---
# BYOM-02. Generalized non-basal decision contract, static validator and `decisions qualify` CLI

**[user requirement, 2026-12-11 UTC; amended 2027-01-01 UTC by ADR-0101; design choice for split]**
Implements layers (1) and (2) of
[section 36.3](../../36-custom-model-verification-and-import.md#363-high-level-4-layer-verification-and-import-system)
for Apple profiles (`ios-decision` and `macos-decision`) using the
owner-approved specification from
[BYOM-01](BYOM-01-custom-model-verification-architecture.md) over whichever R3
runtime [`R3-DEC-01`](R3-DEC-01-rust-engine-decision-gate.md) selects
(reconciled in [`R3-DEC-02`](R3-DEC-02-post-decision-backlog-reconciliation.md):
the Rust core/tokenizer of `ENG-02`/`ENG-03`/`ENG-05` if `YES`, or
`DecisionKit` over patched `llama.cpp` if `NO`).

## Read first

- Decision ADR from [`R3-DEC-01`](R3-DEC-01-rust-engine-decision-gate.md) and
  reconciliation [`R3-DEC-02`](R3-DEC-02-post-decision-backlog-reconciliation.md)
- [Task BYOM-01](BYOM-01-custom-model-verification-architecture.md) and its
  approved specs in [section 36](../../36-custom-model-verification-and-import.md)
  and `github.com/bajor/unpolar-inference` (`docs/r2-model-requirements.md`)
- [ADR-0037](../../adr/0037-inference-repository.md),
  [ADR-0071](../../adr/0071-r2-custom-model-import-and-free-local-collection-export.md), and
  [ADR-0101](../../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)
- [MODEL, DEC, TOK, and PERF gates](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Adapt the active `unpolar-inference` engine (`DecisionKit` wrapper and
   `contract/`, plus `unpolar-core` if `R3-DEC-01 = YES`, raising
   `contract/VERSION` MAJOR per `MODEL-08` / `REL-02`) to generalize
   `DecisionEngine` beyond `basal-format-2` and execute both `basal-format-2`
   and the approved generalized declarative decision adapters for non-basal
   models on Apple profiles (`ios-decision` and `macos-decision`), enforcing
   the engine-determined GGUF architecture, GGML operator, and quantization
   allowlist with zero executable code in model bundles. Implement the
   `BYOM-01`-specified `declarative-v2` reference renderer and commit the
   frozen synthetic Apache-2.0 golden conformance fixtures under
   `contract/declarative-v2/` consumed by `DEC-02`
   ([ADR-0090](../../adr/0090-decouple-from-basal-from-r2-onward.md)).
2. Implement `StaticAdmissionValidator` (in `unpolar-admission` if `R3-DEC-01 =
   YES`, or `DecisionKit` if `R3-DEC-01 = NO`) checking all static criteria
   without allocating model weights: SHA-256 digests, archive bounds (no path
   traversal, zip-bomb or executable files), Apple per-profile artifact file
   caps (`<= 572 MiB` `ios-decision` / `<= 858 MiB` `macos-decision` per
   `ADR-0072`, enforced before mapping weights), `mmap`/no-`mlock`/no-repack
   envelope flags, declarative prompt schema and single-token option codes,
   tokenizer compatibility (`TOK-01`, plus `TOK-02` / `.uvocab` v1 streaming
   compilation `<= 16 MiB` RAM if `R3-DEC-01 = YES`), `PromptFitPort` context
   fit, unconditional per-profile `vocab_size` caps (and compiled `.uvocab` v1
   byte caps if `YES`), non-empty `supported_languages` + standalone language
   `PromptFitPort` / byte-fallback thresholds, vocabulary-trim structural
   invariants ([section
   36.2.1](../../36-custom-model-verification-and-import.md#3621-vocabulary-size-constraints-and-vocabulary-trimming-ios-and-other-platforms):
   exact `vocab_size == token_embd.weight.shape[0]` and untied `output.weight`
   row match, BPE merge closure, and preserved byte/control/chat-template/
   option-code single tokens across `ios-decision` and `macos-decision`),
   optional calibration schema, and provenance tier (*Project-signed* vs
   *User-imported*).
3. Add the offline macOS/Linux CLI command `decisions qualify <bundle>` (built
   from the active R3 engine, running offline qualification on `floor-mac` or
   `homelab` — zero Windows product deliverables per `ADR-0101`) running static
   validation + tokenizer checks (golden-vector, standalone per-language
   `PromptFitPort`, and standalone byte-fallback checks, with no model forward
   pass), separately running the standalone `MODEL-05` forward-pass numerical
   and semantic sanity probe, and — when `--parent <gguf>` is supplied —
   running direct mapped-row tensor verification, parent-relative
   token-inflation ratio, and behavioral `MODEL-05` exact-piece equivalence
   (explicitly reporting `unavailable: no_parent` when omitted). Emit a
   structured machine- and human-readable diagnostic report for model authors,
   while documenting that CLI output never substitutes for on-device
   qualification.

## Verification and acceptance

- Native Swift Testing (`@Test`) and CLI tests verify every passing Apple
  fixture (basal, non-basal, at-cap `vocab_size`, and vocabulary-trimmed dense
  fixtures — including an untied `output.weight` fixture whose rows differ from
  `token_embd.weight`) and seeded negative fixtures violating each static
  criterion class (over-cap file, executable entry, missing single-token option
  code, `n_ctx` overflow, omitted/empty `supported_languages`, over-cap
  `vocab_size`, malformed vocabulary trim, a ggml `CPU_REPACK` buffer, bad
  digest, invalid calibration; plus `.uvocab` byte-cap and `262,145`-token
  external-spill checks if `R3-DEC-01 = YES`).
- `contract/declarative-v2/` contains the `BYOM-01`-specified frozen synthetic
  Apache-2.0 golden conformance fixtures, and `DEC-02` tests confirm the active
  R3 runtime reproduces them byte- and token-exactly.
- `REQ-USER-MODELS` and `REQ-MODEL-ATOMIC` tests stay tagged for `TRACE-01`.
- Existing R1 `basal` bundled defaults keep passing without regression.
