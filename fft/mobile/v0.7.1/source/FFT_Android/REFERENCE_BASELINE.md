# FFT Android Reference Baseline

**Baseline:** 0.4.1

This source tree was created from the user's current, functioning Android Studio project after updating Android Studio. The uploaded working project is the authority; older generated FFT archives are superseded by this baseline.

## Preserved build stack

- Android Gradle Plugin: 9.0.1
- Gradle wrapper: 9.1.0
- compileSdk: 36
- targetSdk: 36
- minSdk: 26
- Java source/target compatibility: 17
- Android Studio daemon JVM criteria: JetBrains JDK 25
- Built-in Kotlin / Compose compiler line: 2.2.10

## Safety patch applied to the working tree

1. Added `android.permission.VIBRATE` for vibration with cadence prompts.
2. Wrapped haptic vibration in `SecurityException` protection so supplemental haptics cannot crash an active test.
3. Test preflight now requires Activity Recognition permission when the phone exposes a hardware step detector.
4. IMU step-detector registration checks Activity Recognition permission before registering the sensor.
5. Accelerometer/linear-acceleration fallback remains available when the hardware step detector is not being used.

## Archive hygiene

Generated caches/build products and machine-local project state are intentionally excluded from the reference ZIP (`.gradle`, `.kotlin`, `.idea`, all `build` directories, and `local.properties`). Android Studio recreates them.

The Gradle wrapper, source, resources, launcher icon assets, project build files, and daemon-JVM criteria are retained.
