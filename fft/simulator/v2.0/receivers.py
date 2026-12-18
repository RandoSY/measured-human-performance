"""Generate isolated bench-only receivers from the verified FFT 0.6.1 archives."""
import hashlib,sys,zipfile
from pathlib import Path
src=Path(sys.argv[1] if len(sys.argv)>1 else '.')
out=Path('receivers')
for os,expected in [('Android','e1685fb088d711914d29bc6f89cbc33b71849cd89bb4b4e0d148aa0eff71dc88'),('iOS','81194be1c0eb4b97ecce8d10ac0e8560de551b6848b412d11a917e03e8c41760')]:
    archive=src/f'FFT_{os}_0.6.1.zip'
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=expected:
        raise ValueError('Wrong source archive: '+str(archive))
    if (out/('FFT_'+os)).exists():
        raise FileExistsError('Use a fresh output folder')
    zipfile.ZipFile(archive).extractall(out)

service='8530c180-d805-4991-9049-f5f45abc8b42'
data='8530c181-d805-4991-9049-f5f45abc8b42'
def change(path,replacements):
    s=path.read_text(encoding='utf8')
    for before,after in replacements:
        if before not in s:
            raise ValueError((path,before))
        s=s.replace(before,after)
    path.write_text(s,encoding='utf8')

a=out/'FFT_Android'
(a/'gradlew').chmod(0o755)
change(a/'app/build.gradle.kts',[('applicationId = "com.fairfit.fft"','applicationId = "com.fairfit.fft.lab2"'),('Fair Fitness Tester','FFT Bench'),('FFT 0.6.1 Preview','FFT Bench 2')])
d=a/'app/src/main/java/com/fairfit/fft'
change(d/'ble/BleHeartRateClient.kt',[
 ('0000180d-0000-1000-8000-00805f9b34fb',service),('00002a37-0000-1000-8000-00805f9b34fb',data),
 ('fun onHeartRate(bpm: Int)','fun onHeartRate(bpm: Int)\n        fun receipt(): ByteArray? = null'),
 ('handleHeartRate(characteristic.value)','handleHeartRate(gatt, characteristic.value.copyOf())'),
 ('handleHeartRate(value)','handleHeartRate(gatt, value.copyOf())'),
 ('private fun handleHeartRate(value: ByteArray) {','''@SuppressLint("MissingPermission")
        private fun handleHeartRate(link: BluetoothGatt, value: ByteArray) {
            if(value.size != 6 || value[0].toInt() != 0) return'''),
 ('main.post { listener.onHeartRate(bpm) }','''main.post {
                if (link !== this@BleHeartRateClient.gatt) return@post
                listener.onHeartRate(bpm)
                val state = listener.receipt() ?: return@post
                val ch = link.getService(HRS_UUID)?.getCharacteristic(HRM_UUID) ?: return@post
                val reply = value + state
                if (Build.VERSION.SDK_INT >= 33) {
                    link.writeCharacteristic(ch,reply,BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT)
                } else {
                    ch.writeType=BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT
                    ch.value=reply
                    link.writeCharacteristic(ch)
                }
            }''')])
change(d/'ui/MarchScreen.kt',[
 ('override fun onError(message:String)', '''override fun receipt(): ByteArray {
                val reason=when(m.reason) { "Heart rate reached limit" -> 1; "Signal lost" -> 2; "" -> 0; else -> 3 }
                return listOf(m.spm,m.phase.ordinal,m.limit.coerceIn(0,240),reason,m.baseline,m.peak,m.end ?: 0,m.recovered ?: 0).map { it.toByte() }.toByteArray()
            }
            override fun onError(message:String)'''),
 ('LIVE  •','SIMULATED DATA  •'),('Scan for Polar / BLE','Scan for FFT LAB'),('if(!demo && !saved)','if(false)'),('Start marching','Start bench trial'),
 ('Text(if(seated) "Use a stable chair without wheels. Alternate left and right foot lifts." else "March in place on level ground. Alternate feet.")','Text("Bench only. Keep the phone stationary.")'),
 ('One cadence prompt per footfall. Keep lift consistent. Stop if unwell. Settings are examples.','One cadence prompt per simulated footfall.'),
 ('Personal HR stop limit','Test HR stop limit')])
chooser=next(p for p in (d/'ui').glob('*.kt') if 'fun ModeChooser' in p.read_text())
change(chooser,[('listOf("Seated March","Standing March","Step-Up")','listOf("Seated March","Standing March")'),('Text("Fair Fitness Tester",','Text("SIMULATED DATA",'),('Live • BLE','FFT LAB'),('Demo uses simulated data. Live needs a heart rate monitor.','Bench only. Do not exercise. Use the private FFT LAB transmitter.')])
i=out/'FFT_iOS'
change(i/'FFT_iOS.xcodeproj/project.pbxproj',[('com.fairfit.fft.ios;','com.fairfit.fft.ios.lab2;')])
change(i/'FFT/Info.plist',[('Fair Fitness Tester','FFT Bench 2'),('FFT uses Bluetooth to receive live heart-rate measurements from your standard BLE heart-rate monitor.','FFT Bench exchanges synthetic samples and test state with FFT LAB.')])
change(i/'FFT/HeartRateManager.swift',[('CBUUID(string: "180D")',f'CBUUID(string: "{service}")'),('CBUUID(string: "2A37")',f'CBUUID(string: "{data}")'),
 ('var onHeartRate:', 'var receipt: (() -> [UInt8])?\n    var onHeartRate:'),
 ('onHeartRate?(bpm)','''guard value.count == 6, value.first == 0 else { return }
        onHeartRate?(bpm)
        if let state = receipt?() {
            peripheral.writeValue(value + Data(state), for: characteristic, type: .withResponse)
        }''')])
change(i/'FFT/ContentView.swift',[
 ('h.onHeartRate = { [weak self] value in','''h.receipt = { [weak self] in
            guard let self else { return [] }
            let m = self.m
            let phase: Int
            switch m.phase {
            case .setup: phase = 0
            case .active: phase = 1
            case .paused: phase = 2
            case .recovery: phase = 3
            case .done: phase = 4
            }
            let reason = m.reason == "Heart rate reached limit" ? 1 : (m.reason == "Signal lost" ? 2 : (m.reason.isEmpty ? 0 : 3))
            let values: [Int] = [m.spm,phase,min(m.limit,240),reason,m.baseline,m.peak,m.end ?? 0,m.recovered ?? 0]
            return values.map { UInt8(clamping:$0) }
        }
        h.onHeartRate = { [weak self] value in'''),
 ('exercise("Step-Up", "Platform • power-based cadence", .demo, .live)','Text("SIMULATED DATA • Keep phone stationary")'),('Demo uses simulated data. Live needs a heart rate monitor.','Bench use only. No exercise.'),('Live • BLE','FFT LAB'),('LIVE • "+(session.sensor','SIMULATED DATA • "+(session.sensor'),('Scan for Polar / BLE','Scan for FFT LAB'),('if !m.demo && !saved {','if false {'),('Start marching','Start bench trial'),('Personal HR stop limit','Test HR stop limit'),
 ('Text(name == "Seated March" ? "Use a stable chair without wheels. Alternate left and right foot lifts." : "March in place on level ground. Alternate feet.")','Text("Keep phone stationary. Synthetic signals only.")')])
for root in [i,a]:
    (root/'README.md').write_text('# FFT Bench 2.0\n\nSynthetic data only. Use bench.py --feedback. See the simulator guide. Original FFT 0.6.1 sources are separate.\n')
    for path in [*root.glob('*.patch'),root/'SOURCE_SHA256.txt',root/'README_prior.md',root/'REFERENCE_BASELINE.md']:
        path.unlink(missing_ok=True)
