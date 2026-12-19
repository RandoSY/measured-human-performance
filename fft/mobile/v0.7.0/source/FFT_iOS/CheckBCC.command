#!/bin/bash
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp FFT/StepPowerCalculator.swift "$tmp/main.swift"
cat >> "$tmp/main.swift" <<'SWIFT'
func near(_ a: Double, _ b: Double) { precondition(abs(a-b)<1e-8) }
let a = BccResearch.compare(massKg:90,leanKg:72,riseCm:15,baselineW:30)!
let b = BccResearch.compare(massKg:90,leanKg:54,riseCm:15,baselineW:30)!
near(a.factor,1); near(b.factor,0.75); near(b.adjustedW,22.5)
near(b.baselineSpm,a.baselineSpm); near(b.adjustedSpm,b.baselineSpm*0.75)
near(BccResearch.compare(massKg:90,leanKg:85,riseCm:15,baselineW:30)!.factor,1)
for bad in [0.0,-1.0,Double.nan,Double.infinity] {
    precondition(BccResearch.compare(massKg:90,leanKg:bad,riseCm:15,baselineW:30)==nil)
    precondition(BccResearch.compare(massKg:90,leanKg:54,riseCm:bad,baselineW:30)==nil)
    precondition(BccResearch.compare(massKg:90,leanKg:54,riseCm:15,baselineW:bad)==nil)
}
precondition(BccResearch.compare(massKg:90,leanKg:91,riseCm:15,baselineW:30)==nil)
let c = BccResearch.cases[1]
near(c.whtr,110.0/175.0)
let csv = b.csv(c,riseCm:15,corrected:false)
precondition(csv.split(separator:"\n").allSatisfy { $0.split(separator:",").count==14 })
precondition(csv.contains(",standard\n"))
precondition(b.csv(c,riseCm:15,corrected:true).contains(",bcc\n"))
print(b.csv(c,riseCm:15,corrected:true),terminator:"")
SWIFT
swiftc "$tmp/main.swift" -o "$tmp/check"
"$tmp/check"
