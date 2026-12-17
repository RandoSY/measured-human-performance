package com.fairfit.fft

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.core.content.ContextCompat
import com.fairfit.fft.ble.BleHeartRateClient
import com.fairfit.fft.imu.ImuComplianceMonitor
import kotlin.math.abs
import kotlin.math.roundToInt

class FftController(private val context: Context) : BleHeartRateClient.Listener, ImuComplianceMonitor.Listener {
    private val store = ProfileStore(context)
    private val main = Handler(Looper.getMainLooper())
    private val ble = BleHeartRateClient(context, this)
    private val imu = ImuComplianceMonitor(context, this)
    private val metronome = Metronome(context) { beat -> onMetronomeBeat(beat) }

    var uiState by mutableStateOf(FftUiState(profile = store.loadProfile(), config = store.loadConfig()))
        private set

    private var lastHrAt = 0L
    private var startedAt = 0L
    private val heartRates = mutableListOf<Int>()
    private var motionMagnitude = 0f

    init {
        refreshPermissions()
        imu.publishCapabilities()
    }

    val cadence: Double?
        get() {
            val m = uiState.profile.weightKg ?: return null
            val h = uiState.config.stepHeightCm ?: return null
            val p = uiState.config.targetPowerW ?: return null
            return runCatching { StepPowerCalculator.cyclesPerMinute(m, h, p) }.getOrNull()
        }

    val metronomeBpm: Double? get() = cadence?.times(StepPowerCalculator.BEATS_PER_CYCLE)

    val canStart: Boolean
        get() = uiState.profile.weightKg != null && uiState.config.stepHeightCm != null &&
            uiState.config.targetPowerW != null && uiState.config.maxHeartRateBpm != null &&
            uiState.connectedDeviceName != null && uiState.heartRateBpm != null &&
            lastHrAt != 0L && (SystemClock.elapsedRealtime() - lastHrAt) < 5_000 &&
            uiState.heartRateBpm!! < uiState.config.maxHeartRateBpm!! && uiState.imuAvailable &&
            (!uiState.stepDetectorAvailable || uiState.activityPermissionGranted) &&
            uiState.testStatus != TestStatus.RUNNING

    fun refreshPermissions() {
        val bleGranted = if (Build.VERSION.SDK_INT >= 31) {
            ContextCompat.checkSelfPermission(context, Manifest.permission.BLUETOOTH_SCAN) == PackageManager.PERMISSION_GRANTED &&
                ContextCompat.checkSelfPermission(context, Manifest.permission.BLUETOOTH_CONNECT) == PackageManager.PERMISSION_GRANTED
        } else {
            ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
        }
        val activity = if (Build.VERSION.SDK_INT >= 29) {
            ContextCompat.checkSelfPermission(context, Manifest.permission.ACTIVITY_RECOGNITION) == PackageManager.PERMISSION_GRANTED
        } else true
        uiState = uiState.copy(blePermissionGranted = bleGranted, activityPermissionGranted = activity)
    }

    fun navigate(screen: Screen) { uiState = uiState.copy(screen = screen, banner = null) }
    fun setBanner(message: String?) { uiState = uiState.copy(banner = message) }

    fun saveSettings(profile: UserProfile, config: TestConfig) {
        store.save(profile, config)
        uiState = uiState.copy(profile = profile, config = config, banner = "Settings saved.")
    }

    fun scan() {
        refreshPermissions()
        if (!uiState.blePermissionGranted) {
            uiState = uiState.copy(banner = "Nearby-device permission is required to scan for your HR strap.")
            return
        }
        ble.startScan()
    }

    fun connect(address: String) { ble.connect(address) }
    fun disconnect() { ble.disconnect() }

    fun startTest() {
        if (!canStart) {
            uiState = uiState.copy(
                banner = "Preflight incomplete: profile, test settings, live HR, motion sensor, and required motion permission are required."
            )
            return
        }
        val bpm = metronomeBpm ?: return
        val currentHr = uiState.heartRateBpm ?: return
        val ceiling = uiState.config.maxHeartRateBpm ?: return
        if (currentHr >= ceiling) {
            uiState = uiState.copy(banner = "Cannot start: current HR $currentHr BPM is at/above the configured ceiling $ceiling BPM.")
            return
        }
        if (bpm !in 40.0..240.0) {
            uiState = uiState.copy(banner = "Target cadence ${bpm.roundToInt()} SPM is outside the supported 40–240 SPM range. Adjust power or step height.")
            return
        }
        heartRates.clear()
        uiState.heartRateBpm?.let { heartRates.add(it) }
        startedAt = SystemClock.elapsedRealtime()
        uiState = uiState.copy(
            screen = Screen.TEST,
            testStatus = TestStatus.RUNNING,
            elapsedSec = 0,
            expectedBeats = 0,
            detectedSteps = 0,
            compliancePercent = 100,
            summary = null,
            banner = null,
        )
        imu.start()
        metronome.start(bpm, uiState.config.soundBeat, uiState.config.hapticBeat)
        main.post(tick)
    }

    fun stopTest(reason: String = "Stopped by operator") = finishTest(TestStatus.STOPPED, reason)

    private val tick = object : Runnable {
        override fun run() {
            if (uiState.testStatus != TestStatus.RUNNING) return
            val elapsed = ((SystemClock.elapsedRealtime() - startedAt) / 1000L).toInt()
            val hrAge = if (lastHrAt == 0L) Long.MAX_VALUE else SystemClock.elapsedRealtime() - lastHrAt
            val compliance = calculateCompliance()
            uiState = uiState.copy(elapsedSec = elapsed, heartRateAgeMs = hrAge, compliancePercent = compliance)

            if (hrAge > 8_000) {
                finishTest(TestStatus.STOPPED, "Safety stop: heart-rate signal lost for more than 8 seconds")
                return
            }
            if (elapsed >= uiState.config.durationSec) {
                finishTest(TestStatus.COMPLETED, null)
                return
            }
            main.postDelayed(this, 250)
        }
    }

    private fun finishTest(status: TestStatus, reason: String?) {
        if (uiState.testStatus != TestStatus.RUNNING) return
        metronome.stop()
        imu.stop()
        main.removeCallbacks(tick)
        val elapsed = ((SystemClock.elapsedRealtime() - startedAt) / 1000L).toInt()
        val avg = if (heartRates.isEmpty()) null else heartRates.average().roundToInt()
        val peak = heartRates.maxOrNull()
        val summary = TestSummary(
            elapsedSec = elapsed,
            expectedBeats = uiState.expectedBeats,
            detectedSteps = uiState.detectedSteps,
            compliancePercent = calculateCompliance(),
            averageHeartRate = avg,
            peakHeartRate = peak,
            stopReason = reason,
        )
        uiState = uiState.copy(testStatus = status, elapsedSec = elapsed, summary = summary, banner = reason)
    }

    private fun calculateCompliance(): Int {
        val expected = uiState.expectedBeats
        if (expected < 4) return 100
        val observed = uiState.detectedSteps
        // Primary compliance check uses detected footfall count vs 4-beat cue count.
        val countScore = (100.0 * (1.0 - abs(observed - expected).toDouble() / expected)).coerceIn(0.0, 100.0)
        val target = metronomeBpm
        val observedCadence = uiState.observedCadenceBpm
        val cadenceScore = if (target != null && observedCadence != null) {
            (100.0 * (1.0 - abs(observedCadence - target) / target)).coerceIn(0.0, 100.0)
        } else countScore
        return (0.65 * countScore + 0.35 * cadenceScore).roundToInt()
    }

    private fun onMetronomeBeat(beat: Int) {
        if (uiState.testStatus == TestStatus.RUNNING) uiState = uiState.copy(expectedBeats = beat)
    }

    override fun onScanState(scanning: Boolean) { uiState = uiState.copy(isScanning = scanning) }
    override fun onDevices(devices: List<BleDeviceUi>) { uiState = uiState.copy(devices = devices) }
    override fun onConnection(name: String?) {
        uiState = uiState.copy(connectedDeviceName = name, heartRateBpm = if (name == null) null else uiState.heartRateBpm)
        if (name == null && uiState.testStatus == TestStatus.RUNNING) finishTest(TestStatus.STOPPED, "Safety stop: HR sensor disconnected")
    }
    override fun onHeartRate(bpm: Int) {
        lastHrAt = SystemClock.elapsedRealtime()
        if (uiState.testStatus == TestStatus.RUNNING) heartRates.add(bpm)
        uiState = uiState.copy(heartRateBpm = bpm, heartRateAgeMs = 0)
        val ceiling = uiState.config.maxHeartRateBpm
        if (uiState.testStatus == TestStatus.RUNNING && ceiling != null && bpm >= ceiling) {
            finishTest(TestStatus.STOPPED, "Safety stop: heart rate reached $bpm BPM (limit $ceiling BPM)")
        }
    }
    override fun onError(message: String) { uiState = uiState.copy(banner = message) }

    override fun onCapabilities(linearAcceleration: Boolean, stepDetector: Boolean) {
        uiState = uiState.copy(imuAvailable = linearAcceleration, stepDetectorAvailable = stepDetector)
    }
    override fun onStep(stepCount: Int, observedCadenceBpm: Double?) {
        uiState = uiState.copy(detectedSteps = stepCount, observedCadenceBpm = observedCadenceBpm, compliancePercent = calculateCompliance())
    }
    override fun onMotionMagnitude(magnitude: Float) { motionMagnitude = magnitude }

    fun release() {
        ble.stopScan()
        metronome.release()
        imu.stop()
        ble.disconnect()
        main.removeCallbacksAndMessages(null)
    }
}
