import Foundation
import CoreMotion

final class MotionComplianceManager {
    var onCapabilities: ((Bool, Bool) -> Void)?
    var onStep: ((Int, Double?) -> Void)?
    var onMotionMagnitude: ((Double) -> Void)?
    var onAuthorizationChanged: (() -> Void)?
    var onError: ((String) -> Void)?

    private let pedometer = CMPedometer()
    private let motion = CMMotionManager()
    private let motionQueue: OperationQueue = {
        let q = OperationQueue()
        q.name = "FFT Motion"
        q.qualityOfService = .userInteractive
        q.maxConcurrentOperationCount = 1
        return q
    }()

    private var running = false
    private var fallbackCount = 0
    private var fallbackStepTimes: [TimeInterval] = []
    private var fallbackArmed = true
    private var lastFallbackPeak: TimeInterval = 0
    private var usePedometer = false

    var isAvailable: Bool { CMPedometer.isStepCountingAvailable() || motion.isDeviceMotionAvailable }
    var stepCountingAvailable: Bool { CMPedometer.isStepCountingAvailable() }
    var authorizationStatus: CMAuthorizationStatus { CMPedometer.authorizationStatus() }
    var authorizationText: String {
        switch authorizationStatus {
        case .authorized: return "Allowed"
        case .denied: return "Denied"
        case .restricted: return "Restricted"
        case .notDetermined: return "Not requested"
        @unknown default: return "Unknown"
        }
    }

    func publishCapabilities() { onCapabilities?(isAvailable, stepCountingAvailable) }

    func requestAuthorization() {
        guard CMPedometer.isStepCountingAvailable() else {
            onAuthorizationChanged?()
            return
        }
        let now = Date()
        pedometer.queryPedometerData(from: now.addingTimeInterval(-1), to: now) { [weak self] _, error in
            DispatchQueue.main.async {
                if let error, CMPedometer.authorizationStatus() == .denied {
                    self?.onError?("Motion access was denied. Enable Motion & Fitness for FFT in Settings.")
                }
                self?.onAuthorizationChanged?()
            }
        }
    }

    func start() {
        stop()
        running = true
        fallbackCount = 0
        fallbackStepTimes.removeAll()
        fallbackArmed = true
        lastFallbackPeak = 0
        usePedometer = CMPedometer.isStepCountingAvailable() && authorizationStatus == .authorized

        if usePedometer {
            pedometer.startUpdates(from: Date()) { [weak self] data, error in
                guard let self, self.running else { return }
                if let error {
                    DispatchQueue.main.async { self.onError?("Motion step counter error: \(error.localizedDescription)") }
                    return
                }
                guard let data else { return }
                let count = data.numberOfSteps.intValue
                let cadence = data.currentCadence.map { $0.doubleValue * 60.0 }
                DispatchQueue.main.async { self.onStep?(count, cadence) }
            }
        }

        if motion.isDeviceMotionAvailable {
            motion.deviceMotionUpdateInterval = 1.0 / 50.0
            motion.startDeviceMotionUpdates(to: motionQueue) { [weak self] sample, _ in
                guard let self, self.running, let sample else { return }
                let a = sample.userAcceleration
                let m = sqrt(a.x*a.x + a.y*a.y + a.z*a.z) * 9.80665
                DispatchQueue.main.async { self.onMotionMagnitude?(m) }
                if !self.usePedometer { self.fallbackPeak(timestamp: sample.timestamp, magnitude: m) }
            }
        }
    }

    func stop() {
        running = false
        pedometer.stopUpdates()
        motion.stopDeviceMotionUpdates()
    }

    private func fallbackPeak(timestamp: TimeInterval, magnitude: Double) {
        // iOS fallback mirrors the Android hysteresis/refractory detector.
        // userAcceleration is converted to m/s², hence thresholds scale by g.
        if magnitude < 6.4 { fallbackArmed = true }
        let refractory = 0.260
        if fallbackArmed && magnitude >= 14.2 && (lastFallbackPeak == 0 || timestamp - lastFallbackPeak >= refractory) {
            fallbackArmed = false
            lastFallbackPeak = timestamp
            fallbackCount += 1
            fallbackStepTimes.append(timestamp)
            if fallbackStepTimes.count > 8 { fallbackStepTimes.removeFirst() }
            let cadence = cadenceFromFallbackTimes()
            DispatchQueue.main.async { [weak self] in self?.onStep?(self?.fallbackCount ?? 0, cadence) }
        }
    }

    private func cadenceFromFallbackTimes() -> Double? {
        guard fallbackStepTimes.count >= 3, let first = fallbackStepTimes.first, let last = fallbackStepTimes.last else { return nil }
        let seconds = last - first
        guard seconds > 0 else { return nil }
        return 60.0 * Double(fallbackStepTimes.count - 1) / seconds
    }
}
