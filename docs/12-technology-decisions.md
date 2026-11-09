# 12. Technology Decisions

Concrete recommendations with trade-offs. Verification tags: **[verified]** (source
linked), **[assumption]** (needs an experiment), **[design choice]**.

## 12.1 Platform and language

| Area | Recommendation | Trade-off / note |
|---|---|---|
| App | **Swift + SwiftUI**, one app targeting iOS/iPadOS/macOS | native, App-Store-required path; shared codebase [design choice] |
| Extension | **Safari Web Extension** inside the app | only Apple-compliant option; no remote code (docs/06) [verified] |
| Plugin modules | **TypeScript** content scripts in `unpolar-plugins` | web-standard; testable against DOM fixtures [design choice] |
| Native bridge | **native messaging** between content script and app | metered hop; batch requests [verified pattern; cost assumption] |
| Training repo | **Python** + basal (`basal[finetune]`) | matches basal's stack; server-side only [verified basal is Python] |

## 12.2 On-device inference host

- **Model:** `basal-2.0-mini` (1.5B), student; `basal-omni-pico` (0.8B) optional
  smaller tier. [design choice from locked decisions]
- **Runtime:** **MLX** on Apple Silicon (`--mode mlx`, `-MLX-8bit` port) or
  **llama.cpp (GGUF)**; basal ships both. [verified: basal README model table]
- **Core ML:** an **option**, not a given — basal does not ship a Core ML package,
  so using Core ML would require conversion and its own validation. Do not assume
  it. [verified basal ships MLX/GGUF, not Core ML]
- **Capability gate:** V1 supports **capable devices only** — a declared minimum
  (recent Apple Silicon generation + RAM headroom for a 1.5B model + its KV cache).
  Below it: explicit unsupported state. Exact tier is **[assumption]** pending
  on-device measurement (docs/18).

## 12.3 Storage and sync

| Area | Recommendation | Note |
|---|---|---|
| Local store | on-device database for events, snapshots, model store | local-first [design choice] |
| Cross-device sync | **CloudKit private database** | user-owned; **not** an object store; private-DB access from a non-Apple server is impractical, so the training server never touches CloudKit [verified] https://developer.apple.com/documentation/cloudkit |
| Model binaries | **not** in CloudKit; manual import; optional iCloud Drive | keep large binaries out of the sync path (docs/09) [design choice] |
| Export sink | user HTTPS endpoint / iCloud Drive / file | `TrainingExportSink` provider (docs/02) [design choice] |
| Artifact source | file / AirDrop / iCloud Drive / **optional private Hugging Face** | `ModelArtifactSource` provider; HF offers free private repos + token pull [verified HF capability]; not a hard dependency |

## 12.4 Training stack (self-hosted)

- **Teacher labeling:** `basal-2.0-max` (11B) serving the taxonomy questions over
  the exported comments. [design choice]
- **Fine-tune:** `basal-finetune` → LoRA adapter on labelled JSONL (teacher labels
  + user corrections), "tested on Apple Silicon," runs on Linux/CUDA too. [verified:
  basal docs/FINETUNE.md]
- **Dedup:** semantic dedup on the server before training (docs/09). [design choice]
- **Eval:** held-out precision/recall per category + calibration (ECE) + a
  false-positive check on benign/controversial text. [design choice; numbers must
  be measured]
- **Weights hosting:** Hugging Face and/or GitHub Releases; **never committed to
  git**. [design choice; mirrors basal's own distribution]

## 12.5 Initial model and datasets

- Ship an **initial fine-tuned LoRA** built from an openly-licensed seed blend, so
  day-one quality is reasonable; stock basal + taxonomy prompts is the fallback.
- Seed blend (licenses verified via the Hugging Face API, see docs/14):
  Measuring Hate Speech (CC-BY-4.0), Social Bias Frames (CC-BY-4.0), GoEmotions
  (Apache-2.0), Hyperpartisan News (CC-BY-4.0), Propaganda_Eval (MIT), a clickbait
  set (Apache-2.0/MIT), a spam set (Apache-2.0). Restricted sets (ToxiGen, SemEval
  PTC, Czech CZLC) are documented and mapped but kept **out** of the shipped model.
- A **public dataset manifest + datasheet** lives in `unpolar-training`.

## 12.6 Explicitly rejected / deferred technologies

| Option | Status | Why |
|---|---|---|
| Custom embeddings + GBT head | deferred | basal already gives calibrated typed output; avoid building/maintaining a classifier |
| Core ML conversion of basal | deferred option | MLX/GGUF ship today; convert only if measurement demands it |
| Microservices / server inference | rejected | inference must be local; a solo dev cannot operate a fleet (ADR-0001) |
| Automatic model sync via CloudKit | rejected V1 | large binaries; manual import is enough (docs/09) |
| MLOps scheduler / registry | rejected V1 | out of scope; manual publication (brief §3) |
| Remote JS plugin install | rejected | App Store 2.5.2 forbids it (docs/06) [verified] |
