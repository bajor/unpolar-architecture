---
type: Issue
id: "PE-14"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-07"]
status: Deferred
tier: Free
release: R2
---
# PE-14. Model compatibility check skill for agents

**Placeholder [user requirement, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. It answers one question for an agent or a user: will this model run with this engine on this target?

## Read first

- [Section 37.7](../../37-portable-inference-engine.md#377-which-models-the-engine-admits)
- [BYOM-03](BYOM-03-on-device-qualification-probe.md)

## Deliver

1. A skill under `.agents/skills/` that takes a GGUF file and a profile name, runs `admit` with the build's capability manifest, and prints the admitted plan or the refusal with its rule and number.
2. An optional second step that runs the on-device probe of BYOM-03 on a floor device and reports its measurement.
3. A section of the repository's `README.md` and a line in its `AGENTS.md` that name the skill and say when to use it.

## Verification and acceptance

pico-t is admitted on `ios-decision` with its predicted ledger; a seeded model over the artifact cap and one with an unknown architecture family are refused with the rule and the number. The README names the skill.
