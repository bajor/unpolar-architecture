---
id: "L0-04"
trail: L0
repository: et/unpolar/unpolar-training
depends_on: ["066f-bdd", "071-bdd"]
status: Planned
---
# L0-04. Run public commands on a RunPod pod

**[design choice]** The runner moves files and runs the public commands on a
rented GPU, and nothing else; it holds no credential on the pod and always
stops the pod ([ADR-0050](../../adr/0050-runpod-training-and-device-tests.md),
RUN-01).

## Read first

- [How to execute R2 cards](../README.md#how-to-execute)
- [ADR-0050](../../adr/0050-runpod-training-and-device-tests.md)
- RUN-01 and TOOL-01 in the
  [gate catalog](../../20-enforcement.md#203-gate-catalog), and
  [the training repository](../../20-enforcement.md#207-the-training-repository)
- RunPod's current API and CLI documentation, read before use; installed
  help wins over examples

## Deliver

1. The pod image: the training repository at one commit with the basal
   engine at its pinned tag and the CUDA libraries it needs, pushed to a
   registry the owner chooses and referenced by digest in
   `ops/runpod/image.lock.json`, a protected file.
2. `ops/runpod run <manifest>`. Before any pod starts it validates the
   manifest: inputs with digests, GPU type, cloud type, GPU-hour budget, one
   public `local-training` command and the output store. It then starts a
   pod from the image digest, uploads only the named inputs, runs the
   command, pulls the outputs and checks their digests, and stops the pod in
   every outcome: success, failure, timeout, spent budget or interrupt.
3. The pod environment comes from an allowlist, so no credential reaches the
   pod. The RunPod API key stays on the Mac in the Keychain, never in a file
   of the repository.
4. RUN-01's tests against a fake RunPod API: every case of the gate row
   except the publication command, which L2 adds. An import-graph test fails
   when a `local-training` module imports `ops`.
5. For each run, the facts the ledger row needs (L0-08): pod ID, GPU type,
   cloud type, start and stop times, the hourly price the API reports and
   the GPU-hours.

## Verification and evidence

The fake-API tests with each seeded case. One real smoke run, within a
budget the owner approves, that runs `local-training derive` on the tiny
fixture model and shows the pod stopped afterwards.

## Stop conditions

Never create or change the RunPod account, its keys, billing or spending
limits; ask the owner. Never add a training or measurement step to `ops`.

## Acceptance

- Every RUN-01 case in scope fails as its row states, against the fake API.
- The smoke run's pod is stopped, and its facts are recorded.
