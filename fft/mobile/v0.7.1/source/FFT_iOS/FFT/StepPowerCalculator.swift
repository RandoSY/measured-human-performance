import Foundation

enum CadenceStatus { case missing, invalid, below, above, ready }

struct CadencePlan {
    let status: CadenceStatus
    var targetSpm: Double? = nil
    var isReady: Bool { status == .ready }
    var cycleRate: Double? { targetSpm.map { $0 / StepPowerCalculator.beatsPerCycle } }
    var message: String {
        switch status {
        case .missing: return "Enter mass, step height and target power in Setup."
        case .invalid: return "Check setup values: mass 20–350 kg, rise 5–50 cm, power 5–500 W."
        case .below: return "Calculated cadence is below 40 SPM. Review prescribed power and rise in Setup."
        case .above: return "Calculated cadence is above 240 SPM. Review prescribed power and rise in Setup."
        case .ready: return "Calculated cadence is within the 40–240 SPM software range."
        }
    }
}

enum StepPowerCalculator {
    static let minSpm = 40.0
    static let maxSpm = 240.0

    // Pure gate for Live Step-Up. Do not clamp the calculated cadence.
    static func preflight(massKg: Double?, stepHeightCm: Double?, powerW: Double?) -> CadencePlan {
        guard let m = massKg, let h = stepHeightCm, let p = powerW else { return CadencePlan(status: .missing) }
        guard (20.0...350.0).contains(m), (5.0...50.0).contains(h), (5.0...500.0).contains(p),
              let spm = metronomeBPM(massKg: m, stepHeightCm: h, powerW: p),
              spm.isFinite else { return CadencePlan(status: .invalid) }
        // Equivalent watt boundaries avoid inverse-calculation roundoff at the endpoints.
        let work = workPerCycleJ(massKg: m, stepHeightCm: h)
        let minPower = minSpm * work / (60 * beatsPerCycle)
        let maxPower = maxSpm * work / (60 * beatsPerCycle)
        let status: CadenceStatus = p < minPower ? .below : (p > maxPower ? .above : .ready)
        return CadencePlan(status: status, targetSpm: spm)
    }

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


// Research only; no Live controller uses this candidate correction.
struct BccCase: Identifiable {
    let id: String
    let massKg: Double
    let heightCm: Double
    let waistCm: Double
    let leanKg: Double
    var whtr: Double { waistCm / heightCm }
}
struct BccResult {
    let factor: Double
    let baselineW: Double
    let adjustedW: Double
    let baselineSpm: Double
    let adjustedSpm: Double
    func csv(_ item: BccCase, riseCm: Double, corrected: Bool) -> String {
        let header = "synthetic_case,mass_kg,height_cm,waist_cm,lean_kg,whtr,rise_cm,method,correction_factor,baseline_w,adjusted_w,baseline_spm,adjusted_spm,selected_model"
        let values = [item.massKg, item.heightCm, item.waistCm, item.leanKg, item.whtr, riseCm]
        let format: (Double) -> String = { String(format: "%.6f", locale: Locale(identifier: "en_US_POSIX"), $0) }
        let fields = [item.id] + values.map(format) + ["bcc_reference_0.8_reduction_only"] +
            [factor, baselineW, adjustedW, baselineSpm, adjustedSpm].map(format) + [corrected ? "bcc" : "standard"]
        return header + "\n" + fields.joined(separator: ",") + "\n"
    }
}
enum BccResearch {
    static let referenceLeanFraction = 0.8
    static let cases = [
        BccCase(id: "A", massKg: 90, heightCm: 175, waistCm: 82, leanKg: 72),
        BccCase(id: "B", massKg: 90, heightCm: 175, waistCm: 110, leanKg: 54),
        BccCase(id: "C", massKg: 60, heightCm: 160, waistCm: 85, leanKg: 36)]
    static func compare(massKg: Double, leanKg: Double, riseCm: Double, baselineW: Double) -> BccResult? {
        guard [massKg, leanKg, riseCm, baselineW].allSatisfy({ $0.isFinite && $0 > 0 }),
              leanKg <= massKg else { return nil }
        let factor = min(1, leanKg / massKg / referenceLeanFraction)
        let corrected = baselineW * factor
        guard factor > 0, corrected > 0,
              let standardSpm = StepPowerCalculator.metronomeBPM(massKg: massKg, stepHeightCm: riseCm, powerW: baselineW),
              let adjustedSpm = StepPowerCalculator.metronomeBPM(massKg: massKg, stepHeightCm: riseCm, powerW: corrected),
              standardSpm.isFinite, adjustedSpm.isFinite else { return nil }
        return BccResult(factor: factor, baselineW: baselineW, adjustedW: corrected,
                         baselineSpm: standardSpm, adjustedSpm: adjustedSpm)
    }
}
