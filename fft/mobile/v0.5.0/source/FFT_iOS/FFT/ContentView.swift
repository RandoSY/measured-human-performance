import SwiftUI
import CoreMotion
import UIKit

private enum FFTColor {
    static let navy = Color(red: 7/255, green: 21/255, blue: 38/255)
    static let navy2 = Color(red: 13/255, green: 32/255, blue: 54/255)
    static let cyan = Color(red: 51/255, green: 215/255, blue: 232/255)
    static let teal = Color(red: 24/255, green: 169/255, blue: 160/255)
    static let ice = Color(red: 246/255, green: 250/255, blue: 253/255)
    static let muted = Color(red: 156/255, green: 177/255, blue: 198/255)
    static let pulse = Color(red: 1, green: 145/255, blue: 145/255)
    static let danger = Color(red: 1, green: 107/255, blue: 107/255)
}

struct ContentView: View {
    let changeMode: () -> Void
    @ObservedObject var controller: FFTController

    var body: some View {
        ZStack {
            FFTColor.navy.ignoresSafeArea()
            VStack(spacing: 0) {
                header
                TabView(selection: $controller.screen) {
                    HomeView(controller: controller, changeMode: changeMode).tag(AppScreen.home).tabItem { Label("Home", systemImage: "gauge.with.dots.needle.50percent") }
                    SetupView(controller: controller).tag(AppScreen.setup).tabItem { Label("Setup", systemImage: "slider.horizontal.3") }
                    SensorsView(controller: controller).tag(AppScreen.sensors).tabItem { Label("Sensors", systemImage: "sensor.tag.radiowaves.forward") }
                    TestView(controller: controller).tag(AppScreen.test).tabItem { Label("Test", systemImage: "figure.stair.stepper") }
                }
                .tint(FFTColor.cyan)
            }
            if let banner = controller.banner {
                VStack {
                    HStack(spacing: 10) {
                        Image(systemName: "info.circle.fill").foregroundStyle(FFTColor.cyan)
                        Text(banner).font(.footnote).foregroundStyle(FFTColor.ice)
                        Spacer()
                        Button { controller.banner = nil } label: { Image(systemName: "xmark") }.foregroundStyle(FFTColor.ice)
                    }
                    .padding(12).background(FFTColor.navy2).clipShape(RoundedRectangle(cornerRadius: 14)).shadow(radius: 8)
                    .padding(.horizontal, 12)
                    Spacer()
                }.padding(.top, 58)
            }
        }
    }

    private var header: some View {
        HStack {
            VStack(alignment: .leading, spacing: 0) {
                Text("FFT").font(.title2.bold()).tracking(2).foregroundStyle(FFTColor.ice)
                Text("FAIR FITNESS TESTER").font(.caption2).foregroundStyle(FFTColor.muted)
            }
            Spacer()
            if let hr = controller.heartRateBpm {
                Label("\(hr) BPM", systemImage: "heart.fill").font(.subheadline.bold()).foregroundStyle(FFTColor.pulse)
                    .padding(.horizontal, 10).padding(.vertical, 7).background(FFTColor.navy2).clipShape(Capsule())
            }
        }.padding(.horizontal, 18).padding(.vertical, 10).background(FFTColor.navy)
    }
}

private struct HomeView: View {
    @ObservedObject var controller: FFTController
    let changeMode: () -> Void
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 14) {
                Button("LIVE  ·  Change mode", action: changeMode)
                    .disabled(controller.testStatus == .running)
                    .buttonStyle(.bordered)
                SectionLabel("TEST PLAN")
                HStack(spacing: 10) {
                    MetricCard(title: "POWER", value: controller.config.targetPowerW.map { "\(Int($0.rounded())) W" } ?? "—")
                    MetricCard(title: "STEP", value: controller.config.stepHeightCm.map { String(format: "%.1f cm", $0) } ?? "—")
                    MetricCard(title: "TARGET", value: controller.metronomeBPM.map { "\(Int($0.rounded())) SPM" } ?? "—")
                }
                FFTCard {
                    Label("Power-to-cadence model", systemImage: "function").font(.headline).foregroundStyle(FFTColor.ice)
                    Text("P = m·g·h·f").font(.system(size: 28, weight: .black)).foregroundStyle(FFTColor.ice)
                    Text("One up/up/down/down pattern is one cycle. Each cue calls for one step. SPM measures steps per minute and BPM measures heartbeats per minute.").font(.subheadline).foregroundStyle(FFTColor.muted)
                    Text("Calculated cycle rate: \(controller.cycleRate.map { String(format: "%.1f cycles/min", $0) } ?? "enter weight, step height and watts")").font(.subheadline).foregroundStyle(FFTColor.ice)
                }
                FFTCard {
                    SectionLabel("PREFLIGHT")
                    ReadyLine("Profile + power + step height", ready: controller.profile.weightKg != nil && controller.config.targetPowerW != nil && controller.config.stepHeightCm != nil)
                    ReadyLine("Explicit HR stop limit", ready: controller.config.maxHeartRateBpm != nil)
                    ReadyLine("Standard BLE HR live", ready: controller.connectedDeviceName != nil && controller.heartRateBpm != nil && controller.liveHRIsFresh)
                    ReadyLine("iPhone motion sensing", ready: controller.motionAvailable)
                    ReadyLine("Motion & Fitness permission", ready: controller.motionAuthorization == .authorized)
                    if controller.motionAuthorization != .authorized {
                        Button("Enable Motion & Fitness") { controller.requestMotionAuthorization() }.buttonStyle(FFTSecondaryButton())
                    }
                }
                Button { controller.startTest() } label: {
                    Label("START FFT", systemImage: "play.fill").frame(maxWidth: .infinity).fontWeight(.black)
                }.buttonStyle(FFTPrimaryButton()).disabled(!controller.canStart).opacity(controller.canStart ? 1 : 0.45)
                Text("Safety: FFT is a fitness-test controller, not a medical device. The HR stop limit must come from your test protocol or clinician.")
                    .font(.caption).foregroundStyle(FFTColor.muted)
            }.padding(18)
        }
    }
}

private struct SetupView: View {
    @ObservedObject var controller: FFTController
    @State private var profile: UserProfile
    @State private var config: TestConfig

    init(controller: FFTController) {
        self.controller = controller
        _profile = State(initialValue: controller.profile)
        _config = State(initialValue: controller.config)
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 14) {
                SectionLabel("PARTICIPANT")
                FFTTextField("Name / ID (optional)", text: $profile.displayName)
                HStack { OptionalIntField("Age", value: $profile.ageYears); OptionalDoubleField("Height (cm)", value: $profile.heightCm) }
                Picker("Sex", selection: $profile.sex) { ForEach(Sex.allCases) { Text($0.rawValue).tag($0) } }.pickerStyle(.segmented)
                OptionalDoubleField("Weight / mass (kg)", value: $profile.weightKg)

                SectionLabel("WORK PRESCRIPTION")
                HStack { OptionalDoubleField("Target power (W)", value: $config.targetPowerW); OptionalDoubleField("Step height (cm)", value: $config.stepHeightCm) }
                DurationField(seconds: $config.durationSec)

                if let m = profile.weightKg, let h = config.stepHeightCm, let p = config.targetPowerW,
                   let c = StepPowerCalculator.cyclesPerMinute(massKg: m, stepHeightCm: h, powerW: p) {
                    FFTCard {
                        HStack {
                            VStack(alignment: .leading) { Text("CYCLE RATE").font(.caption); Text(String(format: "%.1f /min", c)).font(.title2.bold()) }
                            Spacer()
                            VStack(alignment: .trailing) { Text("TARGET SPM").font(.caption); Text("\(Int((c*4).rounded())) SPM").font(.title2.bold()).foregroundStyle(FFTColor.cyan) }
                        }.foregroundStyle(FFTColor.ice)
                    }
                }

                SectionLabel("SAFETY + COMPLIANCE")
                OptionalIntField("HR hard-stop ceiling (BPM)", value: $config.maxHeartRateBpm)
                Text("No age-predicted ceiling is inserted automatically. Enter the limit specified by the testing protocol or clinician.").font(.caption).foregroundStyle(FFTColor.muted)
                Text("Cadence tolerance: ±\(config.cadenceTolerancePercent)%").foregroundStyle(FFTColor.ice)
                Slider(value: Binding(get: { Double(config.cadenceTolerancePercent) }, set: { config.cadenceTolerancePercent = Int($0.rounded()) }), in: 5...30, step: 5).tint(FFTColor.cyan)
                Toggle("Audible metronome", isOn: $config.soundBeat).tint(FFTColor.cyan)
                Toggle("Haptic beat", isOn: $config.hapticBeat).tint(FFTColor.cyan)
                Button {
                    controller.testMetronomeSound()
                } label: {
                    Label("TEST BEEP", systemImage: "speaker.wave.2.fill")
                        .frame(maxWidth: .infinity)
                        .fontWeight(.bold)
                }.buttonStyle(FFTSecondaryButton())
                Text("While TEST BEEP is sounding, use the iPhone volume buttons to set a comfortable cue level. FFT uses the playback audio category, so the Ring/Silent switch should not mute the cue.")
                    .font(.caption)
                    .foregroundStyle(FFTColor.muted)

                Button {
                    dismissKeyboard()
                    controller.save(profile: profile, config: config)
                } label: {
                    Label("SAVE SETUP", systemImage: "checkmark.circle.fill").frame(maxWidth: .infinity).fontWeight(.bold)
                }.buttonStyle(FFTPrimaryButton())
            }.padding(18).foregroundStyle(FFTColor.ice)
        }
        .scrollDismissesKeyboard(.interactively)
        .toolbar {
            ToolbarItemGroup(placement: .keyboard) {
                Spacer()
                Button("Done") { dismissKeyboard() }
                    .fontWeight(.semibold)
            }
        }
        .onDisappear { dismissKeyboard() }
    }
}

private struct SensorsView: View {
    @ObservedObject var controller: FFTController
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 14) {
                SectionLabel("HEART RATE")
                FFTCard {
                    Text(controller.connectedDeviceName ?? "No HR sensor connected").font(.headline).foregroundStyle(FFTColor.ice)
                    Text(controller.heartRateBpm.map { "\($0) BPM" } ?? "Standard Bluetooth Heart Rate Service").foregroundStyle(controller.heartRateBpm == nil ? FFTColor.muted : FFTColor.pulse)
                    HStack(spacing: 8) {
                        Circle().fill(controller.connectedDeviceName == nil ? FFTColor.muted : FFTColor.cyan).frame(width: 8, height: 8)
                        Text(controller.hrConnectionState).font(.caption).foregroundStyle(FFTColor.muted)
                        Spacer()
                        Text(hrAgeText).font(.caption.monospacedDigit()).foregroundStyle(hrAgeColor)
                    }
                    HStack {
                        Button(controller.isScanning ? "Scanning…" : "Scan") { controller.scanHeartRate() }.buttonStyle(FFTPrimaryButton()).disabled(controller.isScanning)
                        if controller.connectedDeviceName != nil { Button("Disconnect") { controller.disconnectHeartRate() }.buttonStyle(FFTSecondaryButton()) }
                    }
                }
                if !controller.devices.isEmpty {
                    Text("NEARBY STANDARD HR DEVICES").font(.caption.bold()).foregroundStyle(FFTColor.cyan)
                    ForEach(controller.devices) { device in
                        Button { controller.connectHeartRate(id: device.id) } label: {
                            HStack {
                                Image(systemName: "heart.fill").foregroundStyle(FFTColor.pulse)
                                VStack(alignment: .leading) { Text(device.name).fontWeight(.bold); Text(device.id.uuidString).font(.caption2).foregroundStyle(FFTColor.muted) }
                                Spacer(); Text("\(device.rssi) dBm").font(.caption).foregroundStyle(FFTColor.muted)
                            }.padding(14).background(FFTColor.navy2).clipShape(RoundedRectangle(cornerRadius: 16)).foregroundStyle(FFTColor.ice)
                        }.buttonStyle(.plain)
                    }
                }

                SectionLabel("HR CONNECTION LOG")
                FFTCard {
                    if controller.hrEventLog.isEmpty {
                        Text("Connection events will appear here.").font(.caption).foregroundStyle(FFTColor.muted)
                    } else {
                        ForEach(Array(controller.hrEventLog.prefix(8).enumerated()), id: \.offset) { _, entry in
                            Text(entry).font(.caption2.monospaced()).foregroundStyle(FFTColor.muted)
                                .frame(maxWidth: .infinity, alignment: .leading)
                        }
                    }
                }

                SectionLabel("IPHONE COMPLIANCE SENSING")
                FFTCard {
                    ReadyLine("Core Motion available", ready: controller.motionAvailable)
                    ReadyLine("Apple step counter", ready: controller.stepCountingAvailable)
                    ReadyLine("Motion & Fitness access", ready: controller.motionAuthorization == .authorized)
                    if controller.motionAuthorization != .authorized {
                        Button("Enable Motion & Fitness") { controller.requestMotionAuthorization() }.buttonStyle(FFTSecondaryButton())
                    }
                    Text("For the first iPhone validation, carry the phone exactly as you did during the successful Android test. FFT uses CMPedometer as the primary step channel and retains raw iPhone motion as a fallback.").font(.caption).foregroundStyle(FFTColor.muted)
                }
                SectionLabel("POLAR COMPATIBILITY")
                Text("FFT uses the standard BLE Heart Rate Service (180D / 2A37), so Polar H10/H9 and the nRF Connect simulated HRM can be tested without a Polar-specific SDK.").font(.subheadline).foregroundStyle(FFTColor.muted)
            }.padding(18)
        }.onAppear { controller.motionAuthorization = CMPedometer.authorizationStatus() }
    }

    private var hrAgeText: String {
        guard let ms = controller.heartRateAgeMs else { return "No HR yet" }
        if ms < 1000 { return "HR age \(ms) ms" }
        return String(format: "HR age %.1f s", Double(ms) / 1000.0)
    }

    private var hrAgeColor: Color {
        guard let ms = controller.heartRateAgeMs else { return FFTColor.muted }
        if ms >= 8000 { return .red }
        if ms >= 5000 { return .orange }
        return FFTColor.cyan
    }
}

private struct TestView: View {
    @ObservedObject var controller: FFTController
    var body: some View {
        ScrollView {
            VStack(spacing: 16) {
                Text(controller.testStatus == .running ? "TEST IN PROGRESS" : "FFT TEST").font(.caption.bold()).foregroundStyle(FFTColor.cyan)
                CadenceDial(bpm: controller.metronomeBPM.map { Int($0.rounded()) }, compliance: controller.compliancePercent, running: controller.testStatus == .running)
                if controller.testStatus == .running {
                    HStack(spacing: 10) {
                        MetricCard(title: "TIME", value: formatTime(controller.elapsedSec))
                        MetricCard(title: "HEART", value: controller.heartRateBpm.map { "\($0) BPM" } ?? "—", danger: isHeartNearLimit)
                        MetricCard(title: "STEPS", value: "\(controller.detectedSteps)")
                    }
                    FFTCard {
                        Text("Compliance").font(.headline).foregroundStyle(FFTColor.ice)
                        ProgressView(value: Double(controller.compliancePercent), total: 100).tint(FFTColor.cyan)
                        Text("\(controller.compliancePercent)% · detected cadence \(controller.observedCadenceBpm.map { "\(Int($0.rounded())) SPM" } ?? "learning…")").foregroundStyle(FFTColor.cyan)
                        Text("HR hard stop: \(controller.config.maxHeartRateBpm.map(String.init) ?? "—") BPM").font(.caption).foregroundStyle(FFTColor.muted)
                        HStack {
                            Text(controller.hrConnectionState)
                            Spacer()
                            Text(testHRAgeText)
                        }
                        .font(.caption2.monospacedDigit())
                        .foregroundStyle(testHRAgeColor)
                    }
                    Button { controller.stopTest() } label: { Label("STOP TEST", systemImage: "stop.fill").frame(maxWidth: .infinity).fontWeight(.black) }
                        .buttonStyle(FFTDangerButton())
                } else if let summary = controller.summary {
                    ResultCard(status: controller.testStatus, summary: summary, tolerance: controller.config.cadenceTolerancePercent, targetBPM: controller.metronomeBPM)
                } else {
                    FFTCard { Text("Complete preflight on Home, then press START FFT.").foregroundStyle(FFTColor.muted) }
                }
            }.padding(18)
        }
    }
    private var isHeartNearLimit: Bool {
        guard let hr = controller.heartRateBpm, let limit = controller.config.maxHeartRateBpm else { return false }
        return hr >= limit - 5
    }

    private var testHRAgeText: String {
        guard let ms = controller.heartRateAgeMs else { return "HR age —" }
        if ms < 1000 { return "HR age \(ms) ms" }
        return String(format: "HR age %.1f s", Double(ms) / 1000.0)
    }

    private var testHRAgeColor: Color {
        guard let ms = controller.heartRateAgeMs else { return FFTColor.muted }
        if ms >= 8000 { return .red }
        if ms >= 5000 { return .orange }
        return FFTColor.muted
    }
}

private struct ResultCard: View {
    let status: TestStatus
    let summary: TestSummary
    let tolerance: Int
    let targetBPM: Double?
    var body: some View {
        FFTCard {
            Label(status == .completed ? "TEST COMPLETE" : "TEST STOPPED", systemImage: status == .completed ? "checkmark.seal.fill" : "exclamationmark.triangle.fill")
                .font(.title3.bold()).foregroundStyle(status == .completed ? FFTColor.cyan : FFTColor.danger)
            HStack { MetricCard(title: "DURATION", value: formatTime(summary.elapsedSec)); MetricCard(title: "COMPLIANCE", value: "\(summary.compliancePercent)%") }
            Text("Expected \(summary.expectedBeats) cues · detected \(summary.detectedSteps) steps").foregroundStyle(FFTColor.ice)
            if summary.elapsedSec > 0 { Text(String(format: "Average cadence %.1f SPM", Double(summary.detectedSteps) * 60.0 / Double(summary.elapsedSec))).foregroundStyle(FFTColor.cyan) }
            Text("Heart rate avg \(summary.averageHeartRate.map(String.init) ?? "—") BPM · peak \(summary.peakHeartRate.map(String.init) ?? "—") BPM").foregroundStyle(FFTColor.pulse)
            if let targetBPM {
                let within = summary.compliancePercent >= max(0, 100 - tolerance)
                Text("Motion cadence check: \(within ? "within configured tolerance" : "outside configured tolerance") · target \(Int(targetBPM.rounded())) SPM").font(.caption).foregroundStyle(FFTColor.muted)
            }
            if let reason = summary.stopReason { Text(reason).foregroundStyle(FFTColor.danger).fontWeight(.semibold) }
        }
    }
}

private struct CadenceDial: View {
    let bpm: Int?
    let compliance: Int
    let running: Bool
    var body: some View {
        ZStack {
            Circle().stroke(FFTColor.navy2, lineWidth: 18)
            Circle().trim(from: 0, to: running ? max(0.02, Double(compliance)/100) : 0.85).stroke(FFTColor.cyan, style: StrokeStyle(lineWidth: 18, lineCap: .round)).rotationEffect(.degrees(-90))
            VStack(spacing: 2) {
                Text(bpm.map(String.init) ?? "—").font(.system(size: 56, weight: .black, design: .rounded)).foregroundStyle(FFTColor.cyan)
                Text("TARGET · SPM").font(.caption.bold()).foregroundStyle(FFTColor.cyan)
                Text("steps per minute").font(.caption2).foregroundStyle(FFTColor.muted)
            }
        }.frame(width: 220, height: 220).padding(.vertical, 4)
    }
}

private struct MetricCard: View {
    let title: String
    let value: String
    var danger = false
    var body: some View {
        VStack(spacing: 5) {
            Text(title).font(.caption2.bold()).foregroundStyle(FFTColor.muted)
            Text(value).font(.headline.bold()).minimumScaleFactor(0.7).lineLimit(1).foregroundStyle(danger ? FFTColor.danger : (title == "HEART" ? FFTColor.pulse : (title == "TARGET" ? FFTColor.cyan : FFTColor.ice)))
        }.frame(maxWidth: .infinity).padding(.vertical, 13).background(FFTColor.navy2).clipShape(RoundedRectangle(cornerRadius: 16))
    }
}

private struct FFTCard<Content: View>: View {
    let content: Content
    init(@ViewBuilder content: () -> Content) { self.content = content() }
    var body: some View { VStack(alignment: .leading, spacing: 10) { content }.frame(maxWidth: .infinity, alignment: .leading).padding(16).background(FFTColor.navy2).clipShape(RoundedRectangle(cornerRadius: 18)) }
}

private struct SectionLabel: View {
    let text: String
    init(_ text: String) { self.text = text }
    var body: some View { Text(text).font(.caption.bold()).tracking(1).foregroundStyle(FFTColor.cyan) }
}

private struct ReadyLine: View {
    let title: String
    let ready: Bool
    init(_ title: String, ready: Bool) { self.title = title; self.ready = ready }
    var body: some View { HStack { Image(systemName: ready ? "checkmark.circle.fill" : "circle").foregroundStyle(ready ? FFTColor.cyan : FFTColor.muted); Text(title).foregroundStyle(FFTColor.ice); Spacer() } }
}

private struct FFTTextField: View {
    let title: String
    @Binding var text: String
    init(_ title: String, text: Binding<String>) { self.title = title; _text = text }
    var body: some View { TextField(title, text: $text).textFieldStyle(.plain).padding(13).background(FFTColor.navy2).clipShape(RoundedRectangle(cornerRadius: 12)).foregroundStyle(FFTColor.ice) }
}

private struct OptionalDoubleField: View {
    let title: String
    @Binding var value: Double?
    @State private var text = ""
    init(_ title: String, value: Binding<Double?>) { self.title = title; _value = value }
    var body: some View {
        FFTTextField(title, text: $text).keyboardType(.decimalPad)
            .onAppear { text = value.map { String(format: "%g", $0) } ?? "" }
            .onChange(of: text) { _, v in value = Double(v) }
    }
}

private struct OptionalIntField: View {
    let title: String
    @Binding var value: Int?
    @State private var text = ""
    init(_ title: String, value: Binding<Int?>) { self.title = title; _value = value }
    var body: some View {
        FFTTextField(title, text: $text).keyboardType(.numberPad)
            .onAppear { text = value.map(String.init) ?? "" }
            .onChange(of: text) { _, v in value = Int(v) }
    }
}

private struct DurationField: View {
    @Binding var seconds: Int
    @State private var text = ""
    var body: some View {
        FFTTextField("Test duration (minutes)", text: $text).keyboardType(.decimalPad)
            .onAppear { text = String(format: "%.1f", Double(seconds)/60) }
            .onChange(of: text) { _, v in if let m = Double(v) { seconds = min(1800, max(30, Int((m*60).rounded()))) } }
    }
}

private struct FFTPrimaryButton: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View { configuration.label.padding(.vertical, 14).padding(.horizontal, 14).background(FFTColor.cyan.opacity(configuration.isPressed ? 0.75 : 1)).foregroundStyle(FFTColor.navy).clipShape(RoundedRectangle(cornerRadius: 14)) }
}
private struct FFTSecondaryButton: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View { configuration.label.padding(.vertical, 12).padding(.horizontal, 14).background(FFTColor.navy).foregroundStyle(FFTColor.cyan).overlay(RoundedRectangle(cornerRadius: 14).stroke(FFTColor.cyan.opacity(0.6))).clipShape(RoundedRectangle(cornerRadius: 14)) }
}
private struct FFTDangerButton: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View { configuration.label.padding(.vertical, 16).background(FFTColor.danger.opacity(configuration.isPressed ? 0.75 : 1)).foregroundStyle(FFTColor.navy).clipShape(RoundedRectangle(cornerRadius: 14)) }
}

private func dismissKeyboard() {
    UIApplication.shared.sendAction(#selector(UIResponder.resignFirstResponder), to: nil, from: nil, for: nil)
}

private func formatTime(_ seconds: Int) -> String { String(format: "%d:%02d", seconds / 60, seconds % 60) }

private enum FFTMode { case choose, live, demo }

struct FFTEntry: View {
    @State private var mode: FFTMode = .choose
    var body: some View {
        ZStack {
            FFTColor.navy.ignoresSafeArea()
            switch mode {
            case .choose:
                ScrollView {
                    VStack(alignment: .leading, spacing: 18) {
                        Text("FFT").font(.system(size: 44, weight: .black)).foregroundStyle(FFTColor.cyan)
                        Text("Fair Fitness Tester").font(.title.bold())
                        Text("Choose a mode").foregroundStyle(FFTColor.muted)
                        modeButton("LIVE", "Polar or other BLE monitor", "Use your own monitor and phone motion. Setup and preflight checks apply.", .mint) { mode = .live }
                        modeButton("DEMO", "Watch a sample test", "45 seconds of simulated data. No strap, movement or permissions needed.", .cyan) { mode = .demo }
                    }.padding(20)
                }
            case .live:
                LiveSession { mode = .choose }
            case .demo:
                DemoSession { mode = .choose }
            }
        }
    }

    private func modeButton(_ title: String, _ heading: String, _ detail: String, _ tint: Color,
                            action: @escaping () -> Void) -> some View {
        Button(action: action) {
            VStack(alignment: .leading, spacing: 9) {
                Text(title).font(.headline).tracking(2).foregroundStyle(tint)
                Text(heading).font(.title3.bold())
                Text(detail).font(.subheadline).foregroundStyle(FFTColor.muted)
            }
            .multilineTextAlignment(.leading).frame(maxWidth: .infinity, alignment: .leading)
            .padding(18).background(FFTColor.navy2, in: RoundedRectangle(cornerRadius: 18))
        }.buttonStyle(.plain)
    }
}

// Lifetime of Bluetooth and motion controllers is limited to the live branch.
private struct LiveSession: View {
    let exit: () -> Void
    @StateObject private var controller = FFTController()
    @Environment(\.scenePhase) private var scenePhase
    var body: some View {
        ContentView(changeMode: {
            guard controller.testStatus != .running else { return }
            controller.disconnectHeartRate()
            exit()
        }, controller: controller)
        .onChange(of: scenePhase) { _, phase in
            if phase != .active { controller.appBecameInactive() }
        }
    }
}

// Standalone sample. No user profile, sensor input, or saved summary.
private struct DemoFrame {
    let seconds: Int
    let cues: Int
    let steps: Int
    let bpm: Int
    var recovery: Bool { seconds >= 30 }
    var done: Bool { seconds == 45 }
    var compliance: Int? { cues == 0 ? nil : (steps * 100 + cues / 2) / cues }
    var phase: String { done ? "Demo complete" : (recovery ? "Recovery" : "Stepping") }

    init(_ milliseconds: Int) {
        let t = min(45000, max(0, milliseconds))
        let s = t / 1000
        let count = min(t, 30000) * 90 / 60000
        seconds = s
        cues = count
        steps = count - (count >= 15 ? 1 : 0) - (count >= 33 ? 1 : 0)
        bpm = s >= 30 ? 117 - (s - 30) * 2 : 72 + s * 3 / 2
    }

    var note: String {
        if done { return "43 of 45 cues matched. Heart rate fell 30 BPM in 15 seconds." }
        if recovery { return "Stepping has stopped. Watch the simulated heart rate fall from 117 BPM." }
        if cues >= 33 { return "A second missed step brings the total to two." }
        if cues >= 15 { return "One step missed. Compliance rises as more cues are matched." }
        return "Watch only. Each cue calls for one footfall. Four footfalls make a cycle."
    }
}

private struct DemoSession: View {
    let exit: () -> Void
    @Environment(\.scenePhase) private var scenePhase
    @State private var elapsed = 0
    @State private var playing = true
    private var frame: DemoFrame { DemoFrame(elapsed) }

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("DEMO  •  SIMULATED DATA").font(.headline).foregroundStyle(.cyan)
            Text("No measurements saved").font(.caption)
            ScrollView {
                VStack(alignment: .leading, spacing: 12) {
                    HStack {
                        Text(frame.phase).font(.title3.bold())
                        Spacer()
                        Text("\(frame.seconds) / 45 s").monospacedDigit()
                    }
                    ProgressView(value: Double(elapsed), total: 45000).tint(.cyan)
                    HStack {
                        reading(frame.recovery ? "Avg cadence" : "Target cadence", frame.recovery ? "86" : "90", "SPM", FFTColor.cyan)
                        reading("Heart rate", String(frame.bpm), "BPM", FFTColor.pulse)
                    }
                    Text("Heart rate  •  30 s stepping + 15 s recovery").font(.caption).foregroundStyle(FFTColor.pulse)
                    DemoTrace(seconds: frame.seconds).frame(height: 78)
                    HStack {
                        reading("Steps", String(frame.steps), "of \(frame.cues) cues", FFTColor.cyan)
                        reading("Compliance", frame.compliance.map { "\($0)%" } ?? "—", "steps / cues", .cyan)
                    }
                    Text(frame.note).font(.subheadline)
                    if frame.recovery {
                        Text("Target 90 SPM  •  Average 86 SPM").font(.caption.bold()).foregroundStyle(FFTColor.cyan)
                    }
                }.padding(.vertical, 6)
            }
            HStack {
                Button("Exit demo", action: exit).buttonStyle(.bordered)
                Spacer()
                Button(frame.done ? "Replay" : (playing ? "Pause" : "Resume")) {
                    if frame.done { elapsed = 0 }
                    playing.toggle()
                }.buttonStyle(.borderedProminent)
            }.controlSize(.large).tint(.cyan)
        }
        .padding(16)
        .onChange(of: scenePhase) { _, phase in if phase != .active { playing = false } }
        .task(id: playing) {
            guard playing else { return }
            let start = ProcessInfo.processInfo.systemUptime
            let offset = elapsed
            while !Task.isCancelled && playing {
                let delta = Int((ProcessInfo.processInfo.systemUptime - start) * 1000)
                elapsed = min(45000, offset + delta)
                if elapsed >= 45000 { playing = false; return }
                do { try await Task.sleep(for: .milliseconds(100)) } catch { return }
            }
        }
    }

    private func reading(_ title: String, _ value: String, _ units: String, _ tint: Color) -> some View {
        VStack(alignment: .leading, spacing: 3) {
            Text(title).font(.caption.bold())
            Text(value).font(.largeTitle.bold()).monospacedDigit().foregroundStyle(tint)
            Text(units).font(.caption.bold()).foregroundStyle(tint)
        }
        .padding(12).frame(maxWidth: .infinity, alignment: .leading)
        .background(FFTColor.navy2, in: RoundedRectangle(cornerRadius: 14))
    }
}

private struct DemoTrace: View {
    let seconds: Int
    var body: some View {
        Canvas { context, size in
            let dx = size.width / 45
            func point(_ second: Int) -> CGPoint {
                let rate = DemoFrame(second * 1000).bpm
                return CGPoint(x: CGFloat(second) * dx, y: size.height * CGFloat(122 - rate) / 55)
            }
            var divider = Path()
            divider.move(to: CGPoint(x: dx * 30, y: 0))
            divider.addLine(to: CGPoint(x: dx * 30, y: size.height))
            context.stroke(divider, with: .color(.cyan.opacity(0.6)), lineWidth: 1)
            var path = Path()
            path.move(to: point(0))
            for second in 0...seconds { path.addLine(to: point(second)) }
            context.stroke(path, with: .color(FFTColor.pulse), lineWidth: 3)
            let tip = point(seconds)
            let dot = CGRect(x: tip.x - 4, y: tip.y - 4, width: 8, height: 8)
            context.fill(Path(ellipseIn: dot), with: .color(FFTColor.pulse))
        }.padding(.horizontal, 4)
    }
}
