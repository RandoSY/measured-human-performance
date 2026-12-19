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


// Research-only candidate model. Never used by the Live controller.
data class BccCase(val label: String, val massKg: Double, val heightCm: Double,
                   val waistCm: Double, val leanKg: Double) {
    val whtr get() = waistCm / heightCm
}
data class BccResult(val factor: Double, val baselineW: Double, val adjustedW: Double,
                     val baselineSpm: Double, val adjustedSpm: Double) {
    fun csv(case: BccCase, riseCm: Double, corrected: Boolean): String {
        val header = "synthetic_case,mass_kg,height_cm,waist_cm,lean_kg,whtr,rise_cm,method,correction_factor,baseline_w,adjusted_w,baseline_spm,adjusted_spm,selected_model"
        val row = java.lang.String.format(java.util.Locale.US,
            "%s,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,bcc_reference_0.8_reduction_only,%.6f,%.6f,%.6f,%.6f,%.6f,%s",
            case.label, case.massKg, case.heightCm, case.waistCm, case.leanKg, case.whtr,
            riseCm, factor, baselineW, adjustedW, baselineSpm, adjustedSpm, if (corrected) "bcc" else "standard")
        return "$header\n$row\n"
    }
}
object BccResearch {
    // Fictional cases: lean mass is assumed independently, NOT inferred from WHtR.
    val cases = listOf(BccCase("A",90.0,175.0,82.0,72.0),
        BccCase("B",90.0,175.0,110.0,54.0),
        BccCase("C",60.0,160.0,85.0,36.0))
    const val referenceLeanFraction = 0.8
    fun compare(massKg: Double, leanKg: Double, riseCm: Double, baselineW: Double): BccResult? {
        if (!listOf(massKg, leanKg, riseCm, baselineW).all { it.isFinite() && it > 0 } ||
            leanKg > massKg) return null
        val factor = (leanKg / massKg / referenceLeanFraction).coerceAtMost(1.0)
        val adjustedW = baselineW * factor
        if (factor <= 0 || adjustedW <= 0) return null
        val standard = StepPowerCalculator.metronomeBpm(massKg, riseCm, baselineW)
        val adjusted = StepPowerCalculator.metronomeBpm(massKg, riseCm, adjustedW)
        if (!standard.isFinite() || !adjusted.isFinite()) return null
        return BccResult(factor, baselineW, adjustedW, standard, adjusted)
    }
}
