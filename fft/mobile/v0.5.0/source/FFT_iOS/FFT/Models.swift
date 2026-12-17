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
