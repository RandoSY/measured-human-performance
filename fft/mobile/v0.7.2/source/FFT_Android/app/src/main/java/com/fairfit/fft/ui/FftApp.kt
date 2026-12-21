package com.fairfit.fft.ui

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.fairfit.fft.*
import kotlin.math.roundToInt

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FftApp(controller: FftController, requestPermissions: () -> Unit, changeMode: () -> Unit) {
    val state = controller.uiState
    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Column {
                        Text("FFT", fontWeight = FontWeight.Black, letterSpacing = 2.sp)
                        Text("FAIR FITNESS TESTER", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                },
                actions = {
                    state.heartRateBpm?.let {
                        AssistChip(onClick = {}, label = { Text("$it BPM", color=Color(0xFFFF9191)) }, leadingIcon = { Icon(Icons.Rounded.Favorite, null, tint=Color(0xFFFF9191)) })
                        Spacer(Modifier.width(8.dp))
                    }
                }
            )
        },
        bottomBar = {
            NavigationBar {
                NavItem(Screen.HOME, state.screen, "Home", Icons.Rounded.Dashboard) { controller.navigate(it) }
                NavItem(Screen.PROFILE, state.screen, "Setup", Icons.Rounded.Tune) { controller.navigate(it) }
                NavItem(Screen.SENSORS, state.screen, "Sensors", Icons.Rounded.Sensors) { controller.navigate(it) }
                NavItem(Screen.TEST, state.screen, "Test", Icons.Rounded.DirectionsRun) { controller.navigate(it) }
            }
        }
    ) { padding ->
        Box(Modifier.padding(padding).fillMaxSize()) {
            when (state.screen) {
                Screen.HOME -> HomeScreen(controller, requestPermissions, changeMode)
                Screen.PROFILE -> SetupScreen(controller)
                Screen.SENSORS -> SensorsScreen(controller, requestPermissions)
                Screen.TEST -> TestScreen(controller)
            }
            AnimatedVisibility(state.banner != null, modifier = Modifier.align(Alignment.TopCenter)) {
                state.banner?.let { Banner(it) { controller.setBanner(null) } }
            }
        }
    }
}

@Composable
private fun RowScope.NavItem(screen: Screen, selected: Screen, label: String, icon: androidx.compose.ui.graphics.vector.ImageVector, onClick: (Screen) -> Unit) {
    NavigationBarItem(selected = screen == selected, onClick = { onClick(screen) }, icon = { Icon(icon, label) }, label = { Text(label) })
}

@Composable
private fun HomeScreen(controller: FftController, requestPermissions: () -> Unit, changeMode: () -> Unit) {
    val s = controller.uiState
    val plan = controller.cadencePlan
    val cycles = plan.cycleRate
    val beats = plan.targetSpm
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(18.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        OutlinedButton(onClick=changeMode, enabled=s.testStatus != TestStatus.RUNNING, modifier=Modifier.fillMaxWidth()) { Text("LIVE  ·  Change mode") }
        Text("TEST PLAN", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp), modifier = Modifier.fillMaxWidth()) {
            MetricCard("POWER", s.config.targetPowerW?.let { "%.1f W".format(it) } ?: "—", Modifier.weight(1f))
            MetricCard("STEP", s.config.stepHeightCm?.let { "${"%.1f".format(it)} cm" } ?: "—", Modifier.weight(1f))
            MetricCard("TARGET", beats?.let { "%.1f SPM".format(it) } ?: "—", Modifier.weight(1f))
        }
        ElevatedCard {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Rounded.Calculate, null, tint = MaterialTheme.colorScheme.primary)
                    Spacer(Modifier.width(10.dp))
                    Text("Power-to-cadence model", fontWeight = FontWeight.Bold)
                }
                Text("P = m·g·h·f", fontSize = 28.sp, fontWeight = FontWeight.Black)
                Text("The app counts one complete up/up/down/down pattern as one cycle. Each cadence prompt calls for one step. Target cadence in steps per minute (SPM) is four times the cycle rate. BPM measures heartbeats per minute.", color = MaterialTheme.colorScheme.onSurfaceVariant)
                Text("Calculated cycle rate: ${cycles?.let { "%.1f cycles/min".format(it) } ?: "enter weight, step height and watts"}")
            }
        }
        PreflightCard(controller, requestPermissions)
        Button(onClick = { controller.startTest() }, enabled = controller.canStart, modifier = Modifier.fillMaxWidth().height(56.dp)) {
            Icon(Icons.Rounded.PlayArrow, null); Spacer(Modifier.width(8.dp)); Text("START FFT", fontWeight = FontWeight.Black)
        }
        Text("Safety: FFT is a fitness-test controller, not a medical device. The HR ceiling must come from your test protocol or clinician. A stop command ends prompts and recording; it cannot physically stop the participant from moving.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

@Composable
private fun PreflightCard(controller: FftController, requestPermissions: () -> Unit) {
    val s = controller.uiState
    ElevatedCard {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Text("PREFLIGHT", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
            val plan = controller.cadencePlan
            ReadyLine("Profile + power + step height", plan.targetSpm != null)
            ReadyLine("Calculated cadence valid (40–240 SPM)", plan.isReady)
            Text(plan.message, color = if (plan.isReady) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant,
                style = MaterialTheme.typography.bodySmall)
            ReadyLine("Explicit HR safety ceiling", s.config.maxHeartRateBpm != null)
            ReadyLine("Polar / standard BLE HR live", s.connectedDeviceName != null && s.heartRateBpm != null)
            ReadyLine("Phone motion sensor", s.imuAvailable)
            if (!s.blePermissionGranted || !s.activityPermissionGranted) {
                OutlinedButton(onClick = requestPermissions) { Text("Grant sensor permissions") }
            }
        }
    }
}

@Composable
fun ParticipantScreen(initial: UserProfile, save: (UserProfile) -> Unit) {
    var draft by remember(initial) { mutableStateOf(ParticipantDraft.from(initial)) }
    val validated = draft.validated()
    Surface(Modifier.fillMaxSize()) {
        Column(Modifier.safeDrawingPadding().imePadding().verticalScroll(rememberScrollState()).padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)) {
            Text("FFT", fontSize=42.sp, fontWeight=FontWeight.Black, color=MaterialTheme.colorScheme.primary)
            Text("Participant setup", style=MaterialTheme.typography.headlineMedium)
            Text("Enter once for all Live exercises. You can leave fields blank for a demo. Data stays in this app's local settings.")
            LabeledField("Name / ID (optional)", draft.name, { draft = draft.copy(name=it) })
            LabeledField("Age (years)", draft.age, { draft = draft.copy(age=it) }, keyboardType=KeyboardType.Number)
            SexSelector(draft.sex) { draft = draft.copy(sex=it) }
            LabeledField("Body height (cm)", draft.height, { draft = draft.copy(height=it) }, keyboardType=KeyboardType.Decimal)
            LabeledField("Weight / mass (kg)", draft.mass, { draft = draft.copy(mass=it) }, keyboardType=KeyboardType.Decimal)
            if (validated == null) Text("Check age (10–110 years), height (100–230 cm) and mass (20–350 kg), or leave the field blank.",
                color=MaterialTheme.colorScheme.error)
            Text("Step-Up needs actual mass to calculate cadence. Marching has its own pace, duration and heart-rate limit.",
                style=MaterialTheme.typography.bodySmall)
            Button(onClick={ validated?.let(save) }, enabled=validated != null, modifier=Modifier.fillMaxWidth().height(54.dp)) {
                Text("SAVE & CHOOSE EXERCISE", fontWeight=FontWeight.Bold)
            }
        }
    }
}

@Composable
private fun SetupScreen(controller: FftController) {
    val initialP = controller.uiState.profile
    val initialC = controller.uiState.config
    var name by remember(initialP) { mutableStateOf(initialP.displayName) }
    var age by remember(initialP) { mutableStateOf(initialP.ageYears?.toString() ?: "") }
    var sex by remember(initialP) { mutableStateOf(initialP.sex) }
    var weight by remember(initialP) { mutableStateOf(initialP.weightKg?.toString() ?: "") }
    var bodyHeight by remember(initialP) { mutableStateOf(initialP.heightCm?.toString() ?: "") }
    var watts by remember(initialC) { mutableStateOf(initialC.targetPowerW?.toString() ?: "") }
    var stepHeight by remember(initialC) { mutableStateOf(initialC.stepHeightCm?.toString() ?: "") }
    var durationMin by remember(initialC) { mutableStateOf("%.1f".format(initialC.durationSec / 60.0)) }
    var maxHr by remember(initialC) { mutableStateOf(initialC.maxHeartRateBpm?.toString() ?: "") }
    var tolerance by remember(initialC) { mutableFloatStateOf(initialC.cadenceTolerancePercent.toFloat()) }
    var haptic by remember(initialC) { mutableStateOf(initialC.hapticBeat) }
    var sound by remember(initialC) { mutableStateOf(initialC.soundBeat) }

    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(18.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        SectionTitle("Participant")
        LabeledField("Name / ID (optional)", name, { name = it })
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            LabeledField("Age", age, { age = digits(it,3) }, Modifier.weight(1f), KeyboardType.Number)
            LabeledField("Body height (cm)", bodyHeight, { bodyHeight = decimal(it) }, Modifier.weight(1f), KeyboardType.Decimal)
        }
        SexSelector(sex) { sex = it }
        LabeledField("Weight / mass (kg)", weight, { weight = decimal(it) }, keyboardType = KeyboardType.Decimal)

        SectionTitle("Work prescription")
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            LabeledField("Target power (W)", watts, { watts = decimal(it) }, Modifier.weight(1f), KeyboardType.Decimal)
            LabeledField("Step height (cm)", stepHeight, { stepHeight = decimal(it) }, Modifier.weight(1f), KeyboardType.Decimal)
        }
        LabeledField("Test duration (minutes)", durationMin, { durationMin = decimal(it) }, keyboardType = KeyboardType.Decimal)

        val participant = ParticipantDraft(name, age, sex, weight, bodyHeight).validated()
        val wKg = participant?.weightKg; val stepCm = stepHeight.toDoubleOrNull(); val pW = watts.toDoubleOrNull()
        if (participant == null) Text("Check participant values or leave optional fields blank.", color=MaterialTheme.colorScheme.error)
        val plan = StepPowerCalculator.preflight(wKg, stepCm, pW)
        ElevatedCard(colors = CardDefaults.elevatedCardColors(containerColor = MaterialTheme.colorScheme.primary.copy(alpha=.10f))) {
            Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("CALCULATED STEP-UP CADENCE", fontWeight=FontWeight.Bold)
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Column { Text("CYCLE RATE", style = MaterialTheme.typography.labelSmall); Text(plan.cycleRate?.let { "%.1f /min".format(it) } ?: "—", fontSize=24.sp, fontWeight=FontWeight.Black) }
                    Column(horizontalAlignment = Alignment.End) { Text("TARGET SPM", style = MaterialTheme.typography.labelSmall); Text(plan.targetSpm?.let { "%.1f SPM".format(it) } ?: "—", fontSize=24.sp, fontWeight=FontWeight.Black, color=MaterialTheme.colorScheme.primary) }
                }
                ReadyLine("Calculated cadence valid (40–240 SPM)", plan.isReady)
                Text(plan.message, style = MaterialTheme.typography.bodySmall)
                Text("Cadence is calculated from power; it is not a manual setting. Software bounds do not establish a safe workload.", style=MaterialTheme.typography.bodySmall)
            }
        }

        SectionTitle("Safety + compliance")
        LabeledField("HR hard-stop ceiling (BPM)", maxHr, { maxHr = digits(it,3) }, keyboardType = KeyboardType.Number)
        Text("No age-predicted ceiling is inserted automatically. Enter the limit specified by the testing protocol or clinician.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        Text("Cadence tolerance: ±${tolerance.roundToInt()}%")
        Slider(value = tolerance, onValueChange = { tolerance = it }, valueRange = 5f..30f, steps = 4)
        ToggleLine("Audible cadence prompts", sound) { sound = it }
        ToggleLine("Vibration for cadence prompts", haptic) { haptic = it }

        Button(
            onClick = {
                val profile = participant ?: return@Button
                val config = TestConfig(pW?.takeIf { it in 5.0..500.0 }, stepCm?.takeIf { it in 5.0..50.0 }, ((durationMin.toDoubleOrNull() ?: 3.0) * 60).roundToInt().coerceIn(30,1800), maxHr.toIntOrNull()?.takeIf { it in 60..230 }, tolerance.roundToInt(), haptic, sound)
                controller.saveSettings(profile, config)
            }, enabled = participant != null && controller.uiState.testStatus != TestStatus.RUNNING, modifier = Modifier.fillMaxWidth().height(54.dp)
        ) { Icon(Icons.Rounded.Save, null); Spacer(Modifier.width(8.dp)); Text("SAVE SETUP") }
        Spacer(Modifier.height(16.dp))
    }
}

@Composable
private fun SensorsScreen(controller: FftController, requestPermissions: () -> Unit) {
    val s = controller.uiState
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(18.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        SectionTitle("Heart rate")
        ElevatedCard {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Text(s.connectedDeviceName ?: "No HR sensor connected", fontWeight = FontWeight.Bold, fontSize=18.sp)
                Text(s.heartRateBpm?.let { "$it BPM · live" } ?: "Standard Bluetooth Heart Rate Service", color = if (s.heartRateBpm != null) Color(0xFFFF9191) else MaterialTheme.colorScheme.onSurfaceVariant)
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    if (!s.blePermissionGranted) OutlinedButton(onClick = requestPermissions) { Text("Grant permission") }
                    else Button(onClick = { controller.scan() }, enabled = !s.isScanning) { Icon(Icons.Rounded.BluetoothSearching, null); Spacer(Modifier.width(6.dp)); Text(if (s.isScanning) "Scanning…" else "Scan") }
                    if (s.connectedDeviceName != null) OutlinedButton(onClick = { controller.disconnect() }) { Text("Disconnect") }
                }
            }
        }
        if (s.devices.isNotEmpty()) {
            Text("Nearby standard HR devices", style = MaterialTheme.typography.labelMedium, color=MaterialTheme.colorScheme.primary)
            s.devices.forEach { device ->
                ElevatedCard(onClick = { controller.connect(device.address) }) {
                    Row(Modifier.fillMaxWidth().padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
                        Icon(Icons.Rounded.Favorite, null, tint=MaterialTheme.colorScheme.primary)
                        Spacer(Modifier.width(12.dp))
                        Column(Modifier.weight(1f)) { Text(device.name, fontWeight=FontWeight.Bold); Text(device.address, style=MaterialTheme.typography.bodySmall, color=MaterialTheme.colorScheme.onSurfaceVariant) }
                        Text("${device.rssi} dBm", style=MaterialTheme.typography.labelSmall)
                    }
                }
            }
        }
        SectionTitle("Phone compliance sensing")
        ElevatedCard {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                ReadyLine("Linear acceleration / accelerometer", s.imuAvailable)
                ReadyLine("Hardware step detector", s.stepDetectorAvailable)
                ReadyLine("Activity-recognition permission", s.activityPermissionGranted)
                Text("For the strongest compliance signal, secure the phone vertically in a front trouser pocket or snug waist pouch. The app compares detected footfalls/cadence with the four cadence prompts per cycle.", color=MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
        SectionTitle("Polar compatibility")
        Text("Polar H10/H9-compatible operation uses the standard BLE Heart Rate Service rather than a Polar-specific SDK. This keeps the app interoperable with other standards-compliant chest straps.", color=MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

@Composable
private fun TestScreen(controller: FftController) {
    val s = controller.uiState
    val bpm = controller.metronomeBpm
    val running = s.testStatus == TestStatus.RUNNING
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(18.dp), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(14.dp)) {
        Text(if (running) "TEST IN PROGRESS" else "FFT TEST", style=MaterialTheme.typography.labelMedium, color=MaterialTheme.colorScheme.primary)
        CadenceDial(bpm?.roundToInt(), s.compliancePercent, running)
        if (running) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement=Arrangement.spacedBy(10.dp)) {
                MetricCard("TIME", formatTime(s.elapsedSec), Modifier.weight(1f))
                MetricCard("HEART", s.heartRateBpm?.let { "$it BPM" } ?: "—", Modifier.weight(1f), danger = s.config.maxHeartRateBpm?.let { limit -> (s.heartRateBpm ?: 0) >= limit - 5 } ?: false)
                MetricCard("STEPS", "${s.detectedSteps}", Modifier.weight(1f))
            }
            ElevatedCard {
                Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement=Arrangement.spacedBy(8.dp)) {
                    Text("Compliance", fontWeight=FontWeight.Bold)
                    LinearProgressIndicator(progress = { s.compliancePercent / 100f }, modifier=Modifier.fillMaxWidth())
                    Text("${s.compliancePercent}% · detected cadence ${s.observedCadenceBpm?.let { "%.0f SPM".format(it) } ?: "learning…"}", color=MaterialTheme.colorScheme.primary)
                    Text("HR hard stop: ${s.config.maxHeartRateBpm ?: "—"} BPM", color=MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
            Button(onClick={ controller.stopTest() }, colors=ButtonDefaults.buttonColors(containerColor=MaterialTheme.colorScheme.error), modifier=Modifier.fillMaxWidth().height(58.dp)) {
                Icon(Icons.Rounded.Stop, null); Spacer(Modifier.width(8.dp)); Text("STOP TEST", fontWeight=FontWeight.Black)
            }
        } else {
            val sum = s.summary
            if (sum != null) ResultCard(s.testStatus, sum, s.config.cadenceTolerancePercent)
            else {
                ElevatedCard { Column(Modifier.padding(18.dp), verticalArrangement=Arrangement.spacedBy(10.dp)) {
                    Text("Ready when preflight is complete", fontWeight=FontWeight.Bold)
                    Text("The full-screen test view provides the cadence prompt, live HR, elapsed time, step count and IMU compliance score.", color=MaterialTheme.colorScheme.onSurfaceVariant)
                    Button(onClick={ controller.startTest() }, enabled=controller.canStart, modifier=Modifier.fillMaxWidth()) { Text("START FFT") }
                } }
            }
        }
    }
}

@Composable
private fun CadenceDial(bpm: Int?, compliance: Int, active: Boolean) {
    Box(Modifier.size(230.dp), contentAlignment=Alignment.Center) {
        Canvas(Modifier.fillMaxSize()) {
            drawArc(Color(0xFF18354D), -90f, 360f, false, style=Stroke(18f, cap=StrokeCap.Round))
            drawArc(Color(0xFF33D7E8), -90f, 360f*(compliance.coerceIn(0,100)/100f), false, style=Stroke(18f, cap=StrokeCap.Round))
        }
        Column(horizontalAlignment=Alignment.CenterHorizontally) {
            Text(bpm?.toString() ?: "—", color=MaterialTheme.colorScheme.primary, fontSize=58.sp, fontWeight=FontWeight.Black)
            Text("TARGET · SPM", style=MaterialTheme.typography.labelMedium, color=MaterialTheme.colorScheme.primary)
            Text(if (active) "UP · UP · DOWN · DOWN" else "steps per minute", style=MaterialTheme.typography.labelSmall, color=MaterialTheme.colorScheme.primary)
        }
    }
}

@Composable
private fun ResultCard(status: TestStatus, s: TestSummary, tolerance: Int) {
    ElevatedCard {
        Column(Modifier.fillMaxWidth().padding(18.dp), verticalArrangement=Arrangement.spacedBy(10.dp)) {
            Row(verticalAlignment=Alignment.CenterVertically) {
                Icon(if(status==TestStatus.COMPLETED) Icons.Rounded.CheckCircle else Icons.Rounded.Warning, null, tint=if(status==TestStatus.COMPLETED) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.error)
                Spacer(Modifier.width(10.dp)); Text(if(status==TestStatus.COMPLETED) "TEST COMPLETE" else "TEST STOPPED", fontWeight=FontWeight.Black, fontSize=20.sp)
            }
            s.stopReason?.let { Text(it, color=MaterialTheme.colorScheme.error) }
            HorizontalDivider()
            Text("Duration ${formatTime(s.elapsedSec)}")
            Text("Compliance ${s.compliancePercent}%  ·  expected ${s.expectedBeats} prompts / detected ${s.detectedSteps} steps")
            if (s.elapsedSec > 0) Text("Average cadence %.1f SPM".format(s.detectedSteps * 60.0 / s.elapsedSec), color=MaterialTheme.colorScheme.primary)
            Text("Heart rate avg ${s.averageHeartRate ?: "—"} BPM  ·  peak ${s.peakHeartRate ?: "—"} BPM", color=Color(0xFFFF9191))
            val valid = s.compliancePercent >= (100 - tolerance)
            Text(if(valid) "IMU cadence check: within configured tolerance" else "IMU cadence check: outside configured tolerance", color=if(valid) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.error, fontWeight=FontWeight.Bold)
        }
    }
}

@Composable
private fun Banner(text: String, dismiss: () -> Unit) {
    Surface(tonalElevation=8.dp, shape=RoundedCornerShape(14.dp), modifier=Modifier.padding(10.dp).fillMaxWidth(.94f)) {
        Row(Modifier.padding(12.dp), verticalAlignment=Alignment.CenterVertically) {
            Icon(Icons.Rounded.Info, null, tint=MaterialTheme.colorScheme.primary)
            Spacer(Modifier.width(10.dp)); Text(text, Modifier.weight(1f), style=MaterialTheme.typography.bodySmall)
            IconButton(onClick=dismiss) { Icon(Icons.Rounded.Close, "Dismiss") }
        }
    }
}

@Composable
private fun MetricCard(label: String, value: String, modifier: Modifier = Modifier, danger: Boolean = false) {
    ElevatedCard(modifier) { Column(Modifier.padding(12.dp)) {
        Text(label, style=MaterialTheme.typography.labelSmall, color=MaterialTheme.colorScheme.onSurfaceVariant)
        Text(value, fontWeight=FontWeight.Black, fontSize=18.sp, color=if(danger) MaterialTheme.colorScheme.error else when(label) { "HEART" -> Color(0xFFFF9191); "TARGET" -> MaterialTheme.colorScheme.primary; else -> MaterialTheme.colorScheme.onSurface })
    } }
}

@Composable private fun SectionTitle(text: String) = Text(text.uppercase(), style=MaterialTheme.typography.labelMedium, color=MaterialTheme.colorScheme.primary)

@Composable
private fun ReadyLine(text: String, ready: Boolean) {
    Row(verticalAlignment=Alignment.CenterVertically) {
        Icon(if (ready) Icons.Rounded.CheckCircle else Icons.Rounded.RadioButtonUnchecked, null, tint=if(ready) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant)
        Spacer(Modifier.width(10.dp)); Text(text, Modifier.weight(1f))
    }
}

@Composable
private fun LabeledField(label: String, value: String, onChange: (String)->Unit, modifier: Modifier = Modifier.fillMaxWidth(), keyboardType: KeyboardType = KeyboardType.Text) {
    OutlinedTextField(value=value, onValueChange=onChange, label={Text(label)}, singleLine=true, keyboardOptions=KeyboardOptions(keyboardType=keyboardType), modifier=modifier)
}

@Composable
private fun SexSelector(value: Sex, onChange: (Sex)->Unit) {
    Column(verticalArrangement=Arrangement.spacedBy(6.dp)) {
        Text("Sex / category", style=MaterialTheme.typography.labelSmall, color=MaterialTheme.colorScheme.onSurfaceVariant)
        Row(horizontalArrangement=Arrangement.spacedBy(6.dp)) {
            listOf(Sex.FEMALE to "Female", Sex.MALE to "Male", Sex.OTHER to "Other", Sex.UNSPECIFIED to "—").forEach { (v,label) ->
                FilterChip(selected=value==v, onClick={onChange(v)}, label={Text(label)})
            }
        }
        Text("Stored for participant records; it is not used in the mechanical power equation.", style=MaterialTheme.typography.bodySmall, color=MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

@Composable
private fun ToggleLine(label: String, checked: Boolean, onChecked: (Boolean)->Unit) {
    Row(Modifier.fillMaxWidth(), verticalAlignment=Alignment.CenterVertically) { Text(label, Modifier.weight(1f)); Switch(checked=checked, onCheckedChange=onChecked) }
}

private fun decimal(input: String): String = input.filter { it.isDigit() || it == '.' }.let { s -> if (s.count { it=='.' } <= 1) s else s.dropLast(1) }
private fun digits(input: String, max: Int): String = input.filter { it.isDigit() }.take(max)
private fun formatTime(sec: Int): String = "%d:%02d".format(sec/60, sec%60)
