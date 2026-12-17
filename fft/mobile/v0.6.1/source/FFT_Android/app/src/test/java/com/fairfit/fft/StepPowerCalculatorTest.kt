package com.fairfit.fft

import org.junit.Assert.assertEquals
import org.junit.Test

class StepPowerCalculatorTest {
    @Test fun calculatesCadence() {
        val cycles = StepPowerCalculator.cyclesPerMinute(90.0, 20.0, 100.0)
        assertEquals(33.99, cycles, 0.05)
        assertEquals(135.96, StepPowerCalculator.metronomeBpm(90.0,20.0,100.0), 0.2)
    }
    @Test fun calculatesWorkPerCycle() {
        assertEquals(176.52, StepPowerCalculator.workPerCycleJ(90.0,20.0), 0.1)
    }
}
