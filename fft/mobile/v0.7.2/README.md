<p align="center"><img src="../../assets/fft-logo.png" width="180" alt="FFT logo with turquoise footprints and a coral heart"></p>

# Fair Fitness Testing 0.7.2 • shared participant setup

This preview restores a common participant setup at launch on Android and iPhone. All original Step-Up Setup fields, the 0.7.1 power-to-cadence preflight and the separate BCC research calculator are retained. The Android debug package installs alongside 0.7.1 and earlier previews; saved data is isolated by Android package.

Start with **Participant setup → Save & choose exercise → Seated March → Demo → Start silent demo**. Use Faster or Slower to change the target in 5 SPM increments. Pause, resume and select Stop and recover. The simulated values illustrate the interface. No movement or hardware is required.

[Download Android APK](https://github.com/RandoSY/measured-human-performance/releases/download/fft-v0.7.2-preview/FFT_0.7.2_preview.apk) · [APK SHA-256](https://github.com/RandoSY/measured-human-performance/releases/download/fft-v0.7.2-preview/FFT_0.7.2_preview.apk.sha256) · [User and Programmer’s Guide](downloads/FFT_User_and_Programmers_Guide_v0.7.2.pdf) · [Android source](source/FFT_Android/) · [iPhone source](source/FFT_iOS/) · [Checksums](SHA256SUMS)

## Shared participant setup (0.7.2)

1. At launch, review or enter optional name/ID, age in years, sex, height in cm and actual mass in kg. Leave fields blank for sensor-free Demo. All supplied numeric values must be in the displayed software entry ranges (age 10–110, height 100–230 cm, mass 20–350 kg); these are not clinical ranges.
2. Tap **SAVE & CHOOSE EXERCISE**. The chooser shows the saved profile and **Edit participant setup**. The app uses one local profile; no account or network is needed. Use a pseudonymous ID and avoid sharing the screen publicly.
3. Step-Up Live → Setup opens the original form with the same participant fields populated. SAVE SETUP writes participant edits to the same local profile and separately saves test settings. Return Home → Change mode to see the updated profile. Power, rise, duration, HR ceiling, tolerance, sound and vibration remain test-specific.
4. Seated and Standing March Live display the shared profile; if you explicitly save a summary, it includes the profile snapshot. March retains manual cadence, duration and its own HR limit; no body-size-derived cadence or limit is used. History is separated by posture, not by participant. Clear records on a shared phone as needed. Profiles and records remain in app-local storage; iOS backup settings may apply.
5. Demo and synthetic BCC remain independent of participant data. No personal WHtR or body composition correction is applied to Live testing.

Older Android previews remain installed separately: re-enter your profile once in FFT 0.7.2. In iOS, an update using the same signed bundle identity retains its existing preferences. Changing bundle identity creates separate storage.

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

## Optional BCC research calculator

Choose **Step-Up · BCC research** on the exercise selection screen. Select fictional case A, B or C, vary baseline watts and rise, and toggle Apply BCC to compare models. Both calculated results stay visible. Share synthetic CSV exports both workloads, both cadences, factor, independent WHtR and selected model as plain CSV text.

The candidate factor is C = min(1, (assumed lean mass / actual mass) / 0.8). Corrected watts = baseline watts × C. Cadence = 240 × watts / (actual mass × 9.80665 × rise in metres). The reference fraction is arbitrary and not validated. WHtR = waist / standing height, not a lean-mass estimate. No personal input, audio, sensors, saved session or Live controller is used. No real exercise prescription, clinical inference or pediatric ranking.

Example case B: 90 kg actual, 54 kg assumed lean, 175 cm tall, 110 cm waist; WHtR 0.629. At 30 W and 15 cm rise, standard = 54.4 SPM; BCC = 0.75, 22.5 W and 40.8 SPM. This changes the selected workload, not the physics. Equal physiological strain is a hypothesis to test.

## Step-Up power-to-cadence preflight (retained from 0.7.1)

Choose Step-Up → Live → Setup. Confirm the prefilled actual mass in kg, then enter platform rise in cm and prescribed external mechanical watts. The calculated cadence is read-only: SPM = 240 × watts / (mass × 9.80665 × rise in metres). Save Setup and return Home. The same pure model displays the plan in Setup and Home and governs the Start button. The exact target must be 40–240 SPM inclusive, without rounding or clamping; missing or invalid inputs and out-of-range results prevent starting. The UI explains the blocking reason. All other Live preflight checks still apply.

Android and iPhone now use the existing Android software entry bounds: mass 20–350 kg, rise 5–50 cm, power 5–500 W. These and the SPM range are software constraints, not a safe or recommended exercise intensity. BCC and demos are independent; seated and standing March still use manual cadence.

Synthetic bench examples (90 kg, 15 cm): 10 W → 18.1 SPM (blocked); 30 W → 54.4 SPM (cadence valid); 200 W → 362.6 SPM (blocked). Other preflight requirements must also pass. For phone checks use synthetic BLE data without exercise.

## Verification

The 0.7.2 ParticipantDraft tests and Swift CheckParticipant.command cover optional profile values, invalid fields, round-trip and mass-to-cadence linkage. Earlier cadence and BCC checks remain in place. See the release evidence for build status. Refer to the [0.7.2 GitHub preview release](https://github.com/RandoSY/measured-human-performance/releases/tag/fft-v0.7.2-preview) and its build records for verified results. Native iOS and phone/participant testing are separate from the mathematical checks; see the evidence directory.

See source/ for both projects and evidence/ for build checks. Rebuild the PDF from guide/ with ReportLab and python3 build_guide.py. Verify the distribution from this directory with python3 verify.py. The [previous preview](../v0.7.1/) remains available. Run bash build_icons.sh from this directory with ImageMagick installed to compile all icon sizes from ../../assets/fft-logo.png.
