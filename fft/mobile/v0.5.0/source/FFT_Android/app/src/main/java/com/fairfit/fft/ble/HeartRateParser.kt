package com.fairfit.fft.ble

object HeartRateParser {
    fun bpm(value: ByteArray): Int? {
        if (value.size < 2) return null
        val flags = value[0].toInt() and 0xFF
        val is16Bit = (flags and 0x01) != 0
        return if (is16Bit) {
            if (value.size < 3) null
            else (value[1].toInt() and 0xFF) or ((value[2].toInt() and 0xFF) shl 8)
        } else {
            value[1].toInt() and 0xFF
        }
    }
}
