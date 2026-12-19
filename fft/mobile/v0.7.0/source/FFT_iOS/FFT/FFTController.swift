import Foundation
import Combine
import CoreMotion
import UIKit

final class FFTController: ObservableObject {
    @Published var screen: AppScreen = .home
    @Published var profile: UserProfile
    @Published var config: TestConfig
    @Published var isScanning = false
    @Published var devices: [HRDevice] = []
    @Published var connectedDeviceName: String? = nil
    @Published var hrConnectionState: String = "Initializing Bluetooth"
    @Published var hrEventLog: [String] = []
    @Published var heartRateBpm: Int? = nil
    @Published var heartRateAgeMs: Int? = nil
    @Published var motionAvailable = false
    @Published var stepCountingAvailable = false
    @Published var motionAuthorization = CMAuthorizationStatus.notDetermined
    @Published var detectedSteps = 0
    @Published var observedCadenceBpm: Double? = nil
    @Published var testStatus: TestStatus = .idle
    @Published var elapsedSec = 0
    @Published var expectedBeats = 0
    @Published var compliancePercent = 0
    @Published var summary: TestSummary? = nil
    @Published var banner: String? = nil

    private let store = ProfileStore()
    private let hr = HeartRateManager()
    private let motion = MotionComplianceManager()
    private let metronome = Metronome()
    private var lastHRAt: Date? = nil
    private var startedAt: Date? = nil
    private var heartRates: [Int] = []
    private var tickTimer: DispatchSourceTimer?
    private var hrAgeTimer: DispatchSourceTimer?

    init() {
        profile = store.loadProfile()
        config = store.loadConfig()
        wireManagers()
        motion.publishCapabilities()
        motionAuthorization = motion.authorizationStatus
        startHRAgeTimer()
    }

    var cycleRate: Double? {
        guard let m = profile.weightKg, let h = config.stepHeightCm, let p = config.targetPowerW else { return nil }
        return StepPowerCalculator.cyclesPerMinute(massKg: m, stepHeightCm: h, powerW: p)
    }

    var metronomeBPM: Double? {
        guard let m = profile.weightKg, let h = config.stepHeightCm, let p = config.targetPowerW else { return nil }
        return StepPowerCalculator.metronomeBPM(massKg: m, stepHeightCm: h, powerW: p)
    }

    var liveHRIsFresh: Bool {
        guard let lastHRAt else { return false }
        return Date().timeIntervalSince(lastHRAt) < 5
    }

    var canStart: Bool {
        guard profile.weightKg != nil, config.stepHeightCm != nil, config.targetPowerW != nil,
              let ceiling = config.maxHeartRateBpm, connectedDeviceName != nil,
              let hrBpm = heartRateBpm, liveHRIsFresh, hrBpm < ceiling,
              motionAvailable, motionAuthorization == .authorized,
              testStatus != .running else { return false }
        return true
    }

    func save(profile: UserProfile, config: TestConfig) {
        self.profile = profile
        self.config = config
        store.save(profile: profile, config: config)
        banner = "Settings saved."
    }

    func requestMotionAuthorization() { motion.requestAuthorization() }
    func scanHeartRate() { hr.scan() }
    func connectHeartRate(id: UUID) { hr.connect(id: id) }
    func disconnectHeartRate() { hr.disconnect() }
    func testMetronomeSound() { metronome.testSound() }

    func startTest() {
        motionAuthorization = motion.authorizationStatus
        guard canStart else {
            banner = "Preflight incomplete: setup, live HR, and Motion & Fitness access are required."
            return
        }
        guard let bpm = metronomeBPM else { return }
        guard (40...240).contains(bpm) else {
            banner = "Target cadence \(Int(bpm.rounded())) SPM is outside the supported 40–240 SPM range. Adjust power or step height."
            return
        }
        guard let currentHR = heartRateBpm, let ceiling = config.maxHeartRateBpm, currentHR < ceiling else {
            banner = "Cannot start: current heart rate is at or above the configured HR stop limit."
            return
        }

        heartRates.removeAll()
        heartRates.append(currentHR)
        startedAt = Date()
        elapsedSec = 0
        expectedBeats = 0
        detectedSteps = 0
        observedCadenceBpm = nil
        compliancePercent = 100
        summary = nil
        banner = nil
        testStatus = .running
        screen = .test
        UIApplication.shared.isIdleTimerDisabled = true

        motion.start()
        metronome.start(bpm: bpm, sound: config.soundBeat, haptic: config.hapticBeat)
        startTickTimer()
    }

    func stopTest(reason: String = "Stopped by operator") { finishTest(status: .stopped, reason: reason) }

    func appBecameInactive() {
        if testStatus == .running { finishTest(status: .stopped, reason: "Safety stop: FFT left the foreground") }
    }

    private func wireManagers() {
        hr.onScanning = { [weak self] in self?.isScanning = $0 }
        hr.onDevices = { [weak self] in self?.devices = $0 }
        hr.onState = { [weak self] state in self?.hrConnectionState = state }
        hr.onEvent = { [weak self] message in self?.appendHREvent(message) }
        hr.onConnection = { [weak self] name in
            guard let self else { return }
            self.connectedDeviceName = name
            if name == nil {
                self.heartRateBpm = nil
                if self.testStatus == .running { self.finishTest(status: .stopped, reason: "Safety stop: HR sensor disconnected") }
            }
        }
        hr.onHeartRate = { [weak self] bpm in
            guard let self else { return }
            self.lastHRAt = Date()
            self.heartRateAgeMs = 0
            self.heartRateBpm = bpm
            if self.testStatus == .running { self.heartRates.append(bpm) }
            if self.testStatus == .running, let ceiling = self.config.maxHeartRateBpm, bpm >= ceiling {
                self.finishTest(status: .stopped, reason: "Safety stop: heart rate reached \(bpm) BPM (limit \(ceiling) BPM)")
            }
        }
        hr.onError = { [weak self] in self?.banner = $0 }

        motion.onCapabilities = { [weak self] available, stepCounter in
            self?.motionAvailable = available
            self?.stepCountingAvailable = stepCounter
        }
        motion.onAuthorizationChanged = { [weak self] in self?.motionAuthorization = self?.motion.authorizationStatus ?? .notDetermined }
        motion.onStep = { [weak self] count, cadence in
            guard let self else { return }
            self.detectedSteps = count
            self.observedCadenceBpm = cadence
            self.compliancePercent = self.calculateCompliance()
        }
        motion.onError = { [weak self] message in self?.banner = message }
        metronome.onBeat = { [weak self] beat in
            if self?.testStatus == .running { self?.expectedBeats = beat }
        }
        metronome.onError = { [weak self] message in
            self?.banner = message
        }
    }


    private func appendHREvent(_ message: String) {
        let formatter = DateFormatter()
        formatter.dateFormat = "HH:mm:ss"
        hrEventLog.insert("\(formatter.string(from: Date()))  \(message)", at: 0)
        if hrEventLog.count > 24 { hrEventLog.removeLast(hrEventLog.count - 24) }
    }

    private func startHRAgeTimer() {
        hrAgeTimer?.cancel()
        let timer = DispatchSource.makeTimerSource(queue: .main)
        timer.schedule(deadline: .now(), repeating: .milliseconds(250), leeway: .milliseconds(50))
        timer.setEventHandler { [weak self] in
            guard let self else { return }
            if let lastHRAt = self.lastHRAt {
                self.heartRateAgeMs = max(0, Int(Date().timeIntervalSince(lastHRAt) * 1000))
            } else {
                self.heartRateAgeMs = nil
            }
        }
        hrAgeTimer = timer
        timer.resume()
    }

    private func startTickTimer() {
        tickTimer?.cancel()
        let timer = DispatchSource.makeTimerSource(queue: .main)
        timer.schedule(deadline: .now(), repeating: .milliseconds(250), leeway: .milliseconds(20))
        timer.setEventHandler { [weak self] in self?.tick() }
        tickTimer = timer
        timer.resume()
    }

    private func tick() {
        guard testStatus == .running, let startedAt else { return }
        elapsedSec = Int(Date().timeIntervalSince(startedAt))
        if let lastHRAt {
            heartRateAgeMs = Int(Date().timeIntervalSince(lastHRAt) * 1000)
            if Date().timeIntervalSince(lastHRAt) > 8 {
                finishTest(status: .stopped, reason: "Safety stop: heart-rate signal lost for more than 8 seconds")
                return
            }
        }
        compliancePercent = calculateCompliance()
        if elapsedSec >= config.durationSec { finishTest(status: .completed, reason: nil) }
    }

    private func finishTest(status: TestStatus, reason: String?) {
        guard testStatus == .running else { return }
        metronome.stop()
        motion.stop()
        tickTimer?.cancel()
        tickTimer = nil
        UIApplication.shared.isIdleTimerDisabled = false

        let elapsed = startedAt.map { Int(Date().timeIntervalSince($0)) } ?? elapsedSec
        let avg = heartRates.isEmpty ? nil : Int((Double(heartRates.reduce(0, +)) / Double(heartRates.count)).rounded())
        let peak = heartRates.max()
        let sum = TestSummary(elapsedSec: elapsed,
                              expectedBeats: expectedBeats,
                              detectedSteps: detectedSteps,
                              compliancePercent: calculateCompliance(),
                              averageHeartRate: avg,
                              peakHeartRate: peak,
                              stopReason: reason)
        elapsedSec = elapsed
        summary = sum
        testStatus = status
        banner = reason
    }

    private func calculateCompliance() -> Int {
        guard expectedBeats >= 4 else { return 100 }
        let expected = Double(expectedBeats)
        let observed = Double(detectedSteps)
        let countScore = max(0, min(100, 100 * (1 - abs(observed - expected) / expected)))
        let cadenceScore: Double
        if let target = metronomeBPM, let observedCadenceBpm {
            cadenceScore = max(0, min(100, 100 * (1 - abs(observedCadenceBpm - target) / target)))
        } else {
            cadenceScore = countScore
        }
        return Int((0.65 * countScore + 0.35 * cadenceScore).rounded())
    }
}
