package com.fairfit.fft

// Deterministic, display-only example. No sensor, participant or storage dependencies.
class DemoFrame(milliseconds: Long) {
    val time = milliseconds.coerceIn(0L, 45000L)
    val seconds = (time / 1000).toInt()
    val done = time == 45000L
    val recovery = time >= 30000L
    val cues = (time.coerceAtMost(30000) * 90 / 60000).toInt()
    val steps = cues - (if (cues >= 15) 1 else 0) - (if (cues >= 33) 1 else 0)
    val compliance = if (cues == 0) null else (steps * 100 + cues / 2) / cues
    val bpm = if (recovery) 117 - (seconds - 30) * 2 else 72 + seconds * 3 / 2
    val phase = when {
        done -> "Demo complete"
        recovery -> "Recovery"
        else -> "Stepping"
    }
    val note = when {
        done -> "43 of 45 prompts matched. Heart rate fell 30 BPM in 15 seconds."
        recovery -> "Stepping has stopped. Watch the simulated heart rate fall from 117 BPM."
        cues >= 33 -> "A second missed step brings the total to two."
        cues >= 15 -> "One step missed. Compliance rises as more prompts are matched."
        else -> "Watch only. Each cadence prompt calls for one footfall. Four footfalls make a cycle."
    }
}
