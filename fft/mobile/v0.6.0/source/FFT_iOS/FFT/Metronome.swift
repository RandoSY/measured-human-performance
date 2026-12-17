import Foundation
import AVFoundation
import UIKit

final class Metronome {
    var onBeat: ((Int) -> Void)?
    var onError: ((String) -> Void)?

    private var timer: DispatchSourceTimer?
    private var beat = 0
    private var downbeatPlayer: AVAudioPlayer?
    private var tickPlayer: AVAudioPlayer?
    private let haptic = UIImpactFeedbackGenerator(style: .light)
    private var soundEnabled = true
    private var hapticEnabled = true
    private var audioFaultReported = false

    init() {
        loadPlayers()
    }

    private func loadPlayers() {
        do {
            guard let downbeatURL = Bundle.main.url(forResource: "downbeat", withExtension: "wav") else {
                throw NSError(domain: "FFT.Audio", code: 1,
                              userInfo: [NSLocalizedDescriptionKey: "downbeat.wav is missing from the app bundle"])
            }
            guard let tickURL = Bundle.main.url(forResource: "tick", withExtension: "wav") else {
                throw NSError(domain: "FFT.Audio", code: 2,
                              userInfo: [NSLocalizedDescriptionKey: "tick.wav is missing from the app bundle"])
            }

            downbeatPlayer = try AVAudioPlayer(contentsOf: downbeatURL)
            tickPlayer = try AVAudioPlayer(contentsOf: tickURL)

            downbeatPlayer?.volume = 1.0
            tickPlayer?.volume = 1.0
            downbeatPlayer?.prepareToPlay()
            tickPlayer?.prepareToPlay()
        } catch {
            reportAudioError("Metronome audio could not be loaded: \(error.localizedDescription)")
        }
    }

    @discardableResult
    private func activateAudioSession() -> Bool {
        do {
            let session = AVAudioSession.sharedInstance()
            // Playback intentionally ignores the Ring/Silent switch. No mixing option is
            // used here so the FFT cue is not attenuated by another app's audio.
            try session.setCategory(.playback, mode: .default, options: [])
            try session.setActive(true)
            return true
        } catch {
            reportAudioError("iPhone audio session failed: \(error.localizedDescription)")
            return false
        }
    }

    func testSound() {
        audioFaultReported = false
        guard activateAudioSession() else { return }
        guard let player = downbeatPlayer else {
            reportAudioError("Metronome sound is unavailable. Check that downbeat.wav is included in the FFT target.")
            return
        }
        player.volume = 1.0
        player.currentTime = 0
        if !player.play() {
            reportAudioError("The iPhone audio player refused to start. Raise media volume and try TEST BEEP again.")
        }
    }

    func start(bpm: Double, sound: Bool, haptic: Bool) {
        stop()
        soundEnabled = sound
        hapticEnabled = haptic
        audioFaultReported = false
        beat = 0

        if soundEnabled {
            soundEnabled = activateAudioSession()
        }
        if hapticEnabled { self.haptic.prepare() }

        let interval = 60.0 / max(1.0, bpm)
        let timer = DispatchSource.makeTimerSource(queue: .main)
        timer.schedule(deadline: .now(), repeating: interval, leeway: .milliseconds(2))
        timer.setEventHandler { [weak self] in self?.fireBeat() }
        self.timer = timer
        timer.resume()
    }

    func stop() {
        timer?.setEventHandler {}
        timer?.cancel()
        timer = nil
        beat = 0
    }

    private func fireBeat() {
        beat += 1
        if soundEnabled {
            let player = (beat % 4 == 1) ? downbeatPlayer : tickPlayer
            if let player {
                player.volume = 1.0
                player.currentTime = 0
                if !player.play() {
                    reportAudioError("Metronome audio failed to play. The FFT test continues; haptic pacing remains available.")
                }
            } else {
                reportAudioError("Metronome audio resource is unavailable. The FFT test continues; haptic pacing remains available.")
            }
        }
        if hapticEnabled {
            haptic.impactOccurred(intensity: beat % 4 == 1 ? 1.0 : 0.55)
            haptic.prepare()
        }
        onBeat?(beat)
    }

    private func reportAudioError(_ message: String) {
        guard !audioFaultReported else { return }
        audioFaultReported = true
        DispatchQueue.main.async { [weak self] in self?.onError?(message) }
    }
}
