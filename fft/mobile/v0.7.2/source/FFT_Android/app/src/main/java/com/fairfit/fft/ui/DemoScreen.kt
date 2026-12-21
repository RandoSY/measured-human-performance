package com.fairfit.fft.ui

import android.os.SystemClock
import android.content.Intent
import androidx.compose.ui.platform.LocalContext
import com.fairfit.fft.BccResearch
import com.fairfit.fft.UserProfile
import com.fairfit.fft.contextLabel
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import com.fairfit.fft.DemoFrame
import kotlinx.coroutines.delay

private val blue = Color(0xFF90C6FF)
private val coral = Color(0xFFFF9191)
private val aqua = Color(0xFF33D7E8)

@Composable
fun ModeChooser(profile: UserProfile, select: (String) -> Unit) {
    Surface(Modifier.fillMaxSize()) {
        Column(Modifier.safeDrawingPadding().verticalScroll(rememberScrollState()).padding(22.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)) {
            Text("FFT", color=aqua, fontSize=44.sp, fontWeight=FontWeight.Black)
            Text("Fair Fitness Tester", style=MaterialTheme.typography.headlineMedium)
            ElevatedCard(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(16.dp), verticalArrangement=Arrangement.spacedBy(8.dp)) {
                    Text("Participant", style=MaterialTheme.typography.titleMedium)
                    Text(profile.contextLabel())
                    OutlinedButton({ select("participant") }, modifier=Modifier.fillMaxWidth()) { Text("Edit participant setup") }
                }
            }
            listOf("Seated March","Standing March","Step-Up").forEach { name ->
                ElevatedCard(Modifier.fillMaxWidth()) { Column(Modifier.padding(16.dp)) {
                    Text(name, style=MaterialTheme.typography.titleLarge,color=aqua)
                    Text(when(name) { "Seated March" -> "Stable chair • alternating feet"; "Standing March" -> "March in place • no platform"; else -> "Platform • power-based cadence" })
                    Row(horizontalArrangement=Arrangement.spacedBy(10.dp)) {
                        Button({ select(if(name=="Step-Up") "demo" else name+"Demo") }) { Text("Demo") }
                        OutlinedButton({ select(if(name=="Step-Up") "live" else name+"Live") }) { Text("Live • BLE") }
                    }
                } }
            }
            OutlinedButton(onClick={select("bcc")}, modifier=Modifier.fillMaxWidth()) {
                Text("Step-Up · BCC research")
            }
            Text("Demo uses simulated data. Live needs a heart rate monitor.")
        }
    }
}

@Composable
private fun ModeCard(tag:String, title:String, detail:String, tint:Color, open:()->Unit) {
    ElevatedCard(onClick=open, modifier=Modifier.fillMaxWidth()) {
        Column(Modifier.padding(18.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) {
            Text(tag, color=tint, fontWeight=FontWeight.Black, letterSpacing=2.sp)
            Text(title, style=MaterialTheme.typography.titleLarge)
            Text(detail, color=MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

@Composable
fun DemoScreen(exit:()->Unit) {
    var elapsed by remember { mutableLongStateOf(0L) }
    var playing by remember { mutableStateOf(true) }
    val owner = LocalLifecycleOwner.current
    DisposableEffect(owner) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) playing = false
        }
        owner.lifecycle.addObserver(observer)
        onDispose { owner.lifecycle.removeObserver(observer) }
    }
    LaunchedEffect(playing) {
        if (playing) {
            val start = SystemClock.elapsedRealtime() - elapsed
            while (playing) {
                elapsed = (SystemClock.elapsedRealtime() - start).coerceAtMost(45000L)
                if (elapsed == 45000L) playing = false else delay(100)
            }
        }
    }
    BackHandler { exit() }
    val f = DemoFrame(elapsed)
    Surface(Modifier.fillMaxSize()) {
        Column(Modifier.safeDrawingPadding().padding(horizontal=18.dp,vertical=10.dp)) {
            Text("DEMO  •  SIMULATED DATA", color=blue,fontWeight=FontWeight.Black,letterSpacing=1.sp)
            Text("No measurements saved", style=MaterialTheme.typography.bodySmall)
            Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(vertical=14.dp),verticalArrangement=Arrangement.spacedBy(14.dp)) {
                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween,verticalAlignment=Alignment.CenterVertically) {
                    Text(f.phase,Modifier.weight(1f),style=MaterialTheme.typography.titleLarge)
                    Text("%02d / 45 s".format(f.seconds))
                }
                LinearProgressIndicator(progress={elapsed/45000f},modifier=Modifier.fillMaxWidth(),color=blue)
                Row(horizontalArrangement=Arrangement.spacedBy(10.dp)) {
                    Reading(if(f.recovery) "Avg cadence" else "Target cadence", if(f.recovery) "86" else "90", "SPM",aqua)
                    Reading("Heart rate",f.bpm.toString(),"BPM",coral)
                }
                Text("Heart rate  •  30 s stepping + 15 s recovery",style=MaterialTheme.typography.labelMedium,color=coral)
                Canvas(Modifier.fillMaxWidth().height(85.dp)) {
                    val x = size.width/45f
                    fun point(t:Int) = Offset(t*x, size.height*(122-DemoFrame(t*1000L).bpm)/55f)
                    drawLine(blue.copy(alpha=.6f),Offset(30*x,0f),Offset(30*x,size.height),2f)
                    for(i in 1..f.seconds) drawLine(coral,point(i-1),point(i),3.dp.toPx())
                    drawCircle(coral,4.dp.toPx(),point(f.seconds))
                }
                Row(horizontalArrangement=Arrangement.spacedBy(10.dp)) {
                    Reading("Steps",f.steps.toString(),"of "+f.cues+" prompts",aqua)
                    Reading("Compliance",f.compliance?.let { "$it%" } ?: "—","steps / prompts",blue)
                }
                Text(f.note)
                if(f.recovery) Text("Target 90 SPM  •  Average 86 SPM",color=aqua)
            }
            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(10.dp)) {
                OutlinedButton(onClick=exit,modifier=Modifier.weight(1f)){Text("Exit demo")}
                Button(onClick={ if(f.done) elapsed=0L; playing = !playing },modifier=Modifier.weight(1f)){
                    Text(if(f.done) "Replay" else if(playing) "Pause" else "Resume")
                }
            }
        }
    }
}

@Composable
private fun RowScope.Reading(label:String,value:String,unit:String,tint:Color) {
    ElevatedCard(Modifier.weight(1f)) {
        Column(Modifier.padding(12.dp)) {
            Text(label,style=MaterialTheme.typography.labelMedium)
            Text(value,fontWeight=FontWeight.Black,fontSize=32.sp,color=tint)
            Text(unit,color=tint,style=MaterialTheme.typography.labelLarge)
        }
    }
}

// Separate from LiveApp: no controller, prompts, sensors, or participant profile.
@Composable
fun BccScreen(exit: () -> Unit) {
    var selected by remember { mutableIntStateOf(1) }
    var watts by remember { mutableFloatStateOf(30f) }
    var rise by remember { mutableFloatStateOf(15f) }
    var corrected by remember { mutableStateOf(true) }
    val case = BccResearch.cases[selected]
    val result = BccResearch.compare(case.massKg, case.leanKg, rise.toDouble(), watts.toDouble())
    val context = LocalContext.current
    BackHandler { exit() }
    Surface(Modifier.fillMaxSize()) {
        Column(Modifier.safeDrawingPadding().padding(18.dp)) {
            Text("BCC · RESEARCH ONLY", color=aqua, fontWeight=FontWeight.Black)
            Text("Synthetic step-up model. Not an exercise prescription.")
            Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(vertical=10.dp),
                verticalArrangement=Arrangement.spacedBy(12.dp)) {
                Text("Fictional case")
                Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                    BccResearch.cases.forEachIndexed { idx, item ->
                        FilterChip(selected=idx==selected, onClick={selected=idx}, label={Text(item.label)})
                    }
                }
                Text("Mass: %.0f kg  ·  Assumed lean mass: %.0f kg".format(case.massKg, case.leanKg))
                Text("Height: %.0f cm  ·  Waist: %.0f cm  ·  WHtR: %.3f".format(case.heightCm,case.waistCm,case.whtr))
                Text("WHtR is context only; lean mass is independently assumed.")
                Text("Model baseline: %.0f W".format(watts))
                Slider(value=watts,onValueChange={watts=it},valueRange=10f..60f,steps=9)
                Text("Step rise: %.0f cm".format(rise))
                Slider(value=rise,onValueChange={rise=it},valueRange=5f..30f,steps=24)
                Row(verticalAlignment=Alignment.CenterVertically) {
                    Text("Apply BCC (model display)",Modifier.weight(1f))
                    Switch(checked=corrected,onCheckedChange={corrected=it})
                }
                result?.let { v ->
                    ElevatedCard(Modifier.fillMaxWidth()) {
                        Column(Modifier.padding(14.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) {
                            Text("Standard: %.1f W · %.1f SPM".format(v.baselineW,v.baselineSpm))
                            Text("BCC factor: %.3f".format(v.factor))
                            Text("Corrected: %.1f W · %.1f SPM".format(v.adjustedW,v.adjustedSpm))
                            Text("Selected model: %.1f SPM".format(if(corrected) v.adjustedSpm else v.baselineSpm),
                                fontWeight=FontWeight.Bold,fontSize=24.sp,color=aqua)
                        }
                    }
                    OutlinedButton(onClick={
                        val shareText = v.csv(case,rise.toDouble(),corrected)
                        val send = Intent(Intent.ACTION_SEND).apply {
                            type="text/plain"; putExtra(Intent.EXTRA_TEXT,shareText)
                        }
                        context.startActivity(Intent.createChooser(send,"Share synthetic CSV"))
                    },modifier=Modifier.fillMaxWidth()) { Text("Share synthetic CSV") }
                }
                Text("C = min(1, lean mass / actual mass / 0.8). SPM = 240 × watts / (mass × g × rise in meters). The 0.8 reference is arbitrary; no physiological optimum has been established.")
                Text("No audio, movement, sensors, or saved participant data. Live FFT is unchanged.")
            }
            Button(onClick=exit,modifier=Modifier.fillMaxWidth()) { Text("Back to exercise selection") }
        }
    }
}
