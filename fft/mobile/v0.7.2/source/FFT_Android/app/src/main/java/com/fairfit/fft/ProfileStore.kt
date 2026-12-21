package com.fairfit.fft

import android.content.Context

class ProfileStore(context: Context) {
    private val prefs = context.getSharedPreferences("fft_settings", Context.MODE_PRIVATE)

    fun loadProfile(): UserProfile = UserProfile(
        displayName = prefs.getString("name", "") ?: "",
        ageYears = prefs.getInt("age", -1).takeIf { it > 0 },
        sex = runCatching { Sex.valueOf(prefs.getString("sex", Sex.UNSPECIFIED.name)!!) }.getOrDefault(Sex.UNSPECIFIED),
        weightKg = prefs.getFloat("weightKg", -1f).toDouble().takeIf { it > 0 },
        heightCm = prefs.getFloat("heightCm", -1f).toDouble().takeIf { it > 0 },
    )

    fun loadConfig(): TestConfig = TestConfig(
        targetPowerW = prefs.getFloat("targetPowerW", -1f).toDouble().takeIf { it > 0 },
        stepHeightCm = prefs.getFloat("stepHeightCm", -1f).toDouble().takeIf { it > 0 },
        durationSec = prefs.getInt("durationSec", 180).coerceIn(30, 1800),
        maxHeartRateBpm = prefs.getInt("maxHr", -1).takeIf { it > 0 },
        cadenceTolerancePercent = prefs.getInt("tolerance", 15).coerceIn(5, 40),
        hapticBeat = prefs.getBoolean("haptic", true),
        soundBeat = prefs.getBoolean("sound", true),
    )

    fun saveProfile(profile: UserProfile) {
        prefs.edit().apply {
            putString("name", profile.displayName)
            if (profile.ageYears != null) putInt("age", profile.ageYears) else remove("age")
            putString("sex", profile.sex.name)
            if (profile.weightKg != null) putFloat("weightKg", profile.weightKg.toFloat()) else remove("weightKg")
            if (profile.heightCm != null) putFloat("heightCm", profile.heightCm.toFloat()) else remove("heightCm")
            apply()
        }
    }

    fun save(profile: UserProfile, config: TestConfig) {
        saveProfile(profile)
        prefs.edit().apply {
            if (config.targetPowerW != null) putFloat("targetPowerW", config.targetPowerW.toFloat()) else remove("targetPowerW")
            if (config.stepHeightCm != null) putFloat("stepHeightCm", config.stepHeightCm.toFloat()) else remove("stepHeightCm")
            putInt("durationSec", config.durationSec)
            if (config.maxHeartRateBpm != null) putInt("maxHr", config.maxHeartRateBpm) else remove("maxHr")
            putInt("tolerance", config.cadenceTolerancePercent)
            putBoolean("haptic", config.hapticBeat)
            putBoolean("sound", config.soundBeat)
            apply()
        }
    }
}
