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
