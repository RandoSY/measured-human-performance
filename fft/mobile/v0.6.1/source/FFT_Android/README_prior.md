# FFT Android display revision • 17 December 2026

Based on the v0.4.1 source archive. The original build identifiers are unchanged. This is an unsigned source project. The original README follows as historical documentation.

Open this folder in Android Studio for Android or open FFT_iOS.xcodeproj in Xcode for iOS. To review or port just the changes, see FFT_display.patch. The patch is already applied to this copy. For a separate checkout of the original baseline, run `git apply --check FFT_display.patch` from the project root before applying it.

## Display checks

1. Confirm Home, Setup and Test show the prescribed footfall rate in turquoise SPM. Four footfalls make one complete up/up/down/down cycle.
2. Use simulated Bluetooth heart-rate input for bench testing. Verify the red heart display uses BPM. Check that disconnect and limit warnings remain visible.
3. Confirm target cadence and detected cadence are distinct. At completion, average cadence equals detected steps times 60 divided by elapsed seconds. A zero-second stop omits the average.
4. For a 180-second reference run with 253 steps, expect 84.3 SPM. The archived demonstration had a target of 87 SPM and simulated heart rate of 94 BPM average and 119 BPM peak. These numbers are examples, never defaults.
5. Verify on a small phone with larger text before release. Confirm the stop button remains accessible. Native build, signing and device testing remain outstanding.

No changes to timing, Bluetooth handling, scoring or stop thresholds. Internal timer identifiers retain their original names for compatibility.

---

# FFT — Fair Fitness Tester for Android

Native Android/Kotlin prototype for a controlled step fitness test.

**Revision:** v0.4.1 REFERENCE BASELINE — synchronized from the user's current functioning Android Studio project, then patched only for the two identified Start-Test permission/safety weaknesses. Older generated FFT source archives are superseded by this baseline.

## What is implemented

- Participant setup: name/ID, age, sex/category, body mass, body height.
- Test prescription: target external mechanical power (W), physical step height, duration.
- Transparent cadence calculation: `P = m g h f`.
- Four steps per cycle, with one cadence prompt per step — **UP · UP · DOWN · DOWN**.
- Standard Bluetooth LE Heart Rate Service scanning/connection and live HR notifications.
- Works with standards-compliant chest straps; Polar H10/H9 use the standard BLE Heart Rate Service.
- Explicit HR hard-stop ceiling required before the test can start.
- Test and cadence prompts stop when received HR reaches or exceeds that ceiling.
- Safety stop if the HR stream is lost for >8 s during a test.
- Phone accelerometer/linear-acceleration capability check.
- Android hardware `TYPE_STEP_DETECTOR` support when available, with live step count and observed cadence.
- Compliance score compares detected footfalls and observed cadence with the scheduled cadence prompts and target pace.
- Local-only SharedPreferences storage. No account, cloud, analytics, ads, or network permission.
- Material 3 dark navy/cyan visual system with a cleaner text-first Home screen and custom stepping-figure launcher icon.
- Adaptive icon packaging: separate navy background, transparent stepping foreground, Android 13+ monochrome themed-icon layer, plus legacy density-specific launcher PNGs.
- Unit tests for cadence physics and standard BLE HR packet parsing.

## Power model

For a participant with mass `m` kg, step rise `h` m and requested external mechanical power `P` W:

```
cycles_per_min = 60 P / (m g h)
target_spm     = 4 * cycles_per_min
```

The model counts positive gravitational work during ascent. It does **not** attempt to estimate metabolic power, efficiency, or negative work on descent.

## Safety behavior

The app deliberately does **not** invent an age-predicted maximum HR. An explicit ceiling must be entered from the intended protocol/clinical guidance. During an active test:

The reference baseline also declares `android.permission.VIBRATE`, treats haptics as non-fatal, and requires Activity Recognition permission before using a hardware step detector.

1. `HR >= entered ceiling` → immediate software stop.
2. HR BLE sensor disconnects → immediate software stop.
3. No HR update for 8 seconds → immediate software stop.
4. Manual STOP is always visible on the test screen.

“Stop” means the app stops cadence prompts, timing and recording and displays the reason. A phone cannot physically stop a participant from continuing to move.

This is a prototype fitness-test controller and is **not a medical device**.

## Phone placement / compliance

Use a snug front trouser pocket or waist pouch, with the phone secured rather than loose. Hardware step detection is preferred. Linear acceleration is also monitored as a motion sanity check. The compliance channel is appropriate for confirming that the test was performed at approximately the commanded cadence; it is not a substitute for force plates or laboratory motion capture.

## BLE details

The implementation filters scan results for Bluetooth SIG Heart Rate Service UUID `0x180D`, subscribes to Heart Rate Measurement `0x2A37`, and parses both 8-bit and 16-bit HR values per the standard characteristic flags.

Android 12+ uses `BLUETOOTH_SCAN` and `BLUETOOTH_CONNECT`. Android 10+ requires `ACTIVITY_RECOGNITION` for the hardware step detector. Older Android versions use legacy BLE/location permissions.

## Build

Compatibility-pinned toolchain for this archive:

- Current Android Studio project as supplied after the IDE update
- Android Gradle Plugin 9.0.1
- Gradle 9.1.0 (official wrapper included)
- compileSdk / targetSdk 36
- Java source / target compatibility 17
- Android Studio Gradle-daemon JVM criteria: JetBrains JDK 25
- AGP 9 built-in Kotlin / Compose compiler line 2.2.10
- Compose BOM 2026.04.01 (Compose 1.11 generation; avoids the API 37 requirement introduced by Compose 1.12)

Open this folder in the current Android Studio installation, allow Gradle sync to use the checked-in wrapper and daemon-JVM criteria, connect an Android phone, then Run `app`. Java 17 in `compileOptions` is the app source/bytecode compatibility level; it is separate from the JBR 25 JVM used by the current IDE/Gradle daemon.

### AGP 9.0 build note

This revision uses AGP 9.0.1 built-in Kotlin. The legacy `org.jetbrains.kotlin.android` plugin is intentionally **not** applied, and `android.builtInKotlin=false` is intentionally absent. This avoids the AGP 9 new-DSL class-cast failure seen in the original v0.1 archive. If Android Studio has cached the old project model, close the old project and open this corrected folder as a fresh project, then **Sync Project with Gradle Files**.

This reference ZIP intentionally excludes `app/build`, `.gradle`, `.kotlin`, `.idea`, and `local.properties`; those are generated or machine-local. The uploaded working project contained successful Android Studio build products, but they are not carried into the clean archival source baseline. In this environment the XML resources and portable Kotlin logic were validated; a clean `assembleDebug` could not be executed here because the Android SDK/Gradle distribution are not locally available and outbound Gradle download is blocked.

## First real-device test checklist

1. Update the Polar H10/H9 firmware using Polar Flow.
2. Wear the moistened chest strap.
3. Launch FFT and grant Nearby devices + Physical activity permissions.
4. Setup: enter mass, step height, target watts, duration, and a protocol-approved HR ceiling.
5. Sensors: scan and select the Polar device.
6. Confirm live HR.
7. Secure the phone in a front pocket / waist pouch.
8. Start FFT and verify one cadence prompt sounds for each step in UP · UP · DOWN · DOWN.
9. Perform a low-intensity validation run before any higher workload testing.
10. Verify the HR hard stop with a deliberately low temporary ceiling during bench testing (do not exercise to provoke a high HR).

## Next engineering steps before production release

- Instrumented tests on multiple Android vendors and OS versions.
- Validate phone placement / step-detection performance against video ground truth.
- Add encrypted test-history export if record retention is required.
- Add user-selectable kg/lb and cm/in display conversions.
- Add audible spoken stop alarm and optional emergency-contact workflow only after requirements review.
- Clinical/protocol review of labeling, contraindications and stopping criteria if used beyond informal fitness testing.
