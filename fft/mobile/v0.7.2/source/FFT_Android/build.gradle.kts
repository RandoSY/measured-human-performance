plugins {
    id("com.android.application") version "9.0.1" apply false
    // AGP 9.0 uses built-in Kotlin (KGP 2.2.10). Keep the Compose compiler
    // plugin on the same Kotlin line.
    id("org.jetbrains.kotlin.plugin.compose") version "2.2.10" apply false
}
