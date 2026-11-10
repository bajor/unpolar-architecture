# Contract scope policy for unpolar

Retained template filename; do not create a separate contracts repository.
Apply within the owning feature's contracts/ subtree and approved shared primitives.
The product root AGENTS.md and protected policy remain authoritative.

- Design validated immutable inputs/outputs, sum-type failures, pre/postconditions,
  state authority, retry/cancellation/idempotency, privacy and supported versions.
- Keep one schema source and deterministic generated bindings; do not re-export
  private implementation or duplicate domain logic across languages.
- New optional fields/enum cases are not automatically compatible. Execute old/new
  producer/consumer fixtures and released external consumer conformance where used.
- Version semantic meanings, model/criteria/calibration/profile and migrations.
  Expand, migrate and then remove; a multi-repo Trail is not an atomic deployment.
- Preserve distinct preference/rhetoric types and complete artifact validation.
  Do not make valid capture depend on available inference.
- Add no first-party comments/suppressions. Pure domain constructors/transitions
  need property and critical mutation checks, with meaningful rejection evidence.

Acceptance: invariants hold at construction, malformed/unknown versions fail
explicitly, generated bindings are current, compatibility/property/mutation checks
execute and independent requirements are not weakened by the same change.
