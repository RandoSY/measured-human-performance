#!/bin/bash
# Run locally on macOS with Xcode installed. Compiles the actual model without SwiftUI.
set -eu
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
sed -n '/^private struct DemoFrame {/,/^}/p' FFT/ContentView.swift > "$work/check.swift"
cat >> "$work/check.swift" <<'SWIFT'
func checkDemo() {
    precondition(DemoFrame(0).compliance == nil)
    precondition(DemoFrame(0).bpm == 72)
    precondition(DemoFrame(10000).steps == 14)
    precondition(DemoFrame(22000).steps == 31)
    precondition(DemoFrame(30000).bpm == 117)
    precondition(DemoFrame(45000).bpm == 87)
    for t in 0...45000 {
        let f = DemoFrame(t)
        precondition(f.steps <= f.cues)
        precondition(f.done == (t == 45000))
        if t >= 30000 {
            precondition(f.recovery && f.steps == 43 && f.cues == 45 && f.compliance == 96)
        }
    }
    print("FFT demo model passed all timing and scoring checks.")
}
checkDemo()
SWIFT
xcrun swift "$work/check.swift"
