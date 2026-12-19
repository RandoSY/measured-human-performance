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
    @Test fun bccCaseComparison() {
        val a = BccResearch.compare(90.0,72.0,15.0,30.0)!!
        val b = BccResearch.compare(90.0,54.0,15.0,30.0)!!
        assertEquals(1.0,a.factor,1e-9)
        assertEquals(0.75,b.factor,1e-9)
        assertEquals(22.5,b.adjustedW,1e-9)
        assertEquals(a.baselineSpm,b.baselineSpm,1e-9)
        assertEquals(b.baselineSpm*0.75,b.adjustedSpm,1e-9)
        assertEquals(1.0,BccResearch.compare(90.0,85.0,15.0,30.0)!!.factor,1e-9)
    }
    @Test fun bccRejectsInvalidInputs() {
        for (bad in listOf(0.0,-1.0,Double.NaN,Double.POSITIVE_INFINITY)) {
            org.junit.Assert.assertNull(BccResearch.compare(90.0,bad,15.0,30.0))
            org.junit.Assert.assertNull(BccResearch.compare(90.0,54.0,bad,30.0))
            org.junit.Assert.assertNull(BccResearch.compare(90.0,54.0,15.0,bad))
        }
        org.junit.Assert.assertNull(BccResearch.compare(90.0,91.0,15.0,30.0))
    }
    @Test fun bccCsvAndIndependentWhtr() {
        val c = BccResearch.cases[1]
        val r = BccResearch.compare(c.massKg,c.leanKg,15.0,30.0)!!
        assertEquals(110.0/175.0,c.whtr,1e-9)
        val csv = r.csv(c,15.0,false).trimEnd().lines()
        assertEquals(14,csv[0].split(",").size)
        assertEquals(14,csv[1].split(",").size)
        assertEquals("standard",csv[1].substringAfterLast(","))
        assertEquals("bcc",r.csv(c.copy(waistCm=80.0),15.0,true).trimEnd().substringAfterLast(","))
    }
}
