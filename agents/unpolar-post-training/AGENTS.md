# AGENTS.md: github.com/bajor/unpolar-post-training

Canonical repository for Unpolar post-training pipelines (formerly referred to
as `unpolar-training` in historical ADRs; activated in late R1 by
[ADR-0077](../../docs/adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md)).

## Scope by release

- **Late R1 (`071c`, `071d`, `071f` — weight-preserving post-training only):**
  - Deterministic, corpus-free, BPE-merge-closed EN+PL vocabulary trimming
    (`248,320` -> `40,000` tokens) directly on upstream full-precision BF16
    safetensors (`Remek/basal-omni-pico` `f5984597`, Apache-2.0).
  - Single-step offline quantization from trimmed BF16/F16 GGUF to `Q4_K_M`,
    `Q5_K_M`, and `Q8_0` via pinned `llama-quantize` (`llama.cpp` `b12110`),
    executed reproducibly via `ops/runpod/` on `runpod.com` (or local dry-run).
  - Canonical Apache-2.0 bilingual PL+EN golden evaluation corpus
    (`200–300` author-written posts, `LIC-01`-clean, zero scraped or user text).
  - Mac-only publication (`ops/publish-hf`) of qualified `pico-t` artifacts
    (`Q4_K_M` + trimmed vocabulary) and Apache-2.0 model cards to public
    Hugging Face after `071e` passes on `floor-mobile` and the 6 GB iPhone gate.
  - **Forbidden in R1 (`ADR-0055`, `ADR-0077`):** zero fine-tuning, zero LoRA/SFT
    training, zero user data, zero `scrub`/`train`/`measure`.
- **R6 (`ADR-0036`, `ADR-0047`, `ADR-0081`):**
  - The project's open model tuning with the full open-source `local-training`
    framework (`scrub`, `train`, `derive`, `measure`, `check`, `package`) on
    openly licensed public datasets, each release published with what is
    needed to repeat it. See [agents/unpolar-training/AGENTS.md](../unpolar-training/AGENTS.md)
    for the full R6 measurement and training invariants (`OPEN-01`, `MEAS-01`,
    `MEAS-03`, `TOOL-01`).
  - No release of unpolar collects user data, so no run reads any
    (`REQ-NO-COLLECTION`).

## Non-negotiable engineering rules

- Python with `uv`, strict type checking (`pyright` strict), and `ruff`. Pure
  functions for BPE vocabulary selection, merge closure, lineage, and manifest
  generation; files, RunPod HTTP calls, and `llama-quantize` execution only in
  explicit adapters.
- **No model weights in git (`HYG-01`).** Every GGUF, safetensors, and binary
  model blob lives outside git and is tracked strictly by SHA-256 and immutable
  upstream revision.
- **Approved inputs only (`LIC-01`).** Read only inputs listed as `approved` in
  protected `licenses.yaml` (Apache-2.0 upstream `Remek/basal-omni-pico`,
  author-written Apache-2.0 PL+EN fixtures). Never include scraped social posts
  or private user data.
- **RunPod runner safety (`ADR-0050`):**
  - `ops/runpod/` starts pods only from image digests pinned in protected
    `ops/runpod/image.lock.json` read from `main`.
  - Pod environment variables come strictly from an explicit allowlist: **never**
    pass a Hugging Face write token, GitHub token, or any write credential to a
    pod.
  - Every run manifest declares its compute type and time/cost budget; the
    runner terminates (never merely stops) the pod in every outcome (success,
    failure, timeout, interrupt) and writes a run-ledger row.
  - All quality gating (`decisions benchmark-quant` / `decisions check` from
    the pinned `github.com/bajor/unpolar-inference` tag in
    `model-import.lock.json`) and all Hugging Face uploads (`ops/publish-hf`)
    run strictly on the Mac, never on a pod.
- **Single source of truth for validation (`MODEL-08`, `TOOL-01`):** never
  reimplement `DecisionKit` checks locally; invoke `decisions` built from the
  tag pinned in protected `model-import.lock.json`.
- **Pre-push checks & review:** run `make check` and
  `.agents/skills/verify-performance-sync/SKILL.md` (passing `--branch-safe` on
  feature branches), and obtain an independent pre-push review of the final
  local commit via a fresh read-only session using
  `../unpolar-architecture/.agents/skills/implement-next-r1-ticket/scripts/run_claude_review.py`
  (automatic fallback chain: `codex review -c 'sandbox_mode="read-only"' -c 'model_reasoning_effort="medium"'` ->
  `claude --model opus --effort medium --strict-mcp-config -p` ->
  `agy --model claude-opus-5-5-medium --mode plan -p`; no prior implementation
  context, no `--resume`/`--continue`; never after a push) before every push.
  Report no metric you did not measure.
