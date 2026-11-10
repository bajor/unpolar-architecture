# Local training scope policy for unpolar

Retained template filename; do not create a separate training repository.
Work under features/local-training with its contracts/tests/fixtures and effect
adapters. Training executes on user-controlled hardware and is excluded from
signed app dependencies. Premium services are out of V1.

- Use pure immutable split/eligibility/lineage decisions; ML/GPU/file work stays in
  explicit effect adapters. No hidden shared state or source comments/suppressions.
- Users choose a starting model and optionally personalize against confirmed
  criteria. Minus/undo collects examples; it never supplies rhetoric gold. The
  system labels automatically; do not require product users to annotate examples.
- Reject unreliable/unlabeled/revoked/conflicted or insufficient data. Do not invent
  retain examples or treat unmarked browsing as positive supervision.
- Deduplicate/group before independent training/calibration/final evaluation
  splits. Final benchmark stewardship is independent of teacher/training authors.
- Produce complete base/adapter/tokenizer/runtime/quantization/calibration/purpose/
  criteria/dataset lineage and model card. Unknown rights/signer compatibility blocks.
- Run actual property/mutation/contract tests and applicable model/privacy/performance
  checks. No invented metrics, automatic benchmark weakening or untested CUDA claims.
- Generic workflows stay in shared skills; application training recipes/scenarios
  stay here. Shared CI is pinned from buildkite-pipelines, not copied locally.

Acceptance: approved labels/splits/rights and independent slice metrics support the
artifact; quality thresholds are approved, calibration travels with weights, and
insufficient data yields a skipped/blocked run without changing the active model.
