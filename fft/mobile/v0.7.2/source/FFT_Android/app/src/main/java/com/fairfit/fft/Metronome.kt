package com.fairfit.fft

import android.content.Context
import android.media.AudioManager
import android.media.ToneGenerator
import android.os.*

class Metronome(private val context: Context, private val onBeat: (Int) -> Unit) {
    private val handler = Handler(Looper.getMainLooper())
    private val tone = ToneGenerator(AudioManager.STREAM_MUSIC, 70)
    private var running = false
    private var beat = 0
    private var periodMs = 500.0
    private var startMs = 0L
    private var sound = true
    private var haptic = true

    private val runnable = object : Runnable {
        override fun run() {
            if (!running) return
            beat += 1
            if (sound) tone.startTone(if (beat % 4 == 1) ToneGenerator.TONE_PROP_ACK else ToneGenerator.TONE_PROP_BEEP, 45)
            if (haptic) vibrate()
            onBeat(beat)
            val next = startMs + (beat * periodMs).toLong()
            handler.postAtTime(this, next)
        }
    }

    fun start(bpm: Double, sound: Boolean, haptic: Boolean) {
        stop()
        this.sound = sound
        this.haptic = haptic
        periodMs = 60_000.0 / bpm.coerceAtLeast(1.0)
        beat = 0
        running = true
        startMs = SystemClock.uptimeMillis()
        handler.post(runnable)
    }

    fun stop() {
        running = false
        handler.removeCallbacks(runnable)
    }

    fun release() {
        stop()
        tone.release()
    }

    private fun vibrate() {
        val vibrator = if (Build.VERSION.SDK_INT >= 31) {
            context.getSystemService(VibratorManager::class.java)?.defaultVibrator
        } else {
            @Suppress("DEPRECATION") context.getSystemService(Context.VIBRATOR_SERVICE) as? Vibrator
        } ?: return
        if (!vibrator.hasVibrator()) return
        try {
            if (Build.VERSION.SDK_INT >= 26) {
                vibrator.vibrate(VibrationEffect.createOneShot(30, 90))
            } else {
                @Suppress("DEPRECATION")
                vibrator.vibrate(30)
            }
        } catch (_: SecurityException) {
            // Haptics are supplemental. Never let a vibration-permission problem
            // terminate an active FFT test.
        }
    }
}
