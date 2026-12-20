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
    @Test fun liveCadencePowerFirst() {
        val base = StepPowerCalculator.preflight(90.0,15.0,30.0)
        assertEquals(CadenceStatus.READY, base.status)
        org.junit.Assert.assertTrue(base.isReady)
        assertEquals(54.3848647, base.targetSpm!!, 1e-5)
        val doubledPower = StepPowerCalculator.preflight(90.0,15.0,60.0)
        assertEquals(base.targetSpm!! * 2, doubledPower.targetSpm!!, 1e-9)
        assertEquals(base.targetSpm!! / 2, StepPowerCalculator.preflight(180.0,15.0,30.0).targetSpm!!, 1e-9)
        assertEquals(base.targetSpm!! / 2, StepPowerCalculator.preflight(90.0,30.0,30.0).targetSpm!!, 1e-9)
    }

    @Test fun liveCadenceGatesUnroundedBoundaries() {
        for ((target, status) in listOf(
            39.999 to CadenceStatus.BELOW, 40.0 to CadenceStatus.READY,
            40.001 to CadenceStatus.READY, 239.999 to CadenceStatus.READY,
            240.0 to CadenceStatus.READY, 240.001 to CadenceStatus.ABOVE
        )) {
            val power = target * StepPowerCalculator.workPerCycleJ(100.0,20.0) / 240.0
            val plan = StepPowerCalculator.preflight(100.0,20.0,power)
            assertEquals(target, plan.targetSpm!!, 1e-9)
            assertEquals(status, plan.status)
            assertEquals(status == CadenceStatus.READY, plan.isReady)
        }
    }

    @Test fun liveCadenceRejectsMissingAndInvalidInputs() {
        val missing = StepPowerCalculator.preflight(null,15.0,30.0)
        assertEquals(CadenceStatus.MISSING, missing.status)
        org.junit.Assert.assertFalse(missing.isReady)
        org.junit.Assert.assertNull(missing.targetSpm)
        for (bad in listOf(0.0,-1.0,Double.NaN,Double.POSITIVE_INFINITY,Double.MAX_VALUE)) {
            for (plan in listOf(
                StepPowerCalculator.preflight(bad,15.0,30.0),
                StepPowerCalculator.preflight(90.0,bad,30.0),
                StepPowerCalculator.preflight(90.0,15.0,bad)
            )) {
                assertEquals(CadenceStatus.INVALID, plan.status)
                org.junit.Assert.assertFalse(plan.isReady)
                org.junit.Assert.assertNull(plan.targetSpm)
            }
        }
        org.junit.Assert.assertFalse(StepPowerCalculator.preflight(19.0,15.0,30.0).isReady)
        org.junit.Assert.assertFalse(StepPowerCalculator.preflight(90.0,51.0,30.0).isReady)
        org.junit.Assert.assertFalse(StepPowerCalculator.preflight(90.0,15.0,501.0).isReady)
    }
}
