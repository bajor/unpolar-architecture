# M-2026-11-26: the section 33 experiments that could not run, and why

**What:** the nine experiments of [section 33](../../33-r1-experiments.md)
that the 2026-11-26 run could not take rows for, what was built for each, what
blocks it, and the smallest action that unblocks it. Written so that the next
run is a command and not a rediscovery.

Captured 2026-11-26 UTC. Inputs and tools:
[M-2026-11-26 harness](../2026-11-26-section-33-harness/index.md).

## 1. Three blockers cover everything

```text
Legend: [ ] blocker   --> blocks

[A device is locked]       --> 33.3 iPhone rows, 33.8, 33.6
[A Safari extension must
 be switched on by hand]   --> 33.4, 33.5 handler rows, 33.9, 33.11, 33.13
[App Store Connect]        --> 33.12, 33.17
```

### Blocker A: the floor iPhone was locked, the Mac's screen was locked

**[verified]** Every `devicectl` install on the iPhone Air failed with
`kAMDMobileImageMounterDeviceLocked`. On the Mac, screen capture and UI
automation refused with "Screen capture is unavailable while the macOS GUI
session is locked", so Safari could not be driven there either.

### Blocker B: a Safari web extension cannot be enabled without a person

**[verified]** The signed app carries its extension, and Safari sees it: the
simulator's Settings lists it as "unpolar section 33 behaviours, Off" with an
"Allow Extension" switch. That switch is **not reachable by automation**. The
runtime accessibility tree for that Settings page exposes neither a `switch`
element nor the text "Allow Extension", because the page is a remote view, and
the simulator automation available here offers no coordinate tap. On the floor
iPad the same conclusion was reached from the other side: the app opened
`https://example.com/#probe-idle` in Safari, and the handler wrote nothing to
the shared app group container, so the extension is off there too.

Everything else for those experiments is already in place on the iPad: the
signed app with the extension installed, `pico-t` and the fixture files staged
in the app group container at `Library/Caches/`, and a content script that runs
a whole suite from a URL hash with no tap
([`web/content.js`](../2026-11-26-section-33-harness/source/web/content.js)).

**The action that unblocks it,** once per device: Settings > Apps > Safari >
Extensions > "unpolar section 33 probe" > Allow Extension on, then All
Websites or at least `example.com` set to Allow. After that the run is one
command per suite, for example

```text
xcrun devicectl device process launch --device <udid> \
  org.unpolar.HandlerMemoryProbe --mode openurl \
  --url "https://example.com/#probe-engine"
```

and the evidence is pulled from the group container with
`devicectl device copy from --domain-type appGroupDataContainer`.

### Blocker C: no App Store Connect credentials on this Mac

**[verified]** There is no API key under `~/.appstoreconnect/private_keys` or
`~/private_keys`, and no App Store Connect item in the keychain. TestFlight
also needs an app record and a paid Apple Developer Program membership, which
this run did not establish either way.

## 2. Experiment by experiment

| ID | What is ready | What blocks it | Smallest unblocking action |
|---|---|---|---|
| [33.4](../../33-r1-experiments.md#334-the-engine-in-a-safari-extension-handler) handler footprint | Handler built, signed, installed, model staged in the app group; `handler.m` runs the archived `probe.c` inside the appex and writes the same JSONL | Blocker B | Switch the extension on, then open `#probe-engine` |
| [33.5](../2026-11-26-33-5-capture-tokenizer/index.md) handler rows | Measured in an app process instead, which is a lower bound and already fails the cap | Blocker B for the handler row itself | As 33.4 |
| [33.6](../../33-r1-experiments.md#336-item-arrival-rate-while-scrolling) arrival rate | Nothing beyond the extension | Blocker A and B, and it needs the owner's own X and YouTube sessions and five minutes of ordinary scrolling per site | Owner runs it on the unlocked iPhone |
| [33.8](../../33-r1-experiments.md#338-energy-of-a-sustained-inference-session) energy | The engine suite runs unattended | Blocker A. Also the iPad is the cabled device, so Power Profiler reads 0 there (29.7); the iPhone is paired over the network and is **not** charging from this Mac, so it is the right device | Unlock the iPhone, leave it on Wi-Fi, run the loop |
| [33.9](../../33-r1-experiments.md#339-handler-lifetime-with-the-model-resident) lifetime | The gap series 1 to 600 s is written and auto-starts from `#probe-lifetime` | Blocker B | As 33.4 |
| [33.11](../../33-r1-experiments.md#3311-the-safari-behaviors-behind-site-switches) Safari behaviours | A manifest v3 extension that checks all five behaviours and mirrors every observation into the handler's evidence file ([`web-mv3/`](../2026-11-26-section-33-harness/source/web-mv3/)); installed in the iOS 26.2 simulator and recognized by Safari | Blocker B on the simulator, blocker A and B on the Mac and the iPhone | Switch it on in the simulator, then open `https://example.com/#behaviours` |
| [33.12](../../33-r1-experiments.md#3312-the-gaming-tier-key-on-the-floor-ipad) gaming tier | Nothing; it needs a TestFlight build | Blocker C | Owner supplies an App Store Connect API key, or submits the build |
| [33.13](../../33-r1-experiments.md#3313-macos-limit-enforcement-under-memory-pressure) macOS pressure | The handler's `ramp` command is kept from M-2026-11-10 and reports `limit_bytes_remaining` at every step | Blocker A and B on the Mac | Unlock the Mac, switch the extension on in Safari, run `#probe-ramp` with a pressure process |
| [33.15](../../33-r1-experiments.md#3315-an-unattended-device-lab) unattended lab | Partly answered already, see below | A reboot of the floor devices and an overnight window | Owner schedules it |
| [33.16](../../33-r1-experiments.md#3316-julia-1-on-core-ml-in-the-handler) Julia-1 | Nothing | Optional by its own definition, and it needs an owner decision on REQ-BASAL-MODELS first, plus a Core ML conversion toolchain that is not installed here | Owner decides before the work starts |
| [33.17](../../33-r1-experiments.md#3317-beta-review-of-the-paste-import-screen) beta review | Nothing | Blocker C, and Apple's Beta App Review answers in days, not in a session | Owner submits |

## 3. Two findings that belong to 33.15 already

**[verified]** The lab cannot be fully unattended for any row that needs the
Safari extension, because switching the extension on is a manual step that no
tooling here can perform. It is a **one-time** step per device and it survives
app reinstalls, so the cost is one manual setup per device and per OS reinstall,
not one per run. Task 017a should record it as the written manual procedure
that 33.15's pass rule allows.

**[verified]** A locked device blocks installs as well as launches: the
developer disk image cannot mount, so the nightly reboot of
[section 29.7](../../29-device-performance.md) must be followed by an unlock
before any row can run. That is the same gap 33.15 exists to find, confirmed
without running the overnight test.
