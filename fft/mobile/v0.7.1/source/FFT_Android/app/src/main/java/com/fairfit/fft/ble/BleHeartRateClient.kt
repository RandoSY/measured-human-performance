package com.fairfit.fft.ble

import android.annotation.SuppressLint
import android.bluetooth.*
import android.bluetooth.le.ScanCallback
import android.bluetooth.le.ScanFilter
import android.bluetooth.le.ScanResult
import android.bluetooth.le.ScanSettings
import android.content.Context
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.os.ParcelUuid
import com.fairfit.fft.BleDeviceUi
import java.util.UUID

class BleHeartRateClient(
    private val context: Context,
    private val listener: Listener,
) {
    interface Listener {
        fun onScanState(scanning: Boolean)
        fun onDevices(devices: List<BleDeviceUi>)
        fun onConnection(name: String?)
        fun onHeartRate(bpm: Int)
        fun onError(message: String)
    }

    companion object {
        val HRS_UUID: UUID = UUID.fromString("0000180d-0000-1000-8000-00805f9b34fb")
        val HRM_UUID: UUID = UUID.fromString("00002a37-0000-1000-8000-00805f9b34fb")
        val CCCD_UUID: UUID = UUID.fromString("00002902-0000-1000-8000-00805f9b34fb")
    }

    private val main = Handler(Looper.getMainLooper())
    private val btManager = context.getSystemService(BluetoothManager::class.java)
    private val adapter: BluetoothAdapter? get() = btManager?.adapter
    private val seen = linkedMapOf<String, BleDeviceUi>()
    private var gatt: BluetoothGatt? = null
    private var scanning = false

    private val scanCallback = object : ScanCallback() {
        @SuppressLint("MissingPermission")
        override fun onScanResult(callbackType: Int, result: ScanResult) {
            val device = result.device ?: return
            val name = device.name ?: result.scanRecord?.deviceName ?: "Heart-rate sensor"
            seen[device.address] = BleDeviceUi(device.address, name, result.rssi)
            listener.onDevices(seen.values.sortedByDescending { it.rssi })
        }
        override fun onScanFailed(errorCode: Int) {
            scanning = false
            listener.onScanState(false)
            listener.onError("BLE scan failed (code $errorCode).")
        }
    }

    @SuppressLint("MissingPermission")
    fun startScan() {
        val a = adapter ?: run { listener.onError("Bluetooth is not available on this phone."); return }
        if (!a.isEnabled) { listener.onError("Turn Bluetooth on before scanning."); return }
        stopScan()
        seen.clear()
        listener.onDevices(emptyList())
        val scanner = a.bluetoothLeScanner ?: run { listener.onError("BLE scanner unavailable."); return }
        val filter = ScanFilter.Builder().setServiceUuid(ParcelUuid(HRS_UUID)).build()
        val settings = ScanSettings.Builder().setScanMode(ScanSettings.SCAN_MODE_LOW_LATENCY).build()
        scanning = true
        listener.onScanState(true)
        scanner.startScan(listOf(filter), settings, scanCallback)
        main.postDelayed({ stopScan() }, 12_000)
    }

    @SuppressLint("MissingPermission")
    fun stopScan() {
        if (!scanning) return
        runCatching { adapter?.bluetoothLeScanner?.stopScan(scanCallback) }
        scanning = false
        listener.onScanState(false)
    }

    @SuppressLint("MissingPermission")
    fun connect(address: String) {
        stopScan()
        val device = runCatching { adapter?.getRemoteDevice(address) }.getOrNull()
            ?: run { listener.onError("Unable to resolve the selected BLE device."); return }
        gatt?.close()
        gatt = device.connectGatt(context, false, gattCallback, BluetoothDevice.TRANSPORT_LE)
    }

    @SuppressLint("MissingPermission")
    fun disconnect() {
        runCatching { gatt?.disconnect() }
        runCatching { gatt?.close() }
        gatt = null
        listener.onConnection(null)
    }

    private val gattCallback = object : BluetoothGattCallback() {
        @SuppressLint("MissingPermission")
        override fun onConnectionStateChange(gatt: BluetoothGatt, status: Int, newState: Int) {
            if (status != BluetoothGatt.GATT_SUCCESS) {
                main.post { if (gatt === this@BleHeartRateClient.gatt) listener.onConnection(null); listener.onError("Heart-rate connection failed (GATT $status).") }
                runCatching { gatt.close() }
                return
            }
            if (newState == BluetoothProfile.STATE_CONNECTED) {
                main.post { listener.onConnection(gatt.device.name ?: "Heart-rate sensor") }
                gatt.discoverServices()
            } else if (newState == BluetoothProfile.STATE_DISCONNECTED) {
                main.post { listener.onConnection(null) }
            }
        }

        @SuppressLint("MissingPermission")
        override fun onServicesDiscovered(gatt: BluetoothGatt, status: Int) {
            if (status != BluetoothGatt.GATT_SUCCESS) {
                main.post { listener.onError("Could not discover heart-rate service.") }
                return
            }
            val hr = gatt.getService(HRS_UUID)?.getCharacteristic(HRM_UUID)
            if (hr == null) {
                main.post { listener.onError("Device does not expose the standard Heart Rate Measurement characteristic.") }
                return
            }
            gatt.setCharacteristicNotification(hr, true)
            val cccd = hr.getDescriptor(CCCD_UUID)
            if (cccd == null) {
                main.post { listener.onError("Heart-rate notification descriptor not found.") }
                return
            }
            if (Build.VERSION.SDK_INT >= 33) {
                gatt.writeDescriptor(cccd, BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE)
            } else {
                @Suppress("DEPRECATION")
                cccd.value = BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE
                @Suppress("DEPRECATION")
                gatt.writeDescriptor(cccd)
            }
        }

        @Deprecated("Deprecated in Java")
        override fun onCharacteristicChanged(gatt: BluetoothGatt, characteristic: BluetoothGattCharacteristic) {
            handleHeartRate(characteristic.value)
        }

        override fun onCharacteristicChanged(gatt: BluetoothGatt, characteristic: BluetoothGattCharacteristic, value: ByteArray) {
            handleHeartRate(value)
        }

        private fun handleHeartRate(value: ByteArray) {
            val bpm = HeartRateParser.bpm(value) ?: return
            if (bpm in 30..240) main.post { listener.onHeartRate(bpm) }
        }
    }
}
