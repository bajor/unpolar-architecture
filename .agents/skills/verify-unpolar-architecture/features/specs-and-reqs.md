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

## How to get to it (user POV)

An engineer reading `docs/specs/` copies or validates schemas, budgets, module
ownership maps, and Buildkite pipeline examples with zero parse failures and
can trace every `REQ-*` ID directly to its single home in `docs/02`.

## Driving it with `verify_architecture.py`

```sh
python3 .agents/skills/verify-unpolar-architecture/scripts/verify_architecture.py specs
```

When Buildkite MCP `validate_pipeline` is available in the session, also run it
against `docs/specs/release.example.yml` and `docs/specs/steps.example.yml`
before pushing.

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
