---
type: Issue
id: "PE-17"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PEG-02"]
status: Deferred
tier: Free
release: R2
---
# PE-17. The architecture map, type-level rules and the architecture drift check

**Placeholder [user requirement, 2026-12-17 UTC].** High-level scope only;
PE-01 refines it. The owner asked, on the iPad review of the engine, for
steps in R2 that keep the code on the architecture of two contracts: the
whole architecture drawn in `unpolar-inference`, type-level design, and a
verification skill that catches drift from it. A guardrail card: it lands
before any engine code.

## Read first

- [Engine design §3](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/design.md#3-repository-layout),
  [backends](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/backends.md)
  and [platform layers](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/platforms.md)
- ED-19, ED-20 and ED-21 in the engine's
  [decisions](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/decisions.md)
- [PEG-02](PEG-02-crate-tiers-and-purity.md) and
  [ENG-01](../../20-enforcement.md#eng-01-portable-engine-r2)

## Deliver

1. `docs/engine/architecture.json`, the machine-readable map: every crate
   with its path, tier (pure, contract, backend, adapter, registry, test)
   and allowed dependencies, which contract it implements, and which
   modules are outlines without a directory.
2. The drawing of the whole architecture, platform layers, host contract,
   engine crates, backend contract and backends, generated from that map
   by `docs/engine/diagrams/generate.py`.
3. The skill `verify-engine-architecture` in `unpolar-inference`, run by
   `make check` and before every push: it compares `cargo metadata`
   (crates, paths, dependency edges, features), the directories under
   `engine/` and `platforms/`, and the generated drawing with the map, and
   fails on any difference. PEG-02's dependency rules become checks
   derived from the map.
4. Type-level rules, each with a compile-fail test: a `Plan` is built only
   by `PlanBuilder`; an `Executable` comes only from `Backend::compile`;
   the backend traits are sealed to the crates `backend-registry` names; a
   profile value changes only through `meet`, which only narrows; an
   adapter can name only the types of `host`.

## Verification and acceptance

Each seeded drift fails the skill: a crate missing from the map, a
dependency from `core` to `backends/metal`, a renamed backend directory, a
directory for an outline module, a stale drawing, and a map change without
a `docs/engine` change (ENG-04). Removing any rule of step 4 makes its
compile-fail test fail.
