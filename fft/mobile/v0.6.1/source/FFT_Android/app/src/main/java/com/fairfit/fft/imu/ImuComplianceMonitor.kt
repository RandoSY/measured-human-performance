package com.fairfit.fft.imu

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import android.os.Build
import android.os.Handler
import android.os.Looper
import androidx.core.content.ContextCompat
import kotlin.math.sqrt

/**
 * Compliance monitor, not a biomechanical measurement instrument.
 * Uses TYPE_STEP_DETECTOR when available and linear acceleration as a fallback/activity check.
 */
class ImuComplianceMonitor(
    context: Context,
    private val listener: Listener,
) : SensorEventListener {
    interface Listener {
        fun onCapabilities(linearAcceleration: Boolean, stepDetector: Boolean)
        fun onStep(stepCount: Int, observedCadenceBpm: Double?)
        fun onMotionMagnitude(magnitude: Float)
    }

    private val appContext = context.applicationContext
    private val manager = appContext.getSystemService(SensorManager::class.java)
    private val linear = manager?.getDefaultSensor(Sensor.TYPE_LINEAR_ACCELERATION)
    private val accelerometer = manager?.getDefaultSensor(Sensor.TYPE_ACCELEROMETER)
    private val stepDetector = manager?.getDefaultSensor(Sensor.TYPE_STEP_DETECTOR)
    private val main = Handler(Looper.getMainLooper())
    private val stepTimes = ArrayDeque<Long>()
    private var count = 0
    private var running = false
    private val gravity = FloatArray(3)
    private var lastFallbackPeakNs = 0L
    private var fallbackArmed = true
    private var usingStepDetector = false

    fun publishCapabilities() = listener.onCapabilities(linear != null || accelerometer != null, stepDetector != null)

    fun start() {
        stop()
        count = 0
        stepTimes.clear()
        lastFallbackPeakNs = 0L
        fallbackArmed = true
        running = true

        usingStepDetector = stepDetector != null && hasActivityRecognitionPermission()
        if (usingStepDetector) {
            stepDetector?.let { manager?.registerListener(this, it, SensorManager.SENSOR_DELAY_GAME) }
        }
        (linear ?: accelerometer)?.let { manager?.registerListener(this, it, SensorManager.SENSOR_DELAY_GAME) }
    }

    fun stop() {
        running = false
        manager?.unregisterListener(this)
    }

    override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) = Unit

    override fun onSensorChanged(event: SensorEvent) {
        if (!running) return
        when (event.sensor.type) {
            Sensor.TYPE_STEP_DETECTOR -> {
                count += 1
                val now = event.timestamp
                stepTimes.addLast(now)
                while (stepTimes.size > 8) stepTimes.removeFirst()
                val cadence = cadenceFromTimes()
                main.post { listener.onStep(count, cadence) }
            }
            Sensor.TYPE_LINEAR_ACCELERATION -> {
                val m = magnitude(event.values[0], event.values[1], event.values[2])
                if (!usingStepDetector) fallbackPeak(event.timestamp, m)
                main.post { listener.onMotionMagnitude(m) }
            }
            Sensor.TYPE_ACCELEROMETER -> {
                // Low-pass estimate of gravity, then subtract it.
                val alpha = 0.8f
                for (i in 0..2) gravity[i] = alpha * gravity[i] + (1f - alpha) * event.values[i]
                val x = event.values[0] - gravity[0]
                val y = event.values[1] - gravity[1]
                val z = event.values[2] - gravity[2]
                val m = magnitude(x, y, z)
                if (!usingStepDetector) fallbackPeak(event.timestamp, m)
                main.post { listener.onMotionMagnitude(m) }
            }
        }
    }


    private fun hasActivityRecognitionPermission(): Boolean {
        return Build.VERSION.SDK_INT < 29 ||
            ContextCompat.checkSelfPermission(
                appContext,
                Manifest.permission.ACTIVITY_RECOGNITION,
            ) == PackageManager.PERMISSION_GRANTED
    }

    private fun fallbackPeak(timestampNs: Long, magnitude: Float) {
        // Conservative fallback for phones without TYPE_STEP_DETECTOR.
        // Hysteresis + refractory period reduces double-counting from one footfall.
        if (magnitude < 0.65f) fallbackArmed = true
        val refractoryNs = 260_000_000L
        if (fallbackArmed && magnitude >= 1.45f && (lastFallbackPeakNs == 0L || timestampNs - lastFallbackPeakNs >= refractoryNs)) {
            fallbackArmed = false
            lastFallbackPeakNs = timestampNs
            count += 1
            stepTimes.addLast(timestampNs)
            while (stepTimes.size > 8) stepTimes.removeFirst()
            val cadence = cadenceFromTimes()
            main.post { listener.onStep(count, cadence) }
        }
    }

    private fun cadenceFromTimes(): Double? {
        if (stepTimes.size < 3) return null
        val first = stepTimes.first()
        val last = stepTimes.last()
        val intervals = stepTimes.size - 1
        val sec = (last - first) / 1_000_000_000.0
        if (sec <= 0) return null
        return 60.0 * intervals / sec
    }

    private fun magnitude(x: Float, y: Float, z: Float): Float = sqrt(x*x + y*y + z*z)
}
