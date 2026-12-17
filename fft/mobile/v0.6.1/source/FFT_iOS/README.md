# FFT 0.6.1 • iPhone Demo + Live

## Mac mini and iPhone SE

1. Use a second- or third-generation iPhone SE with iOS 17 or later. Open FFT_iOS.xcodeproj in Xcode on the Mac.
2. For an immediate demo, select the FFT scheme and an installed iPhone simulator running iOS 17 or later. Press Command-R. Select Seated March → Demo. Use a physical iPhone for Bluetooth and motion testing.
3. To install on your phone, sign in under Xcode → Settings → Apple Accounts. Select the FFT target → Signing & Capabilities → Automatically manage signing and your Personal Team. For a separate install beside an existing FFT build, use a unique test bundle identifier such as com.randosy.fft.marchpreview before running.
4. Connect the unlocked phone with a data cable, trust the Mac, and enable Developer Mode under Settings → Privacy & Security if prompted. Restart and confirm if requested. Select your iPhone as the run destination and press Command-R.
5. For an optional model check, open Terminal in this project folder and run bash CheckDemo.command and bash CheckMarch.command. This tests the Swift demo calculations without launching the UI. A native build and device test are still required.

The original Apple team field is blank. This is an unsigned Xcode project. The prior README and patch are historical.




One audible **cadence prompt** calls for one intended footfall. Cadence is in steps per minute (SPM). Only heart rate uses beats per minute (BPM). Demo is silent. Live accepts a standard Bluetooth heart rate monitor such as a Polar H9 or H10. An external BLE simulator also appears as Live.

| Exercise | Control | Observation |
| --- | --- | --- |
| Seated March | Alternate feet from a stable chair without wheels. Select target cadence and time. | Optional manual step count, heart rate change, effort and one-minute recovery |
| Standing March | Alternate feet in place. No platform. | Same measurements with separate history |
| Step-Up | Mass, rise and power set a four-step cycle. | Existing phone motion checks and heart rate summary. Its 45-second Demo has 15 seconds of simulated recovery. |

## March Live

1. Use a clinician-approved plan for exercise. Set pace, duration and personal heart rate stop limit. Keep the phone visible and within reach. Tap Scan for Polar / BLE, allow access, select the sensor and wait for a fresh reading below the limit.
2. Check media volume. Choose Start marching. Each return of one foot to the floor is one step. Ask an observer to count both feet during active time. The app makes no inference about steps from prompts. Pace changes are manual. Maintain the same lift range and arm movement for comparisons.
3. Stop if unwell. Stop and recover silences prompts and starts the recovery clock. Pause excludes time from the active duration while monitoring continues. A lost connection, eight seconds without accepted data, reaching the limit or leaving the foreground ends the run. FFT cannot physically stop movement.
4. The starting value is the last fresh reading at launch. Change is current minus start. The one-minute drop is end minus the first accepted reading 60–63 seconds after stopping. Missing values remain blank. Do not interpret these exploratory measurements as clinical scores.
5. Enter an optional manual count and effort from 0 to 10. Manual SPM equals 60 times counted steps divided by active seconds. Save on phone retains the ten most recent saved summaries per marching posture in app preferences. Platform backup settings may apply. Clear this history removes that posture’s records. No account or upload is required.

## Verification

The debug APK passed signature verification and 13 Android unit tests. Swift sources passed compiler parsing and both Swift model checks ran on Linux. No native iOS build, physical phone, Polar, acoustic timing or participant validation has been completed here. Check all stop conditions using a BLE simulator before physical exercise. Confirm that Stop and recover stays visible on small screens. This experimental preview is not a medical device or a store release.

