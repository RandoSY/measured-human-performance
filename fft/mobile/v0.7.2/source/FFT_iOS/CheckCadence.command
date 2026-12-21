#!/bin/bash
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp FFT/StepPowerCalculator.swift "$tmp/main.swift"
cat >> "$tmp/main.swift" <<'SWIFT'
func near(_ a: Double, _ b: Double) { precondition(abs(a-b) < 1e-8) }
func plan(_ m: Double?, _ h: Double?, _ p: Double?) -> CadencePlan {
    StepPowerCalculator.preflight(massKg:m, stepHeightCm:h, powerW:p)
}
let base = plan(90,15,30)
precondition(base.isReady)
near(base.targetSpm!, 54.384864691)
near(plan(90,15,60).targetSpm!, base.targetSpm! * 2)
near(plan(180,15,30).targetSpm!, base.targetSpm! / 2)
near(plan(90,30,30).targetSpm!, base.targetSpm! / 2)
let cases: [(Double, CadenceStatus)] = [(39.999,.below),(40,.ready),(40.001,.ready),(239.999,.ready),(240,.ready),(240.001,.above)]
for (target, status) in cases {
    let p = target * StepPowerCalculator.workPerCycleJ(massKg:100,stepHeightCm:20) / 240
    let result = plan(100,20,p)
    near(result.targetSpm!,target)
    precondition(result.status == status && result.isReady == (status == .ready))
}
precondition(plan(nil,15,30).status == .missing)
for bad in [0.0,-1.0,Double.nan,Double.infinity,Double.greatestFiniteMagnitude] {
    for result in [plan(bad,15,30),plan(90,bad,30),plan(90,15,bad)] {
        precondition(result.status == .invalid && !result.isReady && result.targetSpm == nil)
    }
}
precondition(!plan(19,15,30).isReady && !plan(90,51,30).isReady && !plan(90,15,501).isReady)
print("Step-Up cadence: power-first, inverse mass/rise, inclusive boundaries, invalid/missing inputs passed.")
SWIFT
swiftc "$tmp/main.swift" -o "$tmp/check"
"$tmp/check"
