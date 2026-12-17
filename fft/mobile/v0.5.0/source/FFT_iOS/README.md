# FFT 0.5.0 • iPhone Demo + Live

## Mac mini and iPhone SE

1. Use a second- or third-generation iPhone SE with iOS 17 or later. Open FFT_iOS.xcodeproj in Xcode on the Mac.
2. For an immediate demo, select the FFT scheme and an installed iPhone simulator running iOS 17 or later. Press Command-R. Select DEMO. Use a physical iPhone for Bluetooth and motion testing.
3. To install on your phone, sign in under Xcode → Settings → Apple Accounts. Select the FFT target → Signing & Capabilities → Automatically manage signing and your Personal Team. For a separate install beside an existing FFT build, use a unique test bundle identifier such as com.randosy.fft.demopreview before running.
4. Connect the unlocked phone with a data cable, trust the Mac, and enable Developer Mode under Settings → Privacy & Security if prompted. Restart and confirm if requested. Select your iPhone as the run destination and press Command-R.
5. For an optional model check, open Terminal in this project folder and run bash CheckDemo.command. This tests the Swift demo calculations without launching the UI. A native build and device test are still required.

The original Apple team field is blank. This is an unsigned Xcode project. The prior README and patch are historical.

## How to read the display

A **cadence prompt** is the sound FFT generates to tell you when to take one step. Live mode can also signal the same timing by vibration. Each step is one footfall. One complete cycle takes four steps (up, up, down, down). **SPM** means steps per minute. **BPM** means heartbeats per minute. The phone counts detected steps separately from scheduled cadence prompts.

## First run

Choose **DEMO** on the opening screen. Leave the phone on a table. No account, participant details, movement, Bluetooth or external sensor is needed to run the demo. The sample is silent. It illustrates the numbers without asking anyone to step.

The blue SIMULATED DATA label stays visible. Turquoise SPM counts footfalls per minute. Coral BPM counts heartbeats per minute. All values in this mode are fictional.

| Time | What to look for |
|---|---|
| 0 s | A target of 90 SPM and a starting heart rate of 72 BPM. |
| 10 s | The demo simulates 15 cadence prompts and 14 steps, giving 93% compliance. |
| 22 s | The demo now shows 31 steps for 33 simulated cadence prompts. |
| 30 s | Recovery begins at 117 BPM. The step count freezes at 43. The cadence card switches from target to average. |
| 45 s | Heart rate reaches 87 BPM. The demo shows a drop of 30 BPM over 15 seconds. |

The sample averages 43 steps in half a minute, or 86 SPM. Its simple compliance display rounds 43 ÷ 45 to 96%. Live FFT also uses cadence agreement when available. This scripted recovery illustrates a short trend, with no fitness score or health interpretation.

## Quick checkout

1. Try DEMO before granting permissions. Verify that the chart rises and then falls. Pause and resume. Background the app and return. A retained demo should be paused.
2. Wait for Demo complete and tap Replay. Check that the count resets. Exit demo to discard the sample.
3. Choose LIVE. No demo values should carry over. Live preflight still requires setup, motion access, a fresh BLE signal and a configured heart-rate ceiling.
4. Use Sensors → Scan and select your Polar H9/H10 or another standard Bluetooth heart-rate source. A simulator transmitting Bluetooth data is an external source in LIVE. Label those tests separately.
5. Only use an approved protocol for physical testing. Use an external simulator on the bench to test stop conditions. Watch for a clear STOP TEST control on small screens.
6. Home → Change mode leaves the live session and disconnects the sensor. It is disabled during a live run. Finish or stop the run first. Record any live summary you need before leaving. Saved profile and setup persist. The demo never writes to them.
