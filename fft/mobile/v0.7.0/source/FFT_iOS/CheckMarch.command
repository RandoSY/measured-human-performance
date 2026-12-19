#!/bin/bash
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp FFT/Models.swift "$tmp/main.swift"
cat >> "$tmp/main.swift" <<'SWIFT'
for rate in [20,60,90,120,160] {
    var m = March(demo:true, spm:rate)
    m.start(0)
    for t in stride(from:0,through:30000,by:20) { m.tick(t) }
    precondition(m.prompts == rate/2 && m.phase == .recovery)
    precondition(m.observed(nil) == nil && m.observed(20) == 40)
    m.tick(90000)
    precondition(m.recovered == 72)
}
var m = March(demo:false,limit:110)
precondition(!m.ready(0))
m.sample(74,0)
precondition(m.ready(4999) && !m.ready(5000))
m.start(0)
m.tick(1000)
m.pause(1000)
m.tick(2000)
precondition(m.activeMs == 1000)
var stop = m
stop.sample(110,2200)
precondition(stop.phase == .done)
stop = m
stop.tick(8000)
precondition(stop.phase == .done)
m.pause(2000)
m.change(5)
m.sample(94,2100)
precondition(m.spm == 65)
m.recover(2100)
for t in stride(from:3100,through:61100,by:1000) { m.sample(82,t) }
precondition(m.recovered == nil)
m.sample(80,62100)
precondition(m.recovered == 80 && m.end == 94)
print("March timing, pause, HR limits, signal loss, manual cadence and recovery passed.")
SWIFT
swiftc "$tmp/main.swift" -o "$tmp/check"
"$tmp/check"
