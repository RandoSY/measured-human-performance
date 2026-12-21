package com.fairfit.fft.ui

import android.Manifest
import android.media.AudioManager
import android.media.ToneGenerator
import android.os.Build
import android.os.SystemClock
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.*
import androidx.lifecycle.compose.LocalLifecycleOwner
import com.fairfit.fft.*
import com.fairfit.fft.ble.BleHeartRateClient
import kotlinx.coroutines.delay

@Composable
fun MarchScreen(seated:Boolean, demo:Boolean, profile:UserProfile, exit:()->Unit) {
    val context=LocalContext.current
    val owner=LocalLifecycleOwner.current
    val name=if(seated) "Seated March" else "Standing March"
    var m by remember { mutableStateOf(March(demo)) }
    var now by remember { mutableLongStateOf(SystemClock.elapsedRealtime()) }
    var found by remember { mutableStateOf(emptyList<BleDeviceUi>()) }
    var sensor by remember { mutableStateOf<String?>(null) }
    var notice by remember { mutableStateOf("") }
    var steps by remember { mutableStateOf("") }
    var effort by remember { mutableStateOf("") }
    val history=remember { context.getSharedPreferences("march",0) }
    var records by remember { mutableStateOf(history.getString(name,"") ?: "") }
    var saved by remember { mutableStateOf(false) }
    val tone=remember { if(demo) null else runCatching { ToneGenerator(AudioManager.STREAM_MUSIC,65) }.getOrNull() }
    val ble=remember {
        if(demo) null else BleHeartRateClient(context,object:BleHeartRateClient.Listener {
            override fun onScanState(scanning:Boolean) { notice=if(scanning) "Scanning…" else "" }
            override fun onDevices(devices:List<BleDeviceUi>) { found=devices }
            override fun onConnection(name:String?) {
                sensor=name
                if(name==null) m=if(m.inSession) m.abort("Monitor disconnected") else if(m.phase==Phase.SETUP) m.copy(hr=null,stamp=null) else m
            }
            override fun onHeartRate(bpm:Int) { if(sensor!=null) { now=SystemClock.elapsedRealtime(); m=m.sample(bpm,now) } }
            override fun onError(message:String) { notice=message; m=m.abort(message) }
        })
    }
    val permissions=rememberLauncherForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) { result ->
        if(result.values.all { it }) ble?.startScan() else notice="Bluetooth permission needed"
    }
    DisposableEffect(owner) {
        val listener=LifecycleEventObserver { _,event ->
            if(event==Lifecycle.Event.ON_PAUSE) { m=m.abort("Left foreground"); ble?.stopScan() }
        }
        owner.lifecycle.addObserver(listener)
        onDispose { owner.lifecycle.removeObserver(listener); tone?.release(); ble?.stopScan(); ble?.disconnect() }
    }
    BackHandler { if(m.inSession) m=m.abort("Stopped") else exit() }
    LaunchedEffect(Unit) {
        while(true) {
            now=SystemClock.elapsedRealtime()
            val previous=m.prompts
            m=m.tick(now)
            if(!demo && m.prompts!=previous && tone?.startTone(ToneGenerator.TONE_PROP_BEEP,50)!=true)
                m=m.abort("Audio unavailable")
            delay(if(m.inSession) 20L else 200L)
        }
    }
    val scroll=rememberScrollState()
    LaunchedEffect(m.phase) { scroll.scrollTo(0) }
    Surface(Modifier.fillMaxSize()) {
        Column(Modifier.safeDrawingPadding().padding(16.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) {
            Text(name,style=MaterialTheme.typography.headlineMedium)
            Text(if(demo) "DEMO  •  SIMULATED DATA" else "LIVE  •  ${sensor ?: "Connect a monitor"}",color=Color(0xFF65E5BA))
            Column(Modifier.weight(1f).verticalScroll(scroll),verticalArrangement=Arrangement.spacedBy(10.dp)) {
                Text("Target cadence  ${m.spm} SPM",style=MaterialTheme.typography.titleLarge,color=Color(0xFF33D7E8))
                if(m.working || m.phase==Phase.SETUP) Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                    Button({ m=m.change(-5) },enabled=m.spm>20) { Text("− Slower") }
                    Button({ m=m.change(5) },enabled=m.spm<160) { Text("+ Faster") }
                }
                val value=if(m.fresh(now) || (m.phase==Phase.DONE && m.reason!="Signal lost")) m.hr else null
                Text("Heart rate  ${value ?: "—"} BPM",style=MaterialTheme.typography.titleLarge,color=Color(0xFFFF9999))
                if(m.phase==Phase.SETUP) {
                    if(!demo) Text("Participant: "+profile.contextLabel(), style=MaterialTheme.typography.bodyMedium)
                    Text(if(seated) "Use a stable chair without wheels. Alternate left and right foot lifts." else "March in place on level ground. Alternate feet.")
                    Text("One cadence prompt per footfall. Keep lift consistent. Stop if unwell. Settings are examples.")
                    Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                        OutlinedButton({m=m.copy(duration=m.duration-15)},enabled=m.duration>15) { Text("−15 s") }
                        Text("${m.duration} s",Modifier.padding(top=12.dp))
                        OutlinedButton({m=m.copy(duration=m.duration+15)},enabled=m.duration<600) { Text("+15 s") }
                    }
                    if(!demo) {
                        NumberEntry("Personal HR stop limit (BPM)",if(m.limit==0) "" else m.limit.toString(),3) {m=m.copy(limit=it.toIntOrNull() ?: 0)}
                        if(sensor==null) {
                            Button({permissions.launch(if(Build.VERSION.SDK_INT>=31) arrayOf(Manifest.permission.BLUETOOTH_SCAN,Manifest.permission.BLUETOOTH_CONNECT) else arrayOf(Manifest.permission.ACCESS_FINE_LOCATION))}) {Text("Scan for Polar / BLE")}
                            found.forEach { d -> OutlinedButton({ble?.connect(d.address)}) {Text(d.name)} }
                        } else OutlinedButton({ble?.disconnect()}) {Text("Disconnect")}
                        Text(notice)
                        if(!m.ready(now)) Text("Requires a fresh reading below your limit (31–240 BPM input).")
                    }
                    Button({m=m.start(SystemClock.elapsedRealtime())},Modifier.fillMaxWidth(),enabled=m.ready(now) && (demo || sensor!=null)) { Text(if(demo) "Start silent demo" else "Start marching") }
                    if(!demo && records.isNotEmpty()) {
                        Text("Recent sessions",style=MaterialTheme.typography.titleLarge)
                        Text(records)
                        OutlinedButton({history.edit().remove(name).apply();records=""}) {Text("Clear this history")}
                    }
                } else {
                    Text("Start ${m.baseline} BPM   •   Change ${value?.minus(m.baseline) ?: "—"} BPM")
                    Text("${m.activeMs/1000} / ${m.duration} s active   •   ${m.prompts} prompts")
                    if(m.working) Text(if(m.phase==Phase.PAUSED) "Paused" else "Alternating feet • steps unverified")
                    if(m.phase==Phase.RECOVERY) Text("Rest • recovery reading in ${(60-(now-m.endedAt)/1000).coerceAtLeast(0)} s")
                    if(m.phase==Phase.DONE) {
                        Text(m.reason.ifEmpty {"Finished"},style=MaterialTheme.typography.titleLarge)
                        val drop=m.recovered?.let {m.end!!-it}
                        val stats="Target SPM • HR in BPM ${m.plan} • ${m.activeMs/1000}s active • ${m.prompts} prompts\nHR (BPM) start ${m.baseline}, peak ${m.peak}, end ${m.end ?: "—"}, 1 min ${m.recovered ?: "—"}, drop ${drop ?: "—"}"
                        Text(stats)
                        if(!demo && !saved) {
                            NumberEntry("Counted steps (optional)",steps,4) {steps=it}
                            NumberEntry("Effort 0–10 (optional)",effort,2) {if((it.toIntOrNull() ?: 0)<=10) effort=it}
                            val measured=m.observed(steps.toIntOrNull())?.let {"%.1f".format(it)} ?: "unverified"
                            Text("Manual cadence (SPM) $measured")
                            Button({
                                val line="${java.util.Date()} • ${m.reason}\nParticipant: ${profile.contextLabel()}\n$stats\nManual SPM $measured • effort ${effort.ifBlank {"—"}}/10"
                                records=(listOf(line)+records.split("\n\n")).take(10).joinToString("\n\n").trim()
                                history.edit().putString(name,records).apply();saved=true
                            }) {Text("Save on phone")}
                        }
                        if(saved) Text("Saved")
                    }
                }
            }
            if(m.working) {
                OutlinedButton({m=m.pause(SystemClock.elapsedRealtime())},Modifier.fillMaxWidth()) {Text(if(m.phase==Phase.ACTIVE) "Pause" else "Resume")}
                Button({m=m.recover(SystemClock.elapsedRealtime())},Modifier.fillMaxWidth(),colors=ButtonDefaults.buttonColors(containerColor=Color(0xFFAC2434),contentColor=Color.White)) {Text("Stop and recover")}
            } else if(m.inSession) Button({m=m.abort("Recovery ended early")}) {Text("End recovery")}
            else OutlinedButton(exit) {Text("All exercises")}
        }
    }
}

@Composable private fun NumberEntry(label:String,value:String,size:Int,update:(String)->Unit) {
    OutlinedTextField(value,{ if(it.length<=size && it.all(Char::isDigit)) update(it) },
        label={Text(label)},singleLine=true,keyboardOptions=androidx.compose.foundation.text.KeyboardOptions(keyboardType=androidx.compose.ui.text.input.KeyboardType.Number))
}
