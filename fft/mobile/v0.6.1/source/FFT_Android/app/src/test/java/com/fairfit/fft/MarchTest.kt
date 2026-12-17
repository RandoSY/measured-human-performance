package com.fairfit.fft
import org.junit.Assert.*
import org.junit.Test

class MarchTest {
    private val live=March(false,limit=110).sample(74,0)
    @Test fun preflight() {
        assertFalse(March(false).ready(0))
        assertFalse(live.ready(5000))
        assertFalse(live.sample(110,1).ready(1))
        assertTrue(live.ready(4999))
    }
    @Test fun ratesAndCounts() {
        for (pace in listOf(20,60,90,120,160)) {
            var m=March(true,spm=pace).start(0)
            for(t in 0L..30000L step 20L) m=m.tick(t)
            assertEquals(pace/2,m.prompts)
            assertEquals(Phase.RECOVERY,m.phase)
            assertNull(m.observed(null))
            assertEquals(40.0,m.observed(20)!!,0.001)
            assertEquals(72,m.tick(90000).recovered)
        }
    }
    @Test fun pauseAndStop() {
        val m=live.start(0).tick(1000).pause(1000).tick(2000)
        assertEquals(1000L,m.activeMs)
        assertEquals(Phase.DONE,m.sample(110,2200).phase)
        assertEquals(Phase.DONE,m.tick(8000).phase)
        assertEquals(Phase.DONE,m.sample(88,8100).phase)
        assertEquals(1200L,m.pause(2000).tick(2200).activeMs)
    }
    @Test fun recoveryWindow() {
        var m=live.start(0).sample(94,2000).recover(2000)
        for (t in 3000L..61000L step 1000L) m=m.sample(82,t)
        assertNull(m.recovered)
        assertEquals(80,m.sample(80,62000).recovered)
        assertNull(m.tick(65001).recovered)
        assertEquals(94,m.end)
    }
    @Test fun cadenceIsManual() {
        val m=live.start(0).sample(82,2000)
        assertEquals(60,m.spm)
        assertEquals(65,m.change(5).spm)
        assertEquals(20,m.change(-100).spm)
        assertEquals(160,m.change(200).spm)
        assertEquals(1,m.tick(2700).prompts)
    }
}
