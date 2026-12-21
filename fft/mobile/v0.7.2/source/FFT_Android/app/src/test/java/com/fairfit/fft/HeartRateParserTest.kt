package com.fairfit.fft

import com.fairfit.fft.ble.HeartRateParser
import org.junit.Assert.assertEquals
import org.junit.Test

class HeartRateParserTest {
    @Test fun parses8Bit() { assertEquals(72, HeartRateParser.bpm(byteArrayOf(0x00, 72))) }
    @Test fun parses16Bit() { assertEquals(300, HeartRateParser.bpm(byteArrayOf(0x01, 0x2C, 0x01))) }
}
