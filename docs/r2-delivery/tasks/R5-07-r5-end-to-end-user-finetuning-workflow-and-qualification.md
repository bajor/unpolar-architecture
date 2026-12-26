---
type: Issue
id: "R5-07"
trail: R5-FT
release: R5
repository: github.com/bajor/unpolar-post-training
depends_on: ["R5-01", "R5-06"]
status: Deferred
---
# R5-07. R5 end-to-end strictly local (off-app) personal fine-tuning workflow, qualification, and offline import guide

**[user requirement, 2026-12-26 UTC; Deferred to R5; [ADR-0087](../../adr/0087-r5-local-opt-in-collection-ai-attribution-and-generalization-guard.md)]**
Connects the full R5 user-owned, strictly local fine-tuning pipeline end to end
in `github.com/bajor/unpolar-post-training` (off-app, zero external LLM APIs,
zero uploading personal data anywhere) — from an `r5-local-export.schema.json`
export bundle (`R5-01`) through local `labeling_teacher` pair-to-question
labeling (`R5-05`), local dense-only fine-tuning and iOS derivation, local
generalization/anti-forgetting & `verification_teacher` evaluation (`R5-06`),
`decisions qualify`, and offline file import into `unpolar` (`BYOM-04` / `077`)
— publishes the tagged R5 user guide consumed by `R5-04` (`URL-01`), and
verifies the complete workflow on synthetic fixtures in CI.

## Read first

- [Task R5-01](R5-01-r5-local-collection-attribution-and-generalization-design.md),
  [Task R5-05](R5-05-r5-ai-pair-to-question-attribution-pipeline.md), and
  [Task R5-06](R5-06-r5-fine-tuning-generalization-and-anti-forgetting-guard.md)
- [Task BYOM-02](BYOM-02-generalized-decision-contract-and-cli.md),
  [Task BYOM-04](BYOM-04-custom-model-import-ui-and-rollback.md), and
  [Task BYOM-06](BYOM-06-dense-only-admission.md)
- [ADR-0082](../../adr/0082-dense-models-only-no-moe.md) and
  [ADR-0087](../../adr/0087-r5-local-opt-in-collection-ai-attribution-and-generalization-guard.md)
- [TOOL-01, ATTR-01, MEAS-04, MODEL-03 and URL-01 in the gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Pre-staging (`local-training fetch-artifacts`) & strictly offline personal fine-tuning (`local-training finetune-user`):**
   - Expose a separate one-time **`local-training fetch-artifacts`** command
     (gated by a CLI option allowlist rejecting any user-export bundle
     path/flag and a static import check forbidding `fetch-artifacts` from
     importing the `r5-local-export` loader, with seeded negative fixtures
     failing so it can never read user data) that downloads and SHA-256-verifies
     the pinned starting dense weights, `labeling_teacher` and
     `verification_teacher` weights, `MEAS-04` unseen-question EN+PL suites,
     and HateCheck EN+PL into the local artifact cache (skipped in R6 where the
     worker image pre-stages those exact artifacts).
   - `local-training finetune-user` orchestrates the strictly offline,
     on-machine user-run workflow over pre-staged artifacts and the user's
     `r5-local-export.schema.json` file (off-app in `unpolar-post-training`,
     explicitly separate from R4 `ops/publish-run` project releases, never
     uploading personal user exports to RunPod, external LLM APIs, or any
     remote server — R6 is the sole optional, per-run GDPR Art. 9 consented
     upload exception under `ADR-0088`):
     1. validates `r5-local-export.schema.json`, verifies SHA-256 digests of all
        pre-staged artifacts offline (refusing to make any network download
        when an artifact is missing), and verifies attributed pair count meets
        `M_min` (refusing under-sized runs explicitly — never silently — unless
        the user runs an explicit diagnostic dry-run that writes no package),
     2. runs `local-training attribute` (`R5-05`, `ATTR-01`, strictly offline
        on pre-staged `labeling_teacher` weights — zero cloud backend flags and
        zero outbound network calls, with optional local `local-training scrub`
        beforehand for defense-in-depth),
     3. runs local offline dense-only Mac fine-tuning + calibration + iOS
        derivation (`ADR-0082`, `REQ-ONE-TRAINING`, zero leakage between train
        and held-out user split),
     4. runs `local-training measure-generalization` (`R5-06`, `MEAS-04`,
        combining metric-based generalization/calibration checks and offline
        `verification_teacher` verification — zero external LLM API or cloud
        backend option), refusing packaging on `meas04_degraded`,
        `teacher_verification_failed`, or `meas04_and_teacher_failed`, and
     5. runs `decisions qualify` (pinned from `unpolar-inference`, `TOOL-01`)
        and packages the qualified offline bundle + Generalization &
        Local-Teacher Verification Report ready for user file import into
        `unpolar` (`BYOM-04` / `077`).
2. **Versioned R5 user guide & release tag (producer for `R5-04`'s `URL-01` pins):**
   - Publish and tag a clear, step-by-step R5 user & AI-assistant guide in
     `github.com/bajor/unpolar-post-training` documenting every command
     (separating `local-training fetch-artifacts` from offline user-data
     commands), how to verify SHA-256 digests of the pinned `labeling_teacher`
     and `verification_teacher` weights on the `R5-01` local DIY hardware
     floor, expected inputs/outputs, strictly local user/local-model
     quarantine review (forbidding cloud AI assistants from reading export,
     attribution, or quarantine files), offline execution & privacy guidance
     (zero external LLM APIs and zero data uploads), Generalization &
     Local-Teacher Verification Report interpretation, and offline import
     steps, so
     [R5-04](R5-04-r5-user-self-export-and-data-ui-copy-ai-instructions.md)
     can pin immutable URLs against an already-published tag under `URL-01`.
3. **Synthetic end-to-end offline CI test (`TOOL-01`, `ATTR-01`, `MEAS-04`):**
   - Exercise the complete guide workflow in CI under the `ATTR-01`
     socket-blocking test harness and LLM-SDK import/lockfile denylist using a
     tiny synthetic pre-staged fixture model, lightweight deterministic
     `LocalTeacherPort` CI fixtures (marked `fixture: true`, refused by real
     packaging), and a synthetic EN+PL `r5-local-export.schema.json` bundle:
     normal offline run produces a qualified dense bundle passing `MEAS-04`
     (metric + local teacher verification) and `decisions qualify` with zero
     outbound network calls and content-free stdout/stderr (only aggregate
     counts, codes, digests, and paths — zero raw post or filter text), while
     seeded `meas04_degraded`, `teacher_verification_failed`,
     `meas04_and_teacher_failed`, outbound-socket, forbidden-SDK-import,
     `fetch-artifacts` user-export-flag/loader-import, and stdout/stderr-leak
     runs fail.

## Verification and acceptance

- `make check` in `github.com/bajor/unpolar-post-training` executes the full
  synthetic R5 workflow end to end offline under the socket-blocking harness,
  LLM-SDK denylist, `fetch-artifacts` zero-user-data gate, and stdout/stderr
  leak check (with `LocalTeacherPort` CI fixtures) and verifies the passing
  offline path (zero outbound network calls, zero cloud/external-API flags) as
  well as seeded `meas04_degraded`, `teacher_verification_failed`,
  `meas04_and_teacher_failed`, outbound-socket, forbidden-import,
  `fetch-artifacts` user-data, and stdout/stderr-leak blocks.
- The tagged R5 guide is published on `github.com/bajor/unpolar-post-training`
  ready for `R5-04` to pin under `URL-01`.

## Stop conditions

Do not bundle any part of this workflow into `github.com/bajor/unpolar`
(`REL-01`), do not admit MoE models (`ADR-0082`), do not add external LLM APIs
or upload personal user exports to RunPod or any remote server, and do not
publish user data to any remote repository.
