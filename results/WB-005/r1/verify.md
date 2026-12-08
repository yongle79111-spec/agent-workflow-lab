# WB-005 r1 脚本验证记录（Muse 一审）
日期：2026-12-08。方法：脚本验证 + 抽查（增量复核，不逐行全量重算）。

## 1. 排程复制算（复现 Schedule.dailySlots）
- 规则：08:30 起，每 30 分钟，到 20:00 为止；跳过 [11:30, 13:00)。
- 候选点：23 个（08:30-19:30 每 30 分钟）；跳过 3 个（11:30、12:00、12:30）。
- 结果：20 个：08:30, 09:00, 09:30, 10:00, 10:30, 11:00, 13:00, 13:30, 14:00, 14:30, 15:00, 15:30, 16:00, 16:30, 17:00, 17:30, 18:00, 18:30, 19:00, 19:30
- 与 SPEC/ README 的“19 个点、下午从 13:30 开始”矛盾：代码多出 13:00（见一审 MF-1）。

## 2. pbxproj 与磁盘文件清单对照
- 磁盘文件：20 个（README、SPEC、pbxproj 本身不进工程）。
- Swift/Plist 文件共 17 个，逐一在 pbxproj 的 PBXFileReference 与 Sources 中找到；缺失：无。
- iOS target Sources：7 个（Shared 3 个 + iOS 4 个）；watch target Sources：11 个（Shared 4 个 + watch 7 个）。

## 3. 文本对照
- iOS 4 个 Swift 文件含 UNUserNotificationCenter：否；含 NotificationScheduler：否。
- NotificationScheduler.swift 含 #if os(watchOS)：是；授权 options [.alert, .badge]；content.sound = nil：是。
- iOS Info.plist 含 armv7：是；引用 LaunchScreen 但无 LaunchScreen.storyboard 文件：是；无 Assets.xcassets：是。
- markCompleted/markMissed 只出现在 watchOS/WatchViewModel.swift 与 watchOS/ReminderView.swift；iOS 端无调用；TodayStats 不在任何 SyncManager 的同步字段中。

## 4. 未做
- 未编译（无 Mac）、未真机验证、UI 预览 artifact 未能定位故未核对。
