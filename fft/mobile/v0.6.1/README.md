<p align="center"><img src="../../assets/fft-logo.png" width="180" alt="FFT logo with turquoise footprints and a coral heart"></p>

# Fair Fitness Testing 0.6.1 • three exercise protocols

This build adds the FFT launcher icon on Android and iPhone. Android uses a separate preview package and signing key. It installs beside 0.6.0 and keeps separate session history. Keep your old installation to retain its saved sessions.

Start with **Seated March → Demo → Start silent demo**. Use Faster or Slower to change the target in 5 SPM increments. Pause, resume and select Stop and recover. The simulated values illustrate the interface. No movement or hardware is required.

[User and Programmer’s Guide](downloads/FFT_User_and_Programmers_Guide_v0.6.1.pdf) · [Android APK](https://github.com/RandoSY/measured-human-performance/raw/main/fft/mobile/v0.6.1/downloads/FFT_0.6.1_preview.apk) · [Android project](downloads/FFT_Android_0.6.1.zip) · [iPhone project](downloads/FFT_iOS_0.6.1.zip) · [Checksums](SHA256SUMS)

## What the numbers mean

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

See source/ for both projects and evidence/ for build checks. Rebuild the PDF from guide/ with ReportLab and python3 build_guide.py. Verify the distribution from this directory with python3 verify.py. The [previous preview](../v0.6.0/) remains available. Run bash build_icons.sh from this directory with ImageMagick installed to compile all icon sizes from ../../assets/fft-logo.png.
