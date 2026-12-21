import Foundation

enum Sex: String, Codable, CaseIterable, Identifiable {
    case female = "Female"
    case male = "Male"
    case other = "Other"
    case unspecified = "Unspecified"
    var id: String { rawValue }
}

enum AppScreen: Hashable { case home, setup, sensors, test }
enum TestStatus: String { case idle, ready, running, completed, stopped }

struct UserProfile: Codable, Equatable {
    var displayName: String = ""
    var ageYears: Int? = nil
    var sex: Sex = .unspecified
    var weightKg: Double? = nil
    var heightCm: Double? = nil
}

// Blank participant data is allowed; only Step-Up requires mass for power.
struct ParticipantDraft {
    var name: String
    var age: String
    var sex: Sex
    var mass: String
    var height: String
    init(_ profile: UserProfile) {
        name = profile.displayName
        age = profile.ageYears.map { String($0) } ?? ""
        sex = profile.sex
        mass = profile.weightKg.map { String($0) } ?? ""
        height = profile.heightCm.map { String($0) } ?? ""
    }
    func validated() -> UserProfile? {
        let a = age.trimmingCharacters(in: .whitespacesAndNewlines)
        let m = mass.trimmingCharacters(in: .whitespacesAndNewlines)
        let h = height.trimmingCharacters(in: .whitespacesAndNewlines)
        let av = Int(a), mv = Double(m), hv = Double(h)
        if !a.isEmpty && !(av.map { (10...110).contains($0) } ?? false) { return nil }
        if !m.isEmpty && !(mv.map { $0.isFinite && (20...350).contains($0) } ?? false) { return nil }
        if !h.isEmpty && !(hv.map { $0.isFinite && (100...230).contains($0) } ?? false) { return nil }
        return UserProfile(displayName: name.trimmingCharacters(in: .whitespacesAndNewlines), ageYears: av,
                           sex: sex, weightKg: mv, heightCm: hv)
    }
}

extension UserProfile {
    var contextLabel: String {
        var parts: [String] = []
        if !displayName.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { parts.append(displayName) }
        if let ageYears { parts.append("Age \(ageYears)") }
        if sex != .unspecified { parts.append(sex.rawValue) }
        if let weightKg { parts.append(String(format: "%.1f kg", weightKg)) }
        if let heightCm { parts.append(String(format: "%.1f cm", heightCm)) }
        return parts.isEmpty ? "No participant details entered" : parts.joined(separator: " · ")
    }
}

struct TestConfig: Codable, Equatable {
    var targetPowerW: Double? = nil
    var stepHeightCm: Double? = nil
    var durationSec: Int = 180
    var maxHeartRateBpm: Int? = nil
    var cadenceTolerancePercent: Int = 15
    var hapticBeat: Bool = true
    var soundBeat: Bool = true
}

struct HRDevice: Identifiable, Equatable {
    let id: UUID
    let name: String
    let rssi: Int
}

struct TestSummary: Equatable {
    var elapsedSec: Int = 0
    var expectedBeats: Int = 0
    var detectedSteps: Int = 0
    var compliancePercent: Int = 0
    var averageHeartRate: Int? = nil
    var peakHeartRate: Int? = nil
    var stopReason: String? = nil
}

// MARK: March engine
enum MarchPhase { case setup, active, paused, recovery, done }

struct March {
    let demo: Bool
    var spm = 60, duration = 30, limit = 0
    var phase = MarchPhase.setup
    var activeMs = 0, last = 0, nextUs = 0, prompts = 0, baseline = 0
    var hr: Int?, stamp: Int?, end: Int?, recovered: Int?
    var peak = 0, endedAt = 0
    var reason = "", plan = ""
    var load = 0.0
    var working: Bool { phase == .active || phase == .paused }
    var inSession: Bool { working || phase == .recovery }
    func fresh(_ now: Int) -> Bool { demo || (stamp.map { (0..<5000).contains(now-$0) } ?? false) }
    func ready(_ now: Int) -> Bool {
        demo || (fresh(now) && (31...240).contains(limit) && (hr ?? 0) >= 30 && (hr ?? 0) < limit)
    }
    mutating func change(_ by: Int) {
        guard working || phase == .setup else { return }
        spm = max(20,min(160,spm+by))
        if working { plan += " · \(activeMs/1000)s HR \(hr.map { String($0) } ?? "—") → \(spm)" }
    }
    mutating func start(_ now: Int) {
        guard phase == .setup, ready(now) else { return }
        baseline = demo ? 72 : (hr ?? 0)
        hr = baseline
        peak = baseline
        last = now
        nextUs = now*1000
        plan = "0s \(spm)"
        phase = .active
    }
    mutating func sample(_ value: Int, _ now: Int) {
        guard !demo, phase != .done else { return }
        if inSession, let stamp, now-stamp >= 8000 { abort("Signal lost"); return }
        stamp = now
        hr = value
        if working { peak = max(peak,value) }
        if inSession && value >= limit { abort("Heart rate reached limit"); return }
        if phase == .recovery && (60000...63000).contains(now-endedAt) {
            recovered = value
            phase = .done
        }
    }
    mutating func abort(_ why: String) {
        if inSession { phase = .done; reason = why }
    }
    mutating func recover(_ now: Int) {
        guard working else { return }
        guard fresh(now) else { abort("No fresh end reading"); return }
        phase = .recovery
        end = hr
        endedAt = now
    }
    mutating func pause(_ now: Int) {
        if phase == .active { phase = .paused; plan += " · \(activeMs/1000)s pause" }
        else if phase == .paused && ready(now) { phase = .active; last = now; nextUs = now*1000; plan += " · resume HR \(hr ?? 0)" }
    }
    mutating func tick(_ now: Int) {
        guard inSession else { return }
        if !demo && (stamp == nil || now-(stamp ?? 0) >= 8000) { abort("Signal lost"); return }
        if phase == .recovery {
            let t = now-endedAt
            if demo {
                hr = baseline + ((end ?? baseline)-baseline)*(60000-min(60000,t))/60000
                if t >= 60000 { recovered = hr; phase = .done }
            } else if t > 63000 { abort("Recovery sample unavailable") }
            return
        }
        guard phase == .active else { return }
        let elapsed = min(duration*1000,activeMs+now-last)
        if demo {
            load += (Double(spm)*0.4-load)*min(1.0,Double(elapsed-activeMs)/20000)
            hr = baseline+Int(load)
            peak = max(peak,hr ?? 0)
        }
        activeMs = elapsed
        last = now
        if elapsed >= duration*1000 { recover(now); return }
        if now*1000 >= nextUs {
            prompts += 1
            let interval = 60000000/spm
            nextUs = (now*1000-nextUs > interval/2 ? now*1000 : nextUs)+interval
        }
    }
    func observed(_ steps: Int?) -> Double? {
        guard let steps, steps >= 0, activeMs > 0 else { return nil }
        return Double(steps)*60000/Double(activeMs)
    }
}
