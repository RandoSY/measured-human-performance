# 0.7.0 verification, 19 December 2026
- Kotlin 2.2.0 JVM compiler: compiled actual StepPowerCalculator.kt and ran CheckBCC.kt. Passed identity, reduction, upper bound, invalid inputs, CSV structure and WHtR independence checks.
- Swift compiler: CheckBCC.command passed; its case B CSV matched the Kotlin output byte for byte. CheckMarch.command and CheckDemo.command (using swift instead of xcrun swift on Linux) passed. All Swift files passed syntax parsing.
- Android full Gradle build attempted offline; Android Gradle Plugin 9.0.1 was not cached. Android UI, JUnit suite and APK build remain unverified. The build log is included.
- iOS native compilation and device testing require Xcode and are not performed here. No participant or clinical validation. The corrected values are synthetic model outputs, not settings for physical exercise.
