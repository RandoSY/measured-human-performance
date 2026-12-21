package com.fairfit.fft

enum class Sex { FEMALE, MALE, OTHER, UNSPECIFIED }
enum class Screen { HOME, PROFILE, SENSORS, TEST }
enum class TestStatus { IDLE, READY, RUNNING, COMPLETED, STOPPED }

data class UserProfile(
    val displayName: String = "",
    val ageYears: Int? = null,
    val sex: Sex = Sex.UNSPECIFIED,
    val weightKg: Double? = null,
    val heightCm: Double? = null,
)

// A single participant profile is shared by the Live protocols.
// Blank fields are allowed; Step-Up preflight independently requires valid mass.
data class ParticipantDraft(
    val name: String, val age: String, val sex: Sex, val mass: String, val height: String
) {
    fun validated(): UserProfile? {
        val a = age.trim().toIntOrNull()
        val m = mass.trim().toDoubleOrNull()
        val h = height.trim().toDoubleOrNull()
        if (age.isNotBlank() && (a == null || a !in 10..110)) return null
        if (mass.isNotBlank() && (m == null || !m.isFinite() || m !in 20.0..350.0)) return null
        if (height.isNotBlank() && (h == null || !h.isFinite() || h !in 100.0..230.0)) return null
        return UserProfile(name.trim(), a, sex, m, h)
    }
    companion object {
        fun from(profile: UserProfile) = ParticipantDraft(profile.displayName,
            profile.ageYears?.toString() ?: "", profile.sex,
            profile.weightKg?.toString() ?: "", profile.heightCm?.toString() ?: "")
    }
}

fun UserProfile.contextLabel(): String = listOfNotNull(
    displayName.trim().takeIf { it.isNotEmpty() },
    ageYears?.let { "Age $it" },
    sex.takeIf { it != Sex.UNSPECIFIED }?.name?.lowercase()?.replaceFirstChar { it.uppercase() },
    weightKg?.let { "%.1f kg".format(it) }, heightCm?.let { "%.1f cm".format(it) }
).joinToString(" · ").ifEmpty { "No participant details entered" }

data class TestConfig(
    val targetPowerW: Double? = null,
    val stepHeightCm: Double? = null,
    val durationSec: Int = 180,
    val maxHeartRateBpm: Int? = null,
    val cadenceTolerancePercent: Int = 15,
    val hapticBeat: Boolean = true,
    val soundBeat: Boolean = true,
)

data class BleDeviceUi(
    val address: String,
    val name: String,
    val rssi: Int,
)

data class TestSummary(
    val elapsedSec: Int = 0,
    val expectedBeats: Int = 0,
    val detectedSteps: Int = 0,
    val compliancePercent: Int = 0,
    val averageHeartRate: Int? = null,
    val peakHeartRate: Int? = null,
    val stopReason: String? = null,
)

data class FftUiState(
    val screen: Screen = Screen.HOME,
    val profile: UserProfile = UserProfile(),
    val config: TestConfig = TestConfig(),
    val blePermissionGranted: Boolean = false,
    val activityPermissionGranted: Boolean = false,
    val isScanning: Boolean = false,
    val devices: List<BleDeviceUi> = emptyList(),
    val connectedDeviceName: String? = null,
    val heartRateBpm: Int? = null,
    val heartRateAgeMs: Long? = null,
    val imuAvailable: Boolean = false,
    val stepDetectorAvailable: Boolean = false,
    val detectedSteps: Int = 0,
    val observedCadenceBpm: Double? = null,
    val testStatus: TestStatus = TestStatus.IDLE,
    val elapsedSec: Int = 0,
    val expectedBeats: Int = 0,
    val compliancePercent: Int = 0,
    val summary: TestSummary? = null,
    val banner: String? = null,
)
