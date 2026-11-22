# Pico typed decisions inside mobile Safari

**[design choice]** This is an unexecuted protocol. Its result gates the
mobile default for R2. Collection in R1 runs independently. Test local stock
Pico in a native Safari Web Extension handler on a physical iPhone and iPad.
A launch in the containing app, a simulator or a Mac cannot establish a pass.

**[design choice]** The experiment evaluates the proposed replacement for
ADR-0031: questions arrive at runtime. All settings, fixture counts and pass
criteria below are protocol choices. The 130 MB cap retains the existing
70% mobile headroom rule; even a successful prefill above it fails.

**[verified]** Use [basal at 6c1bba6](https://github.com/rkinas/basal/tree/6c1bba625bd7df46ef193cb779bc5ba959a8bb10),
specifically basal/prompt.py, basal/readout.py and docs/format2_vectors.jsonl.
The runtime and weight pins come from the [probe report](../measurements/2026-11-11-extension-model-load/REPORT.md).

## Inputs and preparation

1. On the device-lab Mac locate the existing probe, tools, raw logs and
   artifact pins via the [previous measurement](../measurements/2026-11-11-extension-model-load/index.md).
   Record clean source revisions or source snapshots, OS builds, Xcode, signing
   and device class. Run the limit probe if an OS build changed. Missing
   hardware, signing or kernel evidence makes that device's result incomplete.
2. Use llama.cpp b12110, CPU, mapped Q8_0 Pico, one sequence, four threads,
   no repack or mlock. Verify the [weight and tokenizer](https://huggingface.co/Remek/basal-omni-pico-GGUF);
   pin the full FORMAT2 renderer, option readout and calibration metadata by digest.
   Prepare the mapped file in the App Group before starting the handler. Record
   the weight SHA-256 (expected f8ef7349c730fca055c01255cdaa5c7b94848285d634b61996bbde5835437354).
3. Freeze synthetic Polish and English posts, two different questions on the
   same post, reordered choices, changed rubric, and literal strings resembling
   control tokens. Exercise noul, choice, score and multi using the pinned
   reference implementation's per-type semantics. Use CPU reference token IDs,
   allowed-option IDs and probabilities. Record the entire formatted token count,
   including rubric and answer prefix. Include short, boundary and over-budget
   requests. Never truncate an option or silently drop a question.
4. Before timing, record the product's approved p95 item latency, sustained
   items/minute and scroll/energy limits, if set. With unset targets report
   feasibility and measurements only. Freeze fixtures and thresholds before
   looking at results. An engineering pass cannot itself authorize release.

## Execution

1. Use a local fixture page in visible Safari. Send from content script via
   extension background script to the native handler. Time message dispatch,
   tokenization, load, each prefill, typed readout and receipt separately.
   The Mac reference validates numeric and serialization parity only.
2. Start at n_ctx=256, n_batch=32, n_ubatch=8. Try contexts 256, 512 and
   1024 with microbatches 8, 16 and 32. Record requested and actual runtime
   settings and every buffer size. For coverage freeze at least one complete PL and EN fixture per type. Any failed attempt invalidates that configuration; never retry until it passes. Keep the logical batch at 32, submit long
   prompts in successive chunks on the same sequence, request logits at each
   required readout position and clear sequence state between independent
   prompts. Count usable text tokens after the full FORMAT2 overhead. Skip an
   undersized context explicitly. Only expand a passing configuration; stop a
   configuration at the first kill, cap breach or invalid output.
3. For each candidate admitted to the final envelope, require three consecutive
   fresh handler PIDs per device and shape, including cold load and 20 warm
   repetitions per question type per process. Record kernel lifetime peak
   (ledger_phys_footprint_peak), available memory, p50/p95 latency, all numeric
   outputs, retries, thermal/power status and exact termination time. Correlate
   missing responses with kernel logs by PID/time. Never treat a last sample
   or a single successful iPad run as a peak or a pass.
4. Run a 300 s scroll on battery against the paused extension control. Include
   stale replies, cancellation, tab hide/reopen, lock/unlock and memory pressure.
   Record stalls, energy, coverage, timeouts, handler restarts and item latency
   across all questions. Verify unavailable and stale decisions leave items visible.

## Record and decision

**[design choice]** A configuration is feasible only on the devices and shapes
actually tested. Require three completions, no kill, kernel peak at most
130,000,000 bytes, identical token IDs/option mapping, all probabilities finite
and within 0.01 absolute of the matching CPU reference, valid typed results
and working cancellation. Require at least one representative complete prompt
per supported type. Test production adapters before admitting those tuples.
A device with no passing configuration stays unavailable. Do not raise the
memory cap or enable a different model as an experiment outcome.

Write a dated directory under docs/measurements with the protocol revision,
run manifest, per-attempt results including failures, sanitized source and
reproduction commands, SHA-256 evidence inventory and stable evidence locations.
Keep device identifiers and signing material private. Mark each device pass,
fail or incomplete. In a separate reviewed change update the profile, budgets,
memory ledger, risk and roadmap using those records. Keep missing budget
values unset and the release gate closed until all product gates pass.

## Claude Code handoff

On the device-lab Mac, clone or update et/unpolar/unpolar-architecture. Read
AGENTS.md, this protocol, the current inference decision and the linked prior
measurement. Locate or reconstruct the probe outside the architecture repo.
Run the protocol on the physical devices, retain every failure and report
missing prerequisites without inferring results. Write the dated evidence
record in a first reviewed change. In a second change update the architecture and machine-readable examples to match the
observed envelope, validate links, requirement IDs and specs, then submit the
verified changes in an Entire trail for review. Report the trail, evidence
paths, device verdicts and remaining R2 gates.
