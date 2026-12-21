# FFT 0.7.2 verification
This release adds one participant editor at launch and a shared local profile. The Step-Up power model, independent March pace and BCC research isolation are retained. New numerical checks cover optional profile fields, invalid values, round-trip, and the effect of changed mass on Step-Up cadence.
The 0.7.1 evidence remains in [the previous release](../../v0.7.1/evidence/README.md). The BCC CSV and harness here are inherited synthetic evidence.
Run the Android suite and the Swift checks in the source directories. See the GitHub Actions build and release artifacts for results. Physical-phone and physiological validation remain open.

## Local Android build
JDK 17 / Android SDK 36 / Gradle 9.1.0: `testDebugUnitTest assembleDebug` succeeded with 22 tests, zero failures and zero errors (including three new participant tests). The local debug APK signature verified with APK Signature Scheme v2; its package is `com.fairfit.fft.preview.profile`, versionCode 11, versionName 0.7.2-preview. The GitHub release runner builds and verifies its own debug-signed APK; its checksum is provided with the release and may differ from the local test package.
