---
id: "017b"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P09", "012"]
owner_gate: true
status: Planned
---
# 017b. Provision self-hosted Buildkite `device-lab` workers

**[design choice, [ADR-0067](../../adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md)]**
Local physical device verification (`017a`) unblocks local development (`P09`,
`018`, Groups A–F) without waiting for self-hosted Buildkite runners. This card
provisions and qualifies the self-hosted Buildkite `device-lab` queue after `P09`
establishes the product targets and baseline measurements and `012` provisions
`.buildkite/nightly.yml` (`P15` is an ancestor of `012`), unblocking CI `device-lab`
runs (`078a`, `079`, `026a`) without blocking on the separate signing `release`
Mac (`017c`, which gates only `P17` and `063`).

## Read first

- [Agent protocol](../agent-protocol.md)
- [Task 017a](017a-device-lab-readiness.md)
- [Queues and hardware](../../24-buildkite-automation.md#243-queues-and-hardware)
- [ADR-0065](../../adr/0065-single-mobile-floor-device.md)

## Deliver

1. Verify the owner-supplied self-hosted Buildkite agents on `device-lab`
   (`device: floor-mobile`, defaulting to `iPad Air M3` connected via USB cable
   or over the local network, plus `device: floor-mac`), with non-root
   `sudo log collect --device-udid` permission (no `powermetrics` or broader
   `sudoers` access) and per-device `concurrency_group` locks (signing
   credentials stay separated on `017c`'s `release` queue).
2. Race a local `017a` device canary against a CI `device-lab` canary on the
   same attached floor device so the second waits for the shared OS lockfile
   rather than colliding.
3. Activate P15's `device-lab` pipeline step on existing `unpolar` (`main` and
   `perf/engine` branches) and `012`'s `unpolar-nightly` (`No soft_fail`,
   shared OS lockfile `017a`, `@device` selection; `release` pipeline
   `device-lab` steps activate when `P17` and `063` create `.buildkite/release.yml`)
   and verify pipeline validation (`validate_pipeline` via Buildkite
   MCP, or `buildkite-agent pipeline validate` / Buildkite REST API when MCP is
   unavailable in the agent environment).

## Inline behavioral tests (`@task-017b`, `@REQ-EFFICIENCY`, `@REQ-DEVICE-FLOOR`, `@device`)

- **B1 (Queue tags and device routing):** Buildkite `device-lab` jobs with
  `device: floor-mobile` and `device: floor-mac` run on the connected (via USB
  cable or over the local network) physical
  devices; an unreachable device fails the job rather than falling back to a
  simulator.
- **B2 (Shared local/CI exclusion):** Starting a CI canary while the local
  OS lockfile is held blocks until the local holder exits cleanly.
- **A1 (Pipeline validation):** Buildkite YAML parses and passes
  `validate_pipeline` (or local `buildkite-agent pipeline validate`).

## Seeded deviations

- Fall back to a simulator when `device: floor-mobile` is offline: **B1** fails.
- Let a CI canary run concurrently with an active local `017a` OS lockfile: **B2** fails.

## Stop conditions

Never install Buildkite agents or enroll signing credentials autonomously; the
owner supplies the workers. If `device-lab` workers are not provisioned yet,
stop and record the blocker in `HANDOFF.md`.

## Acceptance

Self-hosted Buildkite `device-lab` (`floor-mobile` and `floor-mac`) workers are
online, share the `017a` OS lockfile with local runs, and pass a real canary job.
