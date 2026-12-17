import Foundation
import CoreBluetooth

final class HeartRateManager: NSObject {
    static let heartRateService = CBUUID(string: "180D")
    static let heartRateMeasurement = CBUUID(string: "2A37")

    var onScanning: ((Bool) -> Void)?
    var onDevices: (([HRDevice]) -> Void)?
    var onConnection: ((String?) -> Void)?
    var onState: ((String) -> Void)?
    var onEvent: ((String) -> Void)?
    var onHeartRate: ((Int) -> Void)?
    var onError: ((String) -> Void)?

    private var central: CBCentralManager!
    private var found: [UUID: (peripheral: CBPeripheral, device: HRDevice)] = [:]
    private var connected: CBPeripheral?
    private var desiredPeripheralID: UUID?
    private var desiredPeripheralName: String?
    private var intentionalDisconnect = false
    private var reconnectAttempt = 0
    private var reconnectWorkItem: DispatchWorkItem?
    private var scanStopWorkItem: DispatchWorkItem?

    override init() {
        super.init()
        central = CBCentralManager(delegate: self, queue: .main)
        onState?("Initializing Bluetooth")
    }

    var authorizationText: String {
        switch CBManager.authorization {
        case .allowedAlways: return "Allowed"
        case .denied: return "Denied"
        case .restricted: return "Restricted"
        case .notDetermined: return "Not requested"
        @unknown default: return "Unknown"
        }
    }

    func scan() {
        intentionalDisconnect = false
        reconnectWorkItem?.cancel()
        reconnectWorkItem = nil
        guard central.state == .poweredOn else {
            onState?("Bluetooth unavailable")
            onError?(central.state == .unauthorized ? "Bluetooth permission is not available for FFT." : "Turn Bluetooth on, then scan again.")
            return
        }
        stopScan()
        found.removeAll()
        onDevices?([])
        onScanning?(true)
        onState?("Scanning")
        log("Scanning for standard Heart Rate Service (180D)")
        central.scanForPeripherals(withServices: [Self.heartRateService], options: [CBCentralManagerScanOptionAllowDuplicatesKey: false])
        let item = DispatchWorkItem { [weak self] in
            self?.stopScan()
            if self?.connected == nil { self?.onState?("Not connected") }
        }
        scanStopWorkItem = item
        DispatchQueue.main.asyncAfter(deadline: .now() + 12, execute: item)
    }

    func stopScan() {
        scanStopWorkItem?.cancel()
        scanStopWorkItem = nil
        if central?.isScanning == true { central.stopScan() }
        onScanning?(false)
    }

    func connect(id: UUID) {
        stopScan()
        reconnectWorkItem?.cancel()
        reconnectWorkItem = nil
        intentionalDisconnect = false
        guard let entry = found[id] else {
            onError?("Selected heart-rate sensor is no longer available.")
            return
        }
        desiredPeripheralID = id
        desiredPeripheralName = entry.device.name
        reconnectAttempt = 0
        if let old = connected, old.identifier != id { central.cancelPeripheralConnection(old) }
        beginConnect(entry.peripheral, reconnecting: false)
    }

    func disconnect() {
        intentionalDisconnect = true
        desiredPeripheralID = nil
        desiredPeripheralName = nil
        reconnectAttempt = 0
        reconnectWorkItem?.cancel()
        reconnectWorkItem = nil
        stopScan()
        if let p = connected { central.cancelPeripheralConnection(p) }
        connected = nil
        onConnection?(nil)
        onState?("Disconnected")
        log("Disconnected by operator")
    }

    private func beginConnect(_ peripheral: CBPeripheral, reconnecting: Bool) {
        connected = peripheral
        peripheral.delegate = self
        onState?(reconnecting ? "Reconnecting…" : "Connecting…")
        log("\(reconnecting ? "Reconnecting to" : "Connecting to") \(peripheral.name ?? desiredPeripheralName ?? "heart-rate sensor")")
        central.connect(peripheral, options: [CBConnectPeripheralOptionNotifyOnDisconnectionKey: true])
    }

    private func scheduleReconnect() {
        guard !intentionalDisconnect, let id = desiredPeripheralID, central.state == .poweredOn else { return }
        reconnectWorkItem?.cancel()
        reconnectAttempt += 1
        let delay = min(pow(2.0, Double(max(0, reconnectAttempt - 1))), 10.0)
        onState?("Reconnecting in \(Int(delay))s")
        log("Unexpected HR disconnect; reconnect attempt \(reconnectAttempt) in \(Int(delay))s")

        let item = DispatchWorkItem { [weak self] in
            guard let self, !self.intentionalDisconnect, self.central.state == .poweredOn else { return }
            let peripherals = self.central.retrievePeripherals(withIdentifiers: [id])
            guard let peripheral = peripherals.first else {
                self.log("Saved HR sensor not currently retrievable; retrying")
                self.scheduleReconnect()
                return
            }
            self.beginConnect(peripheral, reconnecting: true)
        }
        reconnectWorkItem = item
        DispatchQueue.main.asyncAfter(deadline: .now() + delay, execute: item)
    }

    private func parseHeartRate(_ data: Data) -> Int? {
        guard data.count >= 2 else { return nil }
        let bytes = [UInt8](data)
        let flags = bytes[0]
        let is16Bit = (flags & 0x01) != 0
        if is16Bit {
            guard bytes.count >= 3 else { return nil }
            return Int(UInt16(bytes[1]) | (UInt16(bytes[2]) << 8))
        }
        return Int(bytes[1])
    }

    private func log(_ message: String) { onEvent?(message) }
}

extension HeartRateManager: CBCentralManagerDelegate {
    func centralManagerDidUpdateState(_ central: CBCentralManager) {
        switch central.state {
        case .poweredOn:
            onState?(connected == nil ? "Not connected" : "Connected")
            log("Bluetooth powered on")
            if !intentionalDisconnect, desiredPeripheralID != nil, connected == nil { scheduleReconnect() }
        case .poweredOff:
            onState?("Bluetooth off")
            log("Bluetooth powered off")
        case .unauthorized:
            onState?("Bluetooth denied")
            onError?("Bluetooth access is disabled for FFT. Enable it in Settings → Privacy & Security → Bluetooth.")
        case .unsupported:
            onState?("Bluetooth unsupported")
        case .resetting:
            onState?("Bluetooth resetting")
        case .unknown:
            onState?("Bluetooth unavailable")
        @unknown default:
            onState?("Bluetooth unavailable")
        }
    }

    func centralManager(_ central: CBCentralManager, didDiscover peripheral: CBPeripheral,
                        advertisementData: [String : Any], rssi RSSI: NSNumber) {
        let name = peripheral.name ?? (advertisementData[CBAdvertisementDataLocalNameKey] as? String) ?? "Heart-rate sensor"
        let device = HRDevice(id: peripheral.identifier, name: name, rssi: RSSI.intValue)
        found[peripheral.identifier] = (peripheral, device)
        onDevices?(found.values.map(\.device).sorted { $0.rssi > $1.rssi })
    }

    func centralManager(_ central: CBCentralManager, didConnect peripheral: CBPeripheral) {
        connected = peripheral
        reconnectWorkItem?.cancel()
        reconnectWorkItem = nil
        reconnectAttempt = 0
        desiredPeripheralID = peripheral.identifier
        desiredPeripheralName = peripheral.name ?? desiredPeripheralName
        peripheral.delegate = self
        onConnection?(desiredPeripheralName ?? "Heart-rate sensor")
        onState?("Discovering HR service…")
        log("BLE link connected; discovering Heart Rate Service")
        peripheral.discoverServices([Self.heartRateService])
    }

    func centralManager(_ central: CBCentralManager, didFailToConnect peripheral: CBPeripheral, error: Error?) {
        if connected?.identifier == peripheral.identifier { connected = nil }
        onConnection?(nil)
        onState?("Connection failed")
        log("HR connection failed: \(error?.localizedDescription ?? "unknown error")")
        onError?("Heart-rate connection failed: \(error?.localizedDescription ?? "unknown error")")
        scheduleReconnect()
    }

    func centralManager(_ central: CBCentralManager, didDisconnectPeripheral peripheral: CBPeripheral,
                        timestamp: CFAbsoluteTime, isReconnecting: Bool, error: Error?) {
        if connected?.identifier == peripheral.identifier { connected = nil }
        onConnection?(nil)
        let detail = error?.localizedDescription ?? "link closed"
        log("HR sensor disconnected: \(detail)")
        if intentionalDisconnect {
            onState?("Disconnected")
        } else {
            onState?("Disconnected — recovery pending")
            scheduleReconnect()
        }
    }
}

extension HeartRateManager: CBPeripheralDelegate {
    func peripheral(_ peripheral: CBPeripheral, didDiscoverServices error: Error?) {
        if let error {
            onState?("Service discovery failed")
            onError?("Could not discover heart-rate service: \(error.localizedDescription)")
            return
        }
        guard let service = peripheral.services?.first(where: { $0.uuid == Self.heartRateService }) else {
            onState?("Heart Rate Service missing")
            onError?("Device does not expose the standard Heart Rate Service (180D).")
            return
        }
        onState?("Discovering HR measurement…")
        log("Heart Rate Service found")
        peripheral.discoverCharacteristics([Self.heartRateMeasurement], for: service)
    }

    func peripheral(_ peripheral: CBPeripheral, didDiscoverCharacteristicsFor service: CBService, error: Error?) {
        if let error {
            onState?("Characteristic discovery failed")
            onError?("Could not discover heart-rate measurement: \(error.localizedDescription)")
            return
        }
        guard let characteristic = service.characteristics?.first(where: { $0.uuid == Self.heartRateMeasurement }) else {
            onState?("HR measurement missing")
            onError?("Heart Rate Measurement characteristic (2A37) not found.")
            return
        }
        onState?("Subscribing to HR…")
        log("Heart Rate Measurement (2A37) found; enabling notifications")
        peripheral.setNotifyValue(true, for: characteristic)
    }

    func peripheral(_ peripheral: CBPeripheral, didUpdateNotificationStateFor characteristic: CBCharacteristic, error: Error?) {
        if let error {
            onState?("HR subscription failed")
            onError?("Could not enable live heart-rate notifications: \(error.localizedDescription)")
            return
        }
        if characteristic.isNotifying {
            onState?("Connected · HR notifications active")
            log("Live HR notifications active")
        }
    }

    func peripheral(_ peripheral: CBPeripheral, didUpdateValueFor characteristic: CBCharacteristic, error: Error?) {
        guard error == nil, characteristic.uuid == Self.heartRateMeasurement, let value = characteristic.value,
              let bpm = parseHeartRate(value), (30...240).contains(bpm) else { return }
        onHeartRate?(bpm)
    }
}
