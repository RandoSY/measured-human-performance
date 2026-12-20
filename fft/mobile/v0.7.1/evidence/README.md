# FFT 0.7.1 verification evidence

Release source commit: `f96de8e9c78f90192bc8612a5b04ec32dff250b9`.

[GitHub Actions run 50561357069](https://github.com/RandoSY/measured-human-performance/actions/runs/50561357069) completed all three jobs successfully.

- Android: local JUnit suite (19 tests, no failures, errors or skips); GitHub Actions `testDebugUnitTest assembleDebug` completed successfully. APK Signature Scheme v2 verified. Package `com.fairfit.fft.preview.cadence`, version code 10, version name 0.7.1-preview.
- iOS: Swift cadence and boundary, BCC, March and demo checks passed on the macOS runner. Unsigned Xcode iOS Simulator build succeeded.
- Publish: uploaded APK checksum verified successfully before release.

[Release](https://github.com/RandoSY/measured-human-performance/releases/tag/fft-v0.7.1-preview) · [Android APK](https://github.com/RandoSY/measured-human-performance/releases/download/fft-v0.7.1-preview/FFT_0.7.1_preview.apk)

APK size: 4152994 bytes. SHA-256: `1bd4f02b91aebb32e96105bbd8286e4fa41d026d10f60d75e8a0b742c258e64b`. The Android package is debug-signed, installed separately from earlier previews; it is not a Play Store build. Native iPhone signing, real-phone BLE/motion/pacing tests, and physiological validation remain open.

The case B CSV and Kotlin CheckBCC harness are historical numerical evidence inherited from 0.7.0. The new cadence gate and tests are included in both source projects.
