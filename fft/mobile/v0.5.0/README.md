# Fair Fitness Testing · Demo + Live 0.5.0

**Randall S. Young, Ed.S. · Project ATLAS · 17 December 2026**

[Read the corrected guide · R1](downloads/FFT_User_and_Programmers_Guide_v0.5.0_GitHub.pdf) · [Visit the ATLAS exhibit](https://randosy.github.io/project-atlas/atlas/fair-fitness-testing/) · [Check file integrity](SHA256SUMS)

Try **Demo** first. The 45-second example needs no strap, motion or sensor permissions. It illustrates 30 seconds of stepping followed by 15 seconds of simulated recovery. A cadence prompt is the sound that tells you when to step. The silent demo simulates those prompts. A step is one footfall. Cadence is measured in steps per minute (SPM). Heart rate is measured in beats per minute (BPM). **Live** connects to a standard Bluetooth heart-rate source and checks phone motion. A Bluetooth simulator also appears in Live. Label those trials separately.

| Package | Download | Browse |
|---|---|---|
| Android 8+ preview | [Installable APK](https://github.com/RandoSY/measured-human-performance/raw/main/fft/mobile/v0.5.0/downloads/FFT_Demo_Live_0.5.0.apk) | [Build metadata and test results](evidence/android/) |
| Android Studio | [Project ZIP · R1 notes](downloads/FFT_Android_Demo_Live_0.5.0.zip) | [Kotlin, tests and Gradle wrapper](source/FFT_Android/) |
| iPhone · iOS 17+ | [Xcode ZIP · R1 notes](downloads/FFT_iOS_Demo_Live_0.5.0.zip) | [Swift, Xcode project and model check](source/FFT_iOS/) |
| Documentation | [Archived PDF · older labels](downloads/FFT_User_and_Programmers_Guide_v0.5.0.pdf) | [Guide source and assets](guide/) |

Use the [R1 terminology and guide](../../guides/v0.5.0-r1/) for current instructions. R1 updates documentation only. The application source code and APK are unchanged. The [original byte-for-byte archive](https://github.com/RandoSY/measured-human-performance/tree/645c1f26d83d8572c20fb6f86534a04bac966ecc/fft/mobile/v0.5.0) retains earlier documentation, screenshots and ZIPs.

## Verification and limitations

The debug APK uses com.fairfit.fft.preview.demo. Its signature was checked. Eight Android unit tests passed. They cover the sample timeline, heart-rate parsing and mechanical calculations. The iPhone package is unsigned source. Swift syntax and project structure were checked. Native Xcode compilation, installation on both phones and physical sensor validation remain outstanding. Use the bench worksheet on page 14 before any participant testing. This experimental instrument cannot establish clinical safety or physically stop movement.

After cloning, run `python3 verify.py` in this directory. This checks every listed digest and compares each expanded source file with its ZIP entry. SHA256SUMS excludes itself. Keep original packages for byte identity. Locally rebuilt binaries may differ due to signing and build metadata.

## Preservation map

- [Archive notes](ARCHIVE.md) document original files, generated material and the scope of the snapshot.
- [Hardware heart-rate simulator](https://github.com/RandoSY/FFT-HRM-Simulator-Microbit-V2/tree/9aa2691eefa572fc94585aa4f75568f29354a282) is pinned to its own GitHub repository.
- [Prior FFT reference work](../../reference-r2.1/) and [Android prototype notes](../../android-prototype/README_20260823.md) remain in their existing locations.
- [ATLAS exhibit snapshot](exhibit/atlas/fair-fitness-testing/) includes graphics and archived captures. The full website and site navigation remain in [Project ATLAS](https://github.com/RandoSY/project-atlas/tree/atlas-web-preview/web/atlas/).
