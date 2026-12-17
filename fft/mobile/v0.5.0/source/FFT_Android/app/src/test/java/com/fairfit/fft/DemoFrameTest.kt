package com.fairfit.fft

import org.junit.Assert.*
import org.junit.Test

class DemoFrameTest {
    @Test fun baseline() {
        val f = DemoFrame(-1)
        assertEquals(72,f.bpm)
        assertNull(f.compliance)
        assertEquals(0,f.steps)
        assertFalse(f.recovery)
    }
    @Test fun missedCues() {
        assertEquals(14,DemoFrame(10000).steps)
        assertEquals(93,DemoFrame(10000).compliance)
        assertEquals(31,DemoFrame(22000).steps)
    }
    @Test fun recoveryFreezesSteps() {
        val f=DemoFrame(30000)
        assertTrue(f.recovery)
        assertEquals(45,f.cues)
        assertEquals(43,f.steps)
        assertEquals(96,f.compliance)
        assertEquals(117,f.bpm)
        assertEquals(86,f.steps*60/30)
    }
    @Test fun fullTimeline() {
        var prev=DemoFrame(0)
        for (t in 1L..45000L) {
            val f=DemoFrame(t)
            assertTrue(f.steps in prev.steps..f.cues)
            assertTrue(if (f.recovery && t>30000) f.bpm<=prev.bpm else f.bpm>=prev.bpm)
            if(f.recovery) assertEquals(43,f.steps)
            assertEquals(t==45000L, f.done)
            prev=f
        }
        assertEquals(87,DemoFrame(46000).bpm)
        assertEquals(0,DemoFrame(0).steps)
    }
}
