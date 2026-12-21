import Foundation

final class ProfileStore {
    private let defaults: UserDefaults
    init(defaults: UserDefaults = .standard) { self.defaults = defaults }
    private let profileKey = "fft.profile.v1"
    private let configKey = "fft.config.v1"

    func loadProfile() -> UserProfile {
        guard let data = defaults.data(forKey: profileKey),
              let value = try? JSONDecoder().decode(UserProfile.self, from: data) else { return UserProfile() }
        return value
    }

    func loadConfig() -> TestConfig {
        guard let data = defaults.data(forKey: configKey),
              let value = try? JSONDecoder().decode(TestConfig.self, from: data) else { return TestConfig() }
        return value
    }

    func saveProfile(_ profile: UserProfile) {
        if let data = try? JSONEncoder().encode(profile) { defaults.set(data, forKey: profileKey) }
    }
    func save(profile: UserProfile, config: TestConfig) {
        saveProfile(profile)
        if let data = try? JSONEncoder().encode(config) { defaults.set(data, forKey: configKey) }
    }
}
