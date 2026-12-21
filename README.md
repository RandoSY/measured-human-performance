# Measured Human Performance

This repository is the canonical public home for the human-performance measurement family: **FFT, SQM+, Tone Trainer, PlateLab lineage, and shared measurement infrastructure**.

The emphasis is transparent measurement rather than opaque scoring. Raw observations should remain inspectable, derived metrics should be explainable, and a system should state what it does and does not claim.

## Project family

### FFT — Fair Fitness Testing

**[Physiological Response Simulator 2.0](fft/simulator/v2.0/)** · [Try the interactive ATLAS experiment](https://randosy.github.io/project-atlas/atlas/fair-fitness-testing/simulator/) · [18-page user guide](fft/simulator/v2.0/FFT_Simulator_Guide_v2.0.pdf)

Explore a synthetic heart rate response to cadence. Use standard BLE to test a compatible collector or the separate FFT LAB receivers for cadence feedback and receipt reports. Bench use only.

<a href="fft/mobile/v0.7.2/"><img src="fft/assets/fft-logo.png" width="120" alt="FFT logo with turquoise footprints and a coral heart"></a>

**[FFT 0.7.2 · Shared participant setup](fft/mobile/v0.7.2/)** · [User and Programmer’s Guide](fft/mobile/v0.7.2/downloads/FFT_User_and_Programmers_Guide_v0.7.2.pdf) · [Android and iPhone source](fft/mobile/v0.7.2/source/) · [SHA-256 checksums](fft/mobile/v0.7.2/SHA256SUMS) · [Android preview release and APK](https://github.com/RandoSY/measured-human-performance/releases/tag/fft-v0.7.2-preview)

**[Bench test FFT 0.7.2 with the ESP32-C3 HRM emulator](https://github.com/RandoSY/FFT-HRM-Simulator-ESP32-C3/blob/main/FFT_0.7.2_Bench_Test_Procedure.md)** · [ATLAS bench testing exhibit](https://randosy.github.io/project-atlas/atlas/fair-fitness-testing/#bench-testing). Includes the shared participant profile checks, fixed 76 BPM control, dynamic 54 SPM exercise/recovery trace, CLI commands, BCC and acceptance matrix. Synthetic signals only; no human exercise required.

A **cadence prompt** is the sound FFT makes to tell you when to take one step. A step is one footfall. Cadence is measured in steps per minute (SPM). Only heart rate is measured in beats per minute (BPM).

Start with **Participant setup → Save & choose exercise**. The same saved profile is shared by all Live protocols and can be edited from the exercise chooser or Step-Up Setup. Try **Seated March → Demo** without sensors. Change the target pace, pause and watch a simulated minute of recovery. Live uses a Bluetooth heart rate monitor. Both marching protocols accept optional manual counts and perceived effort. Step-Up derives its read-only target cadence from prescribed mechanical watts, actual mass and rise; the valid software interval (40–240 SPM inclusive) is now a required preflight check. It is not a physiological safety range. The optional BCC calculator remains synthetic research, not a live prescription.

The 0.7.2 local Android build passed 22 JVM unit tests; [GitHub Actions run 50715165285](https://github.com/RandoSY/measured-human-performance/actions/runs/50715165285) passed the Android build, APK signature/package checks, Swift profile and existing model checks, unsigned iOS Simulator build, and release upload. Physical-device and physiological validation remain open. [0.7.1 cadence preview](fft/mobile/v0.7.1/) · [0.7.0 BCC preview](fft/mobile/v0.7.0/) · [0.6.1 March preview](fft/mobile/v0.6.1/) · [Earlier Step-Up preview](fft/mobile/v0.5.0/)

### SQM+

SQM+ explores movement quality from inexpensive inertial sensing. Representative dimensions include cadence stability, forward smoothness, lateral stability, yaw stability, jerk, and symmetry. Composite scores should remain traceable to the underlying measurements.

### Tone Trainer

Tone Trainer uses inexpensive motion sensing with pacing feedback for repeatable machine-based exercise. The goal is to make rep timing and consistency visible without requiring specialized gym equipment.

### AI Exercise Timer — Arduino/NimBLE + transparent ML

**[Open the complete AI Exercise Timer project](ai-exercise-timer/)**

This is a complete BBC micro:bit V2 physical-AI example inspired by the micro:bit Foundation CreateAI exercise-timer workflow, rebuilt with **Arduino IDE + NimBLE-Arduino**. The micro:bit streams raw x/y/z acceleration over BLE; a Python host collects labeled one-second examples, trains an inspectable classifier, applies a confidence threshold, and reports a known action or `unknown`.

The directory includes firmware, protocol documentation, sample collection, model training, live recognition, an exercise/rest timer, teaching notes, licensing, third-party references, and a hardware-validation checklist.

### PlateLab

PlateLab is related work in low-cost measurement and behavior feedback around food mass and daily budgets. It remains part of the broader APPS lineage even where its technical components overlap Measured World Lab.

## Shared infrastructure

Where practical, these applications should reuse:

- BLE/USB transport patterns;
- simple human-readable measurement messages;
- sensor simulation for testing;
- common device/session setup patterns;
- explicit communication-loss behavior;
- reproducible synthetic test paths.

## Repository rules

- Keep measurement and interpretation distinguishable.
- Document units and transformations.
- Preserve test simulators where they make reproduction possible.
- Do not present experimental movement metrics as clinical diagnosis.
- Keep application-specific logic separate from shared transport and sensor infrastructure.

## Planned repository structure

- `fft/`
- `sqm-plus/`
- `tone-trainer/`
- `platelab/`
- `shared/`
- `simulators/`
- `docs/`
- `validation/`

## Current state

**Lifecycle:** `active`

FFT is the P1 reference application for this family. Existing app source, embedded sensor code, protocols, simulators, and documentation still need to be migrated and verified before this repository can be treated as a complete reproducible release.
