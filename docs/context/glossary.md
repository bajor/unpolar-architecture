---
type: Reference
---
# Verification vocabulary

| Term | Meaning and authoritative specification |
|---|---|
| CI/CD | Continuous integration and continuous delivery: automated checks and authorized release workflows; Buildkite is the primary platform. |
| Feature | One user/domain capability with one owning directory containing its complete specific implementation and verification sources. |
| Contract | Published validated inputs/outputs, invariants, errors, state/authority and compatibility obligations at a boundary. |
| Pure function | Same explicit immutable inputs produce the same result without modifying inputs or performing effects; section 27. |
| Effect shell | Named platform adapters that own resources, serialize/commit transitions and execute authorized declared effects. |
| AST | Abstract syntax tree: parsed source structure used alongside compiler resolution to check boundaries and permitted language constructs. |
| IPC | Interprocess communication, including device-local Safari JavaScript/native messaging; not equivalent to off-device upload. |
| MCP | Model Context Protocol, used to discover and invoke actual supported tools; Apple exposes official Xcode access through mcpbridge. |
| Feature map | Application-local index of feature-owned behavior/scenarios, contracts, entry paths, devices, debugging and evidence requirements. |
| Property test | Generated-input/sequence verification of an observable invariant, with shrinking and replay of counterexamples. |
| Mutant | A deliberate semantic source change used to test whether behavior tests detect the defect. Invalid compilation is not a kill. |
| Formal model | Explicit bounded/assumption-bearing representation checked for named invariants and mapped to real implementation. |
| TLA+/TLC | Temporal Logic of Actions specification language and its model checker; qualified tools/bounds are prerequisites. |
| SMT | Satisfiability modulo theories: logical solving over theories such as bounded arithmetic, used for appropriate contract properties. |
| Gate | A required independently governed check with explicit pass/fail/evidence behavior. Missing mandatory work is nonpassing. |
| Admission | The host's protected authorization to accept the exact candidate/base after required checks and review. |
| Evidence envelope | Authenticated source/policy/run/tool/device/scenario identity plus raw artifact digests and retention/access records. |
| Trail/change | Entire project intent item / one repository branch within that intent; provenance rather than correctness proof. |
| Generic skill | Reusable workflow owned once in the common skill repository and distributed by approved immutable version. |
| Local verification skill | An application-owned workflow and generated map index referring to feature-owned scenarios; never generic copied app behavior. |
