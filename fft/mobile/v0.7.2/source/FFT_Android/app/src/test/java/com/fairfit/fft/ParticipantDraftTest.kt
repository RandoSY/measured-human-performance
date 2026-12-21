package com.fairfit.fft

import org.junit.Assert.*
import org.junit.Test

class ParticipantDraftTest {
    private val valid = ParticipantDraft(" Case A ", "74", Sex.MALE, "90", "175")
    @Test fun optionalProfileAndRoundTrip() {
        assertEquals(UserProfile(), ParticipantDraft.from(UserProfile()).validated())
        val p = valid.validated()!!
        assertEquals("Case A", p.displayName)
        assertEquals(74, p.ageYears)
        assertEquals(Sex.MALE, p.sex)
        assertEquals(90.0, p.weightKg!!, 0.0)
        assertEquals(175.0, p.heightCm!!, 0.0)
        assertEquals(p, ParticipantDraft.from(p).validated())
        assertTrue(p.contextLabel().contains("Case A"))
    }
    @Test fun invalidNonblankFieldsCannotBeSaved() {
        for (bad in listOf("0","351","NaN","Infinity","abc")) assertNull(valid.copy(mass=bad).validated())
        for (bad in listOf("99","231","NaN","abc")) assertNull(valid.copy(height=bad).validated())
        for (bad in listOf("9","111","70.5","abc")) assertNull(valid.copy(age=bad).validated())
        assertNotNull(valid.copy(age="", mass="", height="").validated())
    }
    @Test fun savedMassDrivesStepUpButNotMarchOrDemo() {
        val first = valid.validated()!!
        val changed = valid.copy(mass="180").validated()!!
        val a = StepPowerCalculator.preflight(first.weightKg,15.0,30.0)
        val b = StepPowerCalculator.preflight(changed.weightKg,15.0,30.0)
        assertEquals(54.384864691, a.targetSpm!!, 1e-6)
        assertEquals(a.targetSpm!! / 2, b.targetSpm!!, 1e-9)
        assertTrue(a.isReady)
        assertFalse(b.isReady)
        assertFalse(StepPowerCalculator.preflight(null,15.0,30.0).isReady)
        assertEquals(60, March(demo=true).spm)
        assertEquals(60, March(demo=false).spm)
    }
}
