# FFT iOS display revision • 17 December 2026

Based on the v0.4 source archive. The original build identifiers are unchanged. This is an unsigned source project. The original README follows as historical documentation.

Open this folder in Android Studio for Android or open FFT_iOS.xcodeproj in Xcode for iOS. To review or port just the changes, see FFT_display.patch. The patch is already applied to this copy. For a separate checkout of the original baseline, run `git apply --check FFT_display.patch` from the project root before applying it.

## Display checks

1. Confirm Home, Setup and Test show the prescribed footfall rate in turquoise SPM. Four footfalls make one complete up/up/down/down cycle.
2. Use simulated Bluetooth heart-rate input for bench testing. Verify the red heart display uses BPM. Check that disconnect and limit warnings remain visible.
3. Confirm target cadence and detected cadence are distinct. At completion, average cadence equals detected steps times 60 divided by elapsed seconds. A zero-second stop omits the average.
4. For a 180-second reference run with 253 steps, expect 84.3 SPM. The archived demonstration had a target of 87 SPM and simulated heart rate of 94 BPM average and 119 BPM peak. These numbers are examples, never defaults.
5. Verify on a small phone with larger text before release. Confirm the stop button remains accessible. Native build, signing and device testing remain outstanding.

No changes to timing, Bluetooth handling, scoring or stop thresholds. Internal timer identifiers retain their original names for compatibility.

---

# Fair Fitness Tester — iOS v0.4

Native SwiftUI/CoreBluetooth/Core Motion port of the working FFT Android reference build.

## v0.4 BLE resilience and diagnostics
- Automatically remembers the selected BLE Heart Rate peripheral and reconnects after an unexpected disconnect.
- Uses progressive reconnect delays (1, 2, 4, 8, then 10 seconds maximum) rather than a tight retry loop.
- Shows detailed connection state on the Sensors screen: scanning, connecting, service discovery, subscription, connected, reconnecting, etc.
- Shows live **HR packet age** continuously, not just while a test is running.
  - normal/fresh: cyan
  - >= 5 s: warning
  - >= 8 s: stale/red
- Adds an in-app timestamped **HR connection event log** (latest events first).
- Preserves the safety rule: an unexpected HR disconnect during an active FFT immediately stops the test. Reconnection happens only to restore readiness for a later test; it never resumes a stopped test automatically.
- Manual Disconnect disables reconnect until the operator explicitly scans/connects again.

## Retained from v0.3
- Audible cadence prompts with `.playback` audio session and TEST BEEP.
- Full-volume cadence prompt playback and non-fatal audio error handling.
- Numeric keyboard Done button and keyboard dismissal behavior.

## Quick BLE test
1. Start the nRF Connect simulated Heart Rate Service on the Galaxy, or use a Polar HRM.
2. In FFT → Sensors, Scan and connect.
3. Confirm state reaches **Connected · HR notifications active** and HR age stays low.
4. Stop advertising / disable the simulated HRM.
5. FFT should show the disconnect in the log and begin reconnect attempts.
6. Re-enable the simulated HRM. The connection should recover without a manual rescan if iOS can retrieve/connect the same peripheral.
7. During an active FFT, repeat the disconnect: the test must stop immediately and record **Safety stop: HR sensor disconnected**.
