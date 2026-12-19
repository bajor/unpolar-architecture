# Specs, schemas, and REQ consistency

## Sub-features

- **Machine-readable spec parsing:** every `.json` under `docs/specs/` parses via
  `json.loads`, and every `.yaml`/`.yml` under `docs/specs/` parses via Ruby's
  stdlib `YAML` parser.
- **`REQ-*` registry validation:** every `REQ-*` token referenced in any
  Markdown document is defined once in the canonical `docs/02-product-business-architecture.md`
  REQ table (synthetic placeholders like `REQ-MISSING` excepted).
- **R1 `REQ-*` backlog coverage:** verified alongside [`adr-coherence-and-walls.md`](adr-coherence-and-walls.md)
  so every R1-applicable `REQ-*` appears in at least one active R1 task or
  inline `-bdd` spec.
- **Executable R1 delivery contract (`001-bdd`):** when
  `docs/specs/r1-delivery-contract.yaml` and
  `tests/test_r1_delivery_contract.py` are present, `specs` runs the `@task-001`
  behavioral checks (`B1`–`B6`, `A2`) verifying R1 portion-to-owner/gate/task
  mappings, zero REQ redefinition, bootstrap DAG precedence, export/training and
  Premium sync exclusions, Group I prebuilt defaults, and section 20.3 gate
  validity.
- **Authoritative consent and site-state freshness contract (`003-bdd`):** when
  `docs/specs/state-freshness-contract.yaml` and
  `tests/test_state_freshness_contract.py` are present, `specs` runs the
  `@task-003` behavioral checks (`B1`–`B5`, `A1`, `A2`) verifying all four
  lifecycle cases and closing `023` experiments, all three disablement/withdrawal
  interleavings with native pre-decision authority deciding last, non-authoritative
  browser cache, zero push/polling/always-running-app workarounds, separated
  extraction vs inference/dimming vs durable-write gates, `SITE-01`/`LEGAL-01`/`PERF-06`
  message-count alignment, and unverified task `023` Safari assumptions.
- **Local device-lab and `devicectl` readiness (`017a-bdd`):** when
  `docs/specs/device-lab-readiness.yaml` and `tests/test_device_lab_readiness.py`
  are present, `specs` runs the plain, sandbox-safe `@task-017a` behavioral
  checks (`DeviceLabReadinessSpecTests`: `B1`–`B3`, `A1`, `A2`) verifying
  preflight/YAML row classification, shared OS lockfile mutual exclusion
  (including wrapper `SIGKILL` survival), simulator rejection when physical
  `floor-mobile` is absent, zero privacy/secret leaks in shared records, and
  section 29.5 hardware row parity. Live hardware `@device` checks
  (`DeviceLabReadinessDeviceTests`: `B1 @device` live preflight and `B4 @device`
  kernel `ledger_phys_footprint_peak` collection with unchanged privileges) run
  separately on the lab Mac via `UNPOLAR_RUN_DEVICE_TESTS=1`.
- **R1 storage bounds and EN/PL starter filter defaults (`026c-bdd`):** when
  `tests/test_collection_decisions.py` is present, `specs` runs the `@task-026c`
  behavioral and architecture checks (`CollectionDecisionsSpecTests`: `B1`–`B3`,
  `A2`) verifying `storage_char_limit` (`1200`) / `item_text_byte_cap` (`2400`)
  agreement and `M-2026-12-09` citation across `budgets.example.yaml`,
  `docs/09-data-architecture.md`, and `secure-delivery.schema.json`, all 3
  EN/PL starter filter templates in `docs/30-inference-placement.md` (`30.7`),
  zero R2-only leaks (`storage_token_limit`, non-null R1 redaction budgets),
  and resolving citations for every recorded R1 bound (`A1` runs full
  `verify_architecture.py all` via `CollectionDecisionsDocsGateTests`).

## How to get to it (user POV)

An engineer reading `docs/specs/` copies or validates schemas, budgets, module
ownership maps, and GitHub Actions workflow examples with zero parse failures and
can trace every `REQ-*` ID directly to its single home in `docs/02`.

## Driving it with `verify_architecture.py`

```sh
python3 .agents/skills/verify-unpolar-architecture/scripts/verify_architecture.py specs
```

When `actionlint` is installed locally, also run it against
`docs/specs/ci.example.yml`, `docs/specs/sites-ci.example.yml`,
`docs/specs/nightly.example.yml`, `docs/specs/release.example.yml`, and
`docs/specs/model-artifact.example.yml` before pushing (CI runs `actionlint`
unconditionally).

## Gotchas

- **Python environment has no `PyYAML`:** YAML parsing relies on `ruby -ryaml`;
  run `doctor` first if moving to a fresh container.
- **Do not define `REQ-*` outside `docs/02`:** rule 2 of `AGENTS.md` forbids
  minting new requirement IDs in ADRs, specs, or tasks. Add new IDs to the
  `docs/02` table first, and keep `R2_ONLY_REQS` in `verify_architecture.py`
  aligned when an ADR defers or promotes a requirement.
- **Draft 2020-12 JSON Schema keywords:** `secure-delivery.schema.json` uses
  `$defs` (not legacy `definitions`), so schema validators and path checks must
  read `$defs`.
