package com.fairfit.fft

import kotlin.math.roundToInt

object StepPowerCalculator {
    const val G = 9.80665
    const val BEATS_PER_CYCLE = 4

    /**
     * Idealized external mechanical power for repeated step ascent:
     * P = m g h f, where f is completed ascent cycles per second.
     * Descent work and metabolic efficiency are intentionally not included.
     */
    fun cyclesPerMinute(massKg: Double, stepHeightCm: Double, powerW: Double): Double {
        require(massKg > 0 && stepHeightCm > 0 && powerW > 0)
        val hM = stepHeightCm / 100.0
        return 60.0 * powerW / (massKg * G * hM)
    }

    fun metronomeBpm(massKg: Double, stepHeightCm: Double, powerW: Double): Double =
        cyclesPerMinute(massKg, stepHeightCm, powerW) * BEATS_PER_CYCLE

    fun workPerCycleJ(massKg: Double, stepHeightCm: Double): Double =
        massKg * G * (stepHeightCm / 100.0)

    fun expectedBeats(durationSec: Int, metronomeBpm: Double): Int =
        (durationSec * metronomeBpm / 60.0).roundToInt()
}
