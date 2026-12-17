import Foundation

enum StepPowerCalculator {
    static let g = 9.80665
    static let beatsPerCycle = 4.0

    static func cyclesPerMinute(massKg: Double, stepHeightCm: Double, powerW: Double) -> Double? {
        guard massKg > 0, stepHeightCm > 0, powerW > 0 else { return nil }
        let h = stepHeightCm / 100.0
        return 60.0 * powerW / (massKg * g * h)
    }

    static func metronomeBPM(massKg: Double, stepHeightCm: Double, powerW: Double) -> Double? {
        guard let cycles = cyclesPerMinute(massKg: massKg, stepHeightCm: stepHeightCm, powerW: powerW) else { return nil }
        return cycles * beatsPerCycle
    }

    static func workPerCycleJ(massKg: Double, stepHeightCm: Double) -> Double {
        massKg * g * (stepHeightCm / 100.0)
    }

    static func expectedBeats(durationSec: Int, metronomeBPM: Double) -> Int {
        Int((Double(durationSec) * metronomeBPM / 60.0).rounded())
    }
}
