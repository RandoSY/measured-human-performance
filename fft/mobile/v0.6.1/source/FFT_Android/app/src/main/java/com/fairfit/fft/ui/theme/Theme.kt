package com.fairfit.fft.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val Navy = Color(0xFF071526)
private val Navy2 = Color(0xFF0D2036)
private val Cyan = Color(0xFF33D7E8)
private val Teal = Color(0xFF18A9A0)
private val Ice = Color(0xFFF6FAFD)
private val Muted = Color(0xFF9CB1C6)
private val Danger = Color(0xFFFF6B6B)

private val Scheme = darkColorScheme(
    primary = Cyan,
    onPrimary = Navy,
    secondary = Teal,
    onSecondary = Ice,
    tertiary = Color(0xFF83E7FF),
    background = Navy,
    onBackground = Ice,
    surface = Navy2,
    onSurface = Ice,
    surfaceVariant = Color(0xFF142B44),
    onSurfaceVariant = Muted,
    error = Danger,
    onError = Navy,
)

@Composable
fun FftTheme(content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = Scheme, content = content)
}
