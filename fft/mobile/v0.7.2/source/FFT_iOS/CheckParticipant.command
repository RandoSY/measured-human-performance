#!/bin/bash
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cat > "$tmp/main.swift" <<'SWIFT'
import Foundation
let empty = UserProfile()
precondition(ParticipantDraft(empty).validated() == empty)
var draft = ParticipantDraft(empty)
draft.name = " Case A "
draft.age = "74"
draft.sex = .male
draft.mass = "90"
draft.height = "175"
let first = draft.validated()!
precondition(first.displayName == "Case A" && first.ageYears == 74 && first.sex == .male && first.weightKg == 90 && first.heightCm == 175)
precondition(ParticipantDraft(first).validated() == first)
for bad in ["0","351","NaN","Infinity","abc"] { var d = draft; d.mass = bad; precondition(d.validated() == nil) }
for bad in ["9","111","70.5","abc"] { var d = draft; d.age = bad; precondition(d.validated() == nil) }
for bad in ["99","231","NaN","abc"] { var d = draft; d.height = bad; precondition(d.validated() == nil) }
let a = StepPowerCalculator.preflight(massKg: first.weightKg, stepHeightCm: 15, powerW: 30)
draft.mass = "180"
let second = draft.validated()!
let b = StepPowerCalculator.preflight(massKg: second.weightKg, stepHeightCm: 15, powerW: 30)
precondition(a.isReady && !b.isReady && abs(b.targetSpm! - a.targetSpm! / 2) < 1e-8)
precondition(March(demo:true).spm == 60 && March(demo:false).spm == 60)
let suite = "fft.profile.test." + UUID().uuidString
let defaults = UserDefaults(suiteName: suite)!
defer { defaults.removePersistentDomain(forName: suite) }
let store = ProfileStore(defaults: defaults)
var config = TestConfig()
config.targetPowerW = 30
config.stepHeightCm = 15
store.save(profile: first, config: config)
store.saveProfile(second)
let reloaded = ProfileStore(defaults: defaults)
precondition(reloaded.loadProfile() == second && reloaded.loadConfig() == config)
print("Participant: optional values, validation, round-trip, shared mass and independent March passed.")
SWIFT
swiftc FFT/Models.swift FFT/ProfileStore.swift FFT/StepPowerCalculator.swift "$tmp/main.swift" -o "$tmp/check"
"$tmp/check"
