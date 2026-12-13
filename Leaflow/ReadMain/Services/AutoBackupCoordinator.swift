import Foundation

/// 自动备份协调器：在 App 进入后台时判断是否需要触发备份
@MainActor
enum AutoBackupCoordinator {

    /// 检查自动备份条件并在满足时触发。在 didEnterBackground 调用。
    static func triggerIfDue() {
        let prefs = BackupSyncPreferences.shared
        let frequency = prefs.autoBackupFrequency
        guard frequency != .never else { return }

        let controller = CloudSyncController.shared
        guard !controller.isBusy else { return }

        let store = BackupDestinationStore.shared
        let destination = store.active

        // 检查目的地可用性
        switch destination {
        case .iCloud:
            guard BackupService.shared.isICloudAvailable else { return }
        case .webdav:
            guard store.activeWebDAVConfig != nil else { return }
        }

        guard frequency.isDue(lastBackup: prefs.lastAutoBackupDate) else { return }

        // 触发备份
        let categories = prefs.enabled
        let config = store.activeWebDAVConfig
        let displayName = store.activeDisplayName

        controller.backup(
            destination: destination,
            displayName: displayName,
            config: config,
            categories: categories
        )
    }
}
