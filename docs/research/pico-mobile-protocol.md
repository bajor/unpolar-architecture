# Basal typed decisions inside Safari on physical devices

**[design choice]** This is an unexecuted protocol. It is the physical-device
procedure for the device rows of the
[decision-runtime spike](../30-inference-placement.md#3010-the-decision-runtime-spike)
under [ADR-0032](../adr/0032-basal-runtime-prompts.md), and its result gates
both R2 profiles. Collection in R1 runs independently. Run each candidate in a
native Safari Web Extension handler on a physical iPhone, iPad and floor Mac.
A launch in the containing app or a simulator cannot establish a pass, and a
Mac result qualifies only the `macos-decision` profile.

**[design choice]** Filters arrive at run time as format-2 prompts
(REQ-RUNTIME-PROMPTS, [section 30.5](../30-inference-placement.md#305-filters-at-inference)).
The `ios-decision` candidates are `pico-t`, then a distilled student of pico's
architecture ([section 8.10](../08-ml-architecture.md#810-one-training-derived-ios-model)).
Stock `basal-omni-pico` runs on iPhone and iPad only as the footprint baseline
of spike step 3: at 811.8 MB it exceeds the 600 MB `ios-decision` artifact cap
([section 29.3](../29-device-performance.md#293-budgets-and-hard-caps), MODEL-01).
The `macos-decision` candidate is stock pico. All fixture counts and pass
criteria below are protocol choices. The 130 MB mobile and 730 MB Mac peak
caps keep the 70% headroom rule of section 29.3; even a successful prefill
above a cap fails. In this protocol MB means 1,000,000 bytes and MiB means
1,048,576 bytes.

**[verified]** Use [basal v2.8.1 at `50ce7997`](https://github.com/rkinas/basal/tree/50ce7997520b336e214d6f916aa3e0e4ed83cdc7),
the revision the [basal evaluation](2026-11-20-basal-on-apple-devices.md) and
the license register pin, specifically basal/prompt.py, basal/readout.py and
docs/format2_vectors.jsonl (all three present at that commit, checked through
the GitHub API on 2026-11-24 UTC). The runtime and stock weight pins come from
the [probe report](../measurements/2026-11-11-extension-model-load/REPORT.md).

## Inputs and preparation

1. On the device-lab Mac locate the existing probe, tools, raw logs and
   artifact pins via the [previous measurement](../measurements/2026-11-11-extension-model-load/index.md).
   Record clean source revisions or source snapshots, OS builds, Xcode, signing
   and device class. Run the limit probe if an OS build changed. Missing
   hardware, signing or kernel evidence makes that device's result incomplete.
2. Use llama.cpp b12110 on CPU with the candidate's mapped Q8_0 GGUF, four
   threads as in M-2026-11-11, and no repack or mlock. Verify stock pico's
   [weight and tokenizer](https://huggingface.co/Remek/basal-omni-pico-GGUF)
   (weight SHA-256 f8ef7349c730fca055c01255cdaa5c7b94848285d634b61996bbde5835437354).
   Take the weight, tokenizer and calibration digests of `pico-t` or a student
   from its derivation record (8.10). Pin the format-2 renderer, option
   readout and calibration file by digest. Prepare the mapped file in the App
   Group before starting the handler.
3. Freeze synthetic Polish and English posts, two different filters on the
   same post, reordered answer options, a changed question, and literal
   strings resembling control tokens. Exercise `noul`, `choice` and `score`,
   the types filters use (30.5), with the pinned reference implementation's
   per-type semantics. Use the same GGUF quantization, calibration file and
   option order on reference and device. Use CPU reference token IDs, option
   code IDs and probabilities. Record the entire formatted token count,
   including system message and answer prefix. Include short states, states
   at the storage window and filters at the longest allowed question. Never
   cut the state below the storage window, truncate an option or drop a
   question (DEC-02).
4. Before timing, record the approved `item_latency_p95_max_ms`, sustained
   items per minute and scroll and energy limits, if set. With unset targets
   report feasibility and measurements only. Freeze fixtures and thresholds
   before looking at results. An engineering pass cannot itself authorize
   release.

## Execution

1. For each trial predeclare an external host watchdog and record its
   timeout in the run manifest. A timeout is a failed case even if the
   handler answers later. Use a local fixture page in visible Safari. Send
   from the content script via the extension background script to the native
   handler. Time message dispatch, tokenization, load, the state prefill,
   each filter's prefill, typed readout and receipt separately.
2. Use a fresh process for each candidate and configuration; discard any
   state the prior configuration left. Run the shapes of spike step 3 in
   increasing size and record requested and actual runtime settings and
   every buffer size. llama.cpp splits a logical batch into execution chunks
   of `n_ubatch` tokens; record effective values if it rounds any setting.
   Submit long prompts in successive chunks on the same sequence, request
   logits at each required readout position and clear sequence state between
   items. Reuse an item's state across its filters only where spike step 4
   passed for that candidate; otherwise decode each prompt from its first
   token (30.5). Count usable state tokens after the full format-2 overhead
   of the longest allowed filter. A context that cannot hold the storage
   window with that filter is recorded but cannot qualify (DEC-02). A fixture
   too long for a context is skipped only for that shape and runs at the next
   larger context. For coverage freeze at least one complete Polish and
   English fixture per type. Any failed attempt invalidates that
   configuration; never retry until it passes. Only expand a passing
   configuration; stop a configuration at the first kill, cap breach, timeout
   or invalid output.
3. For each candidate admitted to the final envelope, require three
   consecutive fresh handler PIDs per device and shape, including cold load
   and 20 warm repetitions per filter type per process. Record kernel
   lifetime peak (`ledger_phys_footprint_peak`), available memory, p50 and
   p95 latency, all numeric outputs, retries, thermal and power status and
   exact termination time. Correlate missing responses with kernel logs by
   PID and time. Never treat a last sample or a single successful iPad run as
   a peak or a pass.
4. Run a 300 s scroll on battery with `max_active_filters` filters against
   the paused extension control. Include stale replies, cancellation, tab
   hide and reopen, lock and unlock, and memory pressure. Record stalls,
   energy, coverage, timeouts, handler restarts and item latency across all
   filters. Verify unavailable and stale decisions leave items visible.

## Mac reference and profile

**[design choice]** On the floor Mac, render the frozen fixtures with basal's
own prompt code at the pinned revision and read the options from each
candidate GGUF on CPU, as basal's GGUF mode does. Save the reference token
IDs and probabilities per candidate; device results are compared with the
reference of the same GGUF. Then replay the fixtures end to end in the native
Mac Safari handler with `BasalRuntime`, using the same watchdog and fixture
hashes, a fresh PID, 20 warm repetitions and three consecutive completions.
Record all runtime settings, kernel peak, typed parity and end-to-end latency.
Repeat with a fused personal model before admitting one (8.8). Qualify the
Mac independently under 730 MB.

## Record and decision

**[design choice]** A configuration is feasible only on the devices and shapes
actually tested. Require three completions, no kill or watchdog timeout,
kernel peak at most 130,000,000 bytes on iPhone and iPad (730,000,000 on Mac),
identical token IDs and option mapping, all probabilities finite and within
0.01 absolute of the candidate's CPU reference (MODEL-05), valid typed
results, refusal of a filter that does not fit the context (DEC-02) and
working cancellation. Require at least one representative complete prompt per
supported type. Test fused personal models before admitting them. A device
with no passing configuration stays unavailable. Do not raise a memory or
artifact cap. Only a candidate this protocol tested can qualify; spike step 7
picks the `ios-decision` model from those that passed, in the order above.

Write a dated directory under docs/measurements with the protocol revision,
run manifest, per-attempt results including failures, sanitized source and
reproduction commands, SHA-256 evidence inventory and stable evidence locations.
Keep device identifiers and signing material private. Mark each device pass,
fail or incomplete. In a separate reviewed change update the profile, budgets,
memory ledger, risk and roadmap using those records. Keep missing budget
values unset and the release gate closed until all product gates pass.

## Claude Code handoff

On the device-lab Mac, clone or update et/unpolar/unpolar-architecture. Read
AGENTS.md, this protocol, ADR-0032, section 30.10 and the linked prior
measurement. Locate or reconstruct the probe outside the architecture repo.
Run the protocol on the physical devices, retain every failure and report
missing prerequisites without inferring results. Write the dated evidence
record in a first reviewed change. In a second change update the architecture and machine-readable examples to match the
observed envelope, validate links, requirement IDs and specs, then submit the
verified changes in an Entire trail for review. Report the trail, evidence
paths, device verdicts and remaining R2 gates.
