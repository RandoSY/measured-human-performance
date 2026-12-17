# FFT Reference Release Handoff Packet

**Version:** 0.1-draft, recovery-based reference  
**Release state:** documentation/simulator evidence present; exact paired R2.1 firmware and physical reference test remain incomplete  
**Canonical home:** https://github.com/RandoSY/measured-human-performance

## Purpose

Preserve and hand off a transparent, safety-bounded Fair Fitness Tester reference path: controlled step cadence, Bluetooth Heart Rate Service input, local stop behavior, observed movement/compliance, and exportable test evidence.

FFT is an educational/research fitness-test controller. It is **not a medical device**, does not diagnose, and does not replace participant judgment, operator judgment, symptoms, or an approved protocol.

## Hardware

| Item | Requirement |
|---|---|
| Test controller path | BBC micro:bit V2.21 / nRF52833, or the recovered Android prototype path |
| HR source | Standard Bluetooth Heart Rate Service chest strap; Polar H10/H9 are documented compatible examples |
| User interface | Chromium browser for the micro:bit/NUS path; Android phone for Android prototype path |
| Exercise setup | Stable step/platform and low-intensity initial validation conditions |
| Safety control | Explicit protocol-approved HR ceiling and visible manual stop |

For the Android path, secure the phone in a snug front pocket or waist pouch; it is not force-plate or clinical-motion-capture instrumentation.

## Source and setup

Use the recovered reference material in `fft/reference-r2.1/` and related simulator/prototype folders:

- `fft/reference-r2.1/README.md` — version boundary and reconstruction information.
- `fft/reference-r2.1/START_HERE_R2.txt` and operator-guide archive — recovered operating instructions.
- `fft/simulators/hrm-sim-r1.0.0/` — Heart Rate Service simulator and tests.
- `fft/android-prototype/README_20260823.md` — Android build/safety notes.

The recovered R2.1 browser dashboard/guide names paired **R2.1.0** firmware, while the strongest standalone recovered firmware source is **R2.0.2**. Do not relabel the predecessor source as byte-complete R2.1 firmware.

### Minimum handoff route

1. Build/run the HRM simulator on the intended workstation.
2. Confirm the tester discovers the simulator, subscribes to changing BPM, and handles contact-off behavior.
3. Verify local stop behavior using a deliberately low temporary ceiling during bench testing; do not exercise to provoke a high heart rate.
4. Conduct only a low-intensity, protocol-approved supervised validation session after the bench route passes.
5. Preserve exported CSV/JSON/transcript evidence and the exact version/commit/toolchain record.

## Expected output

The reference system should show:

```text
HR source discovered -> live BPM updates -> local cadence/test state -> explicit stop reason -> exportable record
```

For the Android prototype, it should calculate cadence from `P = m g h f`, present the four-beat cue **UP, UP, DOWN, DOWN**, show live HR, and stop timing/cues/recording for manual stop, HR at/over the entered ceiling, BLE disconnect, or eight seconds without HR updates.

## Test evidence

| Evidence | Status | Meaning |
|---|---|---|
| Simulator project/regression and C++ encoder tests | Passed in creation environment | Useful software evidence, including standard HRS UUID/packet behavior. |
| Full source syntax check against Arduino/NimBLE/micro:bit-shaped stubs | Passed | Source structure has been checked without a target build. |
| ARM build, flashed micro:bit, physical radio test | Not produced in recorded simulator validation | Platform toolchain dependency could not be resolved in that environment. |
| Android prototype safety/features and unit-test claims | Documented in recovered build notes | Requires actual device confirmation on current phones/OS versions. |
| Exact paired R2.1 firmware source | **Not recovered** | Forensic recovery target; reference is not byte-complete paired R2.1. |

**Handoff acceptance:** an independent tester records exact repository commit, controller/phone model, OS/toolchain, HR strap firmware, step configuration, and test protocol; passes simulator discovery/BPM/contact-off checks; verifies the low-ceiling stop without exertion; then records one low-intensity supervised run with exported evidence. Any physical or protocol discrepancy remains a FAIL/open finding, not a silent release change.

## Limitations

- No medical, diagnostic, or clinical claim is supported.
- Exact R2.1 firmware is missing; R2.0.2 is historical predecessor material.
- Real-device BLE and motion/compliance performance varies by board, strap, phone, OS, placement, and protocol.
- Numeric readings never override symptoms, participant request, operator judgment, or approved external stopping criteria.

## Why it matters

FFT carries the estate's measurement philosophy into a human setting without hiding the machinery. It makes the prescription, cadence model, sensor status, stop logic, and exported evidence visible enough to inspect. A step test is not just a number-producing ritual: it is a chain of assumptions about the step, the participant, the pace, the sensor, the stopping rule, and the meaning of the resulting record. This packet keeps that chain visible rather than burying it inside an app.

That visibility matters especially when measurement touches a person. The tool can calculate a transparent mechanical workload and report a Bluetooth heart-rate stream; it cannot diagnose, guarantee safety, replace symptoms or judgment, or turn a personal data trace into a medical conclusion. The system therefore needs explicit ceilings, visible manual stop, communication-loss handling, conservative testing, and an honest export of what actually happened. Its value comes from making a supportive measurement process more inspectable and repeatable, not from making it look authoritative.

The unfinished R2.1 firmware recovery is also part of the story. A preservation packet that names a missing byte-complete component is more valuable than one that quietly substitutes a predecessor and calls it current. If a future maintainer completes the simulator checks, device radio test, low-intensity supervised run, and exact version record, they will not merely have revived an application. They will have demonstrated a responsible pattern for human-performance tools: measure carefully, state limits, preserve evidence, and let no attractive interface claim more than the system can support.
