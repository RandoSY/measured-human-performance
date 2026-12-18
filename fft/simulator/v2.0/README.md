# FFT Physiological Response Simulator 2.0

[Try the ATLAS experiment](https://randosy.github.io/project-atlas/atlas/fair-fitness-testing/simulator/) · [User guide](FFT_Simulator_Guide_v2.0.pdf) · [Complete desktop download](FFT_Simulator_v2.0.zip) · [Reference trace](FFT_Default_Trace.csv)

**Does twice the pace mean twice the heart rate?** Make a prediction, then compare 40 and 80 footfalls per minute after 30 seconds of simulated effort. Change the subject, cadence or step height. Compare the change above rest with the total. The chart uses illustrative test bands. These models have not been calibrated against individual records.

**[Android FFT Bench 2 preview APK](FFT_Bench_2.0_preview.apk)** · Separate debug-signed bench application, based on FFT 0.6.1-preview. Android assembly, 13 unit tests and APK signature verification passed. No device trial is claimed. Use FFT LAB with the --feedback option. The ordinary FFT app remains unchanged.

## Three ways to run

1. Open FFT_Dashboard.html locally for an offline experiment. The hosted exhibit and file preview do not broadcast.
2. For a standard Bluetooth heart rate peripheral, use a Python 3.11 or 3.12 environment on a BLE peripheral-capable computer. Run the following from this folder (Windows can use py instead of python3).

       python3 -m venv .venv
       .venv/bin/python -m pip install -r requirements.txt
       .venv/bin/python check.py
       .venv/bin/python bench.py

   On Windows use .venv\Scripts\python.exe in place of .venv/bin/python. Visit http://127.0.0.1:8765/ on the same computer. Select FFT SIM from an app that supports BLE heart rate monitors. Check 76, 85, then 76 BPM. Never exercise with this signal or store it in a real fitness record. Ctrl+C stops transmission. Closing a tab does not.
3. Start bench.py --feedback instead for FFT LAB. Use the separate [Android and iOS receiver sources](FFT_Bench_Receivers_v2.0.zip). In the bench app choose a March screen and FFT LAB. Connect, set a test limit, start Intelligent on the computer, then start a bench trial. Faster, Slower, Pause and recovery feed the model through receipts. The graph remains the independent three-stage plan. The live header and log reflect the phone. Match the movement manually. In Step-up modeling the March screen acts as the cadence controller only.

## Bluetooth boundaries

Standard mode advertises Heart Rate Service 180D first and sends only Heart Rate Measurement 2A37 notifications. The BLE stack handles CCCD 2902. Flags 00 mean UINT8 BPM with contact unsupported, no energy or RR fields. At 76 BPM the payload is 00 4C. Device Information 180A supplies Manufacturer Name 2A29. There is no custom trailer or app-specific write in this mode. Check actual discovery, subscription, local name and reconnect on each OS and collector. Standard-mode reports cannot verify receipt. The existing FFT 0.6.1 Live screen and third-party apps may treat synthetic data as real.

Private mode replaces the standard profile with service 8530c180-d805-4991-9049-f5f45abc8b42 and notify/write characteristic 8530c181-d805-4991-9049-f5f45abc8b42. One phone per run. Notification bytes are 0, BPM and a four-byte little-endian run-specific token. The reply echoes all six bytes, then SPM, phase, limit, reason, baseline, peak, end and recovery BPM. Phases 0–4 mean setup, active, paused, recovery and done. Reasons 0–3 mean no error, limit, loss and other. A token associates a reply with a sample, without authentication. Use an isolated test environment. No identifying information is requested.

The helper saves CSV and PDF to ~/FFT-Bench-Reports on the first matched Done reply. For an early disconnect download the log before restarting. Results only cover observed packets. Acknowledge missing data and manual timing uncertainty before drawing conclusions.

## Reproduction

Use the companion source ZIP or run receivers.py with a directory containing both [original FFT 0.6.1 archives](../../mobile/v0.6.1/downloads/). The script verifies their SHA-256 values and creates receivers/ in a fresh folder. The bench apps use separate identifiers, label synthetic sessions and disable the history save interface. The normal mobile distribution is unchanged. Build Android with its included Gradle wrapper and SDK 36, or open FFT_iOS.xcodeproj in Xcode and set your signing team. Native builds and BLE interoperability require device checks. This is experimental software, without Bluetooth qualification or clinical validation.

[Bluetooth SIG Heart Rate Profile](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/HRP_v1.0/out/en/index-en.html) · [Heart Rate Service](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/HRS_v1.0/out/en/index-en.html)

## Optional checks and documentation

Run python check.py in the configured environment. For the additional browser checks install Playwright with its Chromium browser, stop the helper and run python browser_test.py. Run python make_guide.py from the extracted folder to regenerate the PDF using the included Lato fonts and screenshot. OFL.txt applies to the fonts.

The test harness does not verify physical BLE operation, iPhone compilation or a measured physiological response. The ATLAS chart and reference CSV are synthetic. Keep all simulations separate from real activity records.
