---
type: Issue
id: "ENG-03"
trail: ENG
repository: github.com/bajor/unpolar-inference
depends_on: ["ENG-02"]
status: Deferred
tier: Free
release: R2
---
# ENG-03. Independent selectable Rust tokenizer, Single Vocab Ownership and 3-tier deterministic checks (`TOK-02`)

**[design choice, 2026-12-18 UTC]** Implements the independent, compile-time-selectable
Rust tokenizer layer with mandatory Single Vocab Ownership and 3-tier
deterministic model-tokenizer compatibility verification (`TOK-02`, extending
`TOK-01`) shared across runtime inference, UI `PromptFitPort`, offline
`decisions qualify`, and on-device qualification
([ADR-0074](../../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md),
[section 36](../../36-custom-model-verification-and-import.md)).

## Read first

- [ADR-0074](../../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md)
- [Research 2026-12-18 section 4](../../research/2026-12-18-r2-modular-rust-engine-and-configurator.md#4-independent-tokenizer-and-3-tier-deterministic-compatibility-verification-tok-02)
- [ENG-02](ENG-02-rust-core-and-declarative-build-configurator.md)
- `TOK-01` and `TOK-02` in the [gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Create `crates/unpolar-tokenizer` with compile-time-selectable tokenizer
   engine features (`tok-bpe-bytelevel`, `tok-unigram-spm`, `tok-wordpiece`)
   behind one `TokenizerEngine` trait, separating algorithm selection
   (build-time via configurator) from vocabulary data (runtime bundle).
2. Enforce **Single Vocab Ownership (`TOK-02`)**:
   - Load vocabularies via a read-only `mmap`-backed flat binary index on iOS
     (zero full `serde_json` DOM allocation in the extension handler).
   - No backend links `llama_vocab`; `unpolar-tokenizer` owns the only
     vocabulary in RAM
     ([ADR-0075](../../adr/0075-r2-before-the-talk-and-one-rust-engine.md)).
   - Expose `PromptFitPort` token counting from the exact same `unpolar-tokenizer`
     instance via `unpolar-ffi` so UI, CLI, and every backend (`ggml`, Core ML,
     CUDA) share one deterministic tokenizer.
3. Implement the **3-tier deterministic tokenizer-model compatibility verifier**
   in `unpolar-admission` and `cargo xtask check-config`:
   - **Tier 1 (structural, zero weight allocation):** algorithm and pre-tokenizer
     match (`gpt2`/`qwen2`, `llama-bpe`, `spm`, `bert`), `vocab_size <= embed_tokens.shape[0]`
     and `max_token_id < embed_rows`, exact special/chat token IDs, and
     single-token check on all 2–5 option codes (`DEC-01`).
   - **Tier 2 (canonical cryptographic binding):** canonical SHA-256 over
     `(algorithm, pretokenizer_id, ordered_tokens, merges_or_scores, specials)`
     verified bit-for-bit against GGUF embedded vocabulary metadata or the
     bundle manifest's `tokenizer_canonical_sha256` bound to `weights_sha256`.
   - **Tier 3 (golden-vector & semantic sanity probe):** exact `TOK-01` EN/PL/NFD/
     diacritic/special-token ID match plus 1–3 deterministic fixture forward
     passes invoked by `decisions qualify` and `OnDeviceQualificationProbe` to
     catch mismatched same-`vocab_size` tokenizers on metadata-free weights.

## Verification and acceptance

- Seeded negative tests fail deterministically at the expected tier:
  - wrong algorithm/pre-tokenizer (`qwen2` vs `llama-bpe`) -> Tier 1 reject;
  - `pico` 248k tokenizer paired with `pico-t` 40k weights -> Tier 1 reject;
  - multi-token option code -> Tier 1 reject;
  - 1-byte merge/token swap vs GGUF header -> Tier 2 reject;
  - swapped same-`vocab_size` tokenizer on metadata-free weights -> Tier 3 reject;
  - double vocab allocation in `ios-decision` memory test -> `TOK-02` / `PERF-01` fail.
- `TOK-01` passes `100%` identical token IDs against Hugging Face reference
  across `pico`, `pico-t`, and reference R2 BYOM tokenizers (BPE, Unigram, WordPiece).
