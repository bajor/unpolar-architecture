---
type: Architecture View
status: Proposed
---
# 16. Repository instructions and harness discovery

**[design choice]** Keep mandatory engineering/tooling rules in repository
AGENTS.md, detailed workflows in skills, and application scenarios in the local
verification skill/feature descriptors. Do not repeat full skill contents in agent
instruction files. Shared policy references must be reachable and versioned.

| Harness | Instructions/discovery contract | Verification requirement |
|---|---|---|
| Codex | Repository AGENTS.md and canonical .agents/skills | Confirm effective local skill path/hash at root and nested directories |
| Claude Code | Native AGENTS.md loading when supported/effective; @AGENTS.md import fallback only where needed; generated per-skill .claude/skills links | Confirm effective instruction selection and skill links; avoid redundant instruction files |
| Pi | Repository AGENTS.md and supported .agents/skills; version-pinned built-in MCP/config | Detect a global/extension override; confirm effective skill/server origin |
| OpenCode | Repository AGENTS.md and supported .agents/skills; pin configuration schema for installed version | Confirm v2 MCP schema where applicable and local discovery |

**[verified, primary documentation/source]** See
[Codex skills](https://learn.chatgpt.com/docs/build-skills),
[Claude memory/imports](https://code.claude.com/docs/en/memory),
[Claude skills](https://code.claude.com/docs/en/skills),
[Pi skills](https://github.com/badlogic/pi-mono/blob/c9dd2c530160a2c698959771955a682b2b0c5161/packages/coding-agent/docs/skills.md)
and [OpenCode skills](https://opencode.ai/docs/skills/).
Claude Code documents native AGENTS.md loading from v2.1.277, conditional on
other ancestor/project CLAUDE files and effective instruction settings. Prefer that
when the canary confirms it; use a minimal @AGENTS.md import only for sessions
that need it. Do not change personal settings to force discovery. These sources
establish conventions, not demonstrated discovery in uncreated repositories.

## Active templates

| Destination | Template and status |
|---|---|
| Existing architecture repository | [Architecture policy](../agents/unpolar-architecture.AGENTS.md); root entry updated here |
| Future product repository | [Product policy](../agents/unpolar.AGENTS.md); installed by bootstrap, not yet propagated |
| Feature-local contract review | [Contract scope](../agents/unpolar-contracts.AGENTS.md); retained filename, no separate repository |
| Feature-local site adapter work | [Browser scope](../agents/unpolar-plugins.AGENTS.md); retained filename, no separate repository |
| Feature-local trainer work | [Training scope](../agents/unpolar-training.AGENTS.md); retained filename, no separate repository |

The latter scope documents guide work within unpolar and must not be copied to
roots of repositories that this design no longer creates. Bootstrap generates only
applicable entry points and imports; no human must remember to copy Apple skills.
Generic tools-configs and Buildkite repository policies stay scoped to those
repositories. This task does not replace their global instructions or unrelated
application policies.

Apple product policy must specify official interactive MCP and unattended CLI,
approved shared-skill discovery, local verification/map locations, executed
verification/evidence before completion, no weakened checks, zero comments,
strict colocation and the functional core. Static policy lint checks these
requirements; actual discovery/tool-use canaries and native CI supply the evidence.

**Acceptance:** all four approved harness versions discover the intended local
payload and canonical policy without divergent copies; new native targets trigger
Apple profile installation and CI; absent imported policy, broken links, shadowed
skills or wrong effective MCP provider block bootstrap. See sections 21 and 25.
