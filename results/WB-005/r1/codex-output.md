Reading prompt from stdin...
OpenAI Codex v0.164.0-alpha.9
--------
workdir: /home/hatch
model: gpt-6.1-sol
provider: openai
approval: never
sandbox: read-only
reasoning effort: low
reasoning summaries: none
session id: 01a255bd-15dd-7ed1-bc37-39dc250608d8
--------
user
你是铁三角的终审（Codex 角色：规划 + 终审）。任务 WB-005：终审 EyeRest 护眼提醒应用的代码，对照 SPEC.md 独立复核，不改代码。

## 终审尺度（用户规则，2026-12-07，必须逐字遵守）
- 只否决实质性问题：数字算错、结论与证据矛盾、编造价格或条款、把未核实费用冒充完整总价。
- 以下不得作为不通过的理由：要求审稿人手工重算全部月度行（应审方法加抽查）；对已按条件试算标注的费用再要求独立证据；每轮提出与上一轮无关的新证据形式要求。
- 终审须区分“必须修正”与“建议改进”，后者不否决通过。

## 背景
用户长时间盯电脑，眼睛发胀干涩、看远处模糊；提醒要带动作（看远处、站起来活动、伸伸手），只在 Apple Watch 上震动弹窗，手机不弹；每天（含周末）08:30-20:00 每 30 分钟一次，午饭 11:30-13:00 跳过；每次休息 30-40 秒默认 35 秒；暂停手表点一下（30 分钟/60 分钟/直到恢复，默认 60 分钟自动恢复）；个人自用不上架。2026-12-08 实测 18 次跟上约 8 次，30 分钟不烦，30-40 秒刚好，晚上眼睛轻松一点，决定直接做。已知未验证：没在 Xcode 编译过（无 Mac，最大阻碍）、免费账号每 7 天重签、跨天需当天打开一次手表应用、不能自动检测飞书会议、不能检测是否真的看远处站起来、手表型号/watchOS 版本未确认。

## Muse 一审结论与发现（供你独立复核，不要只复述）

# WB-005 r1 首审（Muse，监工）

## 结论：不通过 FAIL（有 4 项实质 must-fix，修完后可重审；建议不挡通过）

审查对象：EyeRest 20 个文件（清单与 SHA-256 见 inputs/WB-005-review-pack.md），对照 SPEC.md。
方法：脚本验证 + 抽查（增量复核，不逐行全量重算；见 results/WB-005/r1/verify.md）。

## 已验证通过的项

- **Watch-only 设计成立**：iOS 端 4 个 Swift 文件均不含 `UNUserNotificationCenter` 与 `NotificationScheduler`；`NotificationScheduler.swift` 全文件包在 `#if os(watchOS)` 内，且只编进 watch target；通知授权只要 `[.alert, .badge]`，`content.sound = nil`；iOS Info.plist 注释明说不排通知。
- **暂停逻辑符合 SPEC**：30 分钟 / 60 分钟 / 直到恢复（7 天代理值），默认 60 分钟，`resume()` 清掉；通知快捷动作“暂停 1 小时”与之对应；PauseView 明说飞书会议不会自动暂停。
- **休息倒计时符合 SPEC**：默认 35 秒，可选 30/35/40（iOS 分段选择器）；三步走（看远处 → 站起来 → 伸伸手）；开始/结束各震一下；数完自动关闭，不用点“完成”。
- **工程清单一致**：磁盘 20 个文件；pbxproj 的 Sources：iOS target 7 个（Shared 3 个 + iOS 4 个）、watch target 11 个（Shared 4 个 + watch 7 个），与磁盘逐一对上；两个 Info.plist 的 Bundle ID 与 pbxproj 一致（com.wang.eyerest / com.wang.eyerest.watchapp）；iOS 17.0、watchOS 10.0、Xcode 16、DEVELOPMENT_TEAM 为空（待用户填自己的 Team，符合预期）。
- **文案与实测一致**：标题“眼睛休息一下”、正文“看远处，站起来活动”与 2026-12-08 实测用语相同。
- **同步设计合理**：WatchConnectivity Application Context 双向同步设置；设置 Codable；iOS 改设置即保存即同步。

## Must-fix（实质问题，4 项）

### MF-1：一天提醒点数算错——代码排出 20 个，SPEC/ README 说 19 个（含 13:00 分歧）
- SPEC §二与 README 列出 19 个点，下午从 13:30 开始；`Schedule.dailySlots` 的午饭跳过条件是 `cursor >= 11:30 && cursor < 13:00`，只跳过 11:30、12:00、12:30 三个点，**13:00 也会被排**。
- 脚本复制算（08:30 起每 30 分钟、到 20:00 为止、跳过 [11:30, 13:00)）：23 个候选点 − 3 = **20 个**，含 13:00。连 `Schedule.swift` 自己的注释都写“跳过（11:30、12:00、12:30 三个点）”，与 SPEC 的 19 个自相矛盾。
- 修法（二选一，必须统一三处）：(a) 若 13:00 本就该提醒（午饭 13:00 结束），把 SPEC 与 README 改成 20 个点、下午从 13:00 开始；(b) 若下午必须从 13:30 开始，把跳过条件改成含 13:00，并在 SPEC/README/代码注释三处写清。不得只改一处。

### MF-2：手表“下次提醒”倒计时显示错误——超过 1 小时会显示成 115:00 这种
- `WatchViewModel.nextSlotCountdownText` 把总分钟数直接按 MM:SS 格式化：`minutes = seconds / 60`，再 `"%02d:%02d"`。
- 下一条提醒超过 1 小时是常态（例如 11:05 下一条是 13:00，相隔 115 分钟；19:35 之后下一条是明天 08:30，相隔约 775 分钟），会显示成 **"115:00" / "775:00"**，用户看不懂。
- 修法：改成时:分:秒（或直接显示下次提醒的钟点，如“下次提醒 13:00”）。

### MF-3：通知“开始休息”动作名不副实——README 说点它就进入倒计时，代码里什么都不做
- README 写“点通知上的‘开始休息’会打开手表应用并进入休息倒计时”；`NotificationController.didReceive` 对 `EYE_REST_START` 只是 `break`，注释自认“打开应用后由 ContentView 的‘现在休息一下’等价流程接管”，但 ContentView 打开后是主界面，不是 ReminderView，用户还得再点一次“现在休息一下”。
- 修法（二选一）：(a) 实现点动作后自动进入 ReminderView（例如用 UserDefaults/AppStorage 标志位）；(b) 把 README 改成实话：点动作只打开应用，还需再点“现在休息一下”。注释里“这里只记一次打开”也不属实——代码里并没有记。

### MF-4：手机“今天跟上/错过”永远是 0——统计只在手表上记，从不同步到手机
- `markCompleted()` / `markMissed()` 只存在于 watchOS 的 WatchViewModel；`TodayStats` 不走 WatchConnectivity 同步（两边 SyncManager 只传 `EyeRestSettings`）；iOS 的 SettingsViewModel.stats 只从本机 UserDefaults 加载、从不被更新。
- 但 iOS ContentView 有“今天”一节显示跟上/错过次数，README 也写“手机上：……今天的次数”——手机上永远显示 0 次 / 0 次，与文案矛盾。
- 修法（二选一）：(a) 把 TodayStats 也同步到手机；(b) 删掉手机上的“今天”一节与 README 相关文案。

## 建议（不挡通过）

- **S-1**：iOS Info.plist 引用 `UILaunchStoryboardName = LaunchScreen`，但工程里没有 LaunchScreen.storyboard，也没有 Assets.xcassets / App 图标。首次在 Mac 上打开时核对：删掉该键或补文件，并补图标资源。
- **S-2**：iOS Info.plist 的 `UIRequiredDeviceCapabilities` 含已过时的 `armv7`，iOS 17 只跑 arm64 设备，首次编译时核对是否应删掉。
- **S-3**：`ReminderView` 用 `Timer.scheduledTimer` 闭包直接改 `@State remaining`，在真机上核对倒计时是否可靠刷新；不可靠时改 `Timer.publish` + `onReceive`。
- **S-4**：“直到我恢复”在代码里是 7 天代理值（`pauseUntilNeverInterval`），SPEC/README 只字未提；且暂停超过 2 天时 `nextSlot` 只看今天+明天会返回 nil，手表显示“今天已结束”，实际是暂停中。把 7 天代理值写进 SPEC/README，并把该文案改成“已暂停”。
- **S-5**：两端 ViewModel 的 `settings` didSet 都会在收到同步时再发回去（回声风险）；真机上核对无往复同步，必要时在接收端加相等判断再赋值。
- **S-6**：手表 ContentView 把“08:30–20:00”写死在文案里，应改用 `settings.workWindowLabel`，否则以后改时间段文案会错。
- **S-7**：`NotificationScheduler.swift` 尾部有一段已作废的“00:05 兜底”长注释（自认“没有意义，改为……”），建议删掉，免得后人误读。
- **S-8**：`TodayStats.todayKey` 的 DateFormatter 未定 locale/时区；手表与手机各存一份时建议显式固定，避免跨时区边界清零异常。

## 未验证项（本次审查的上限，如实记录）

1. **没有在 Xcode 里编译、安装、跑通过**（无 Mac）。以上结论只覆盖“代码文本与 SPEC 的一致性”，不能证明零编译错误；首次在 Mac 上打开很可能要修几个编译错误（README 已如实写明）。
2. **没有真机验证**：手表是否真的只震不响、通知动作、WatchConnectivity 同步、跨天重排、7 天重签均未验证；手表型号与 watchOS 版本未确认（代码按 watchOS 10.0 起步）。
3. **UI 预览未能复核**：本对话的可点 UI 预览在 artifact 目录中未能定位（目录仅有“Muse 仪表盘”），预览与代码是否一致未能独立核对；代码侧的 UI 文案与布局（35 秒圆圈、三步、大的暂停按钮）与 SPEC 相符。
4. **Mac 是最大阻碍**：以上 must-fix 即便修完，仍需一台 Mac + Xcode + 用户 Apple ID 才能装到手表上；该阻碍不影响“代码与 SPEC 是否一致”的审查结论，但决定这份代码何时能真正用上。

## 下一步

- 交 Codex 做终审；终审结论以 Codex 为准。
- Must-fix 修不修、怎么修（MF-1/MF-3/MF-4 各有二选一），等用户决定，不擅自改代码。

---


## 你的任务
1. 独立复核一审的 4 项 must-fix 是否成立（请自己重算：按 Schedule.dailySlots 的规则算一天几个点、含不含 13:00；检查 WatchViewModel.nextSlotCountdownText 在超过 1 小时时的显示；检查 NotificationController 对“开始休息”动作的处理与 README 的说法；检查 TodayStats 是否同步到手机、手机“今天”一节显示什么）。
2. 再独立检查有无一审漏掉的实质问题：时间表、午饭跳过、Watch-only、35 秒倒计时、暂停逻辑、震动、自动结束、手机仅设置；pbxproj 与文件清单；Info.plist；明显 Swift 编译隐患（只列你从文本能确定的，不要假装编译过）。
3. 给出终审结论：PASS 或 FAIL，并分开列 must-fix 清单（逐条，含证据：文件与行级依据）和建议清单（不挡通过）。明确说明：无 Mac 无法编译验证这一上限是否影响你的结论；Mac/编译阻碍是否改变结论。
4. 最后附一行：终审模型、用量 token 数（若可知）。

## 交付物全文（20 个文件）

### README.md
```
# 眼睛休息（EyeRest）——个人用护眼提醒

## 这是什么

给一个人自己用的 iPhone + Apple Watch 提醒应用，不上架 App Store。

你是长时间伏案盯电脑的人，一盯就是一个多小时，有时候都不知道盯了多久，眼睛发胀、发干，看远处模糊。这个应用不只响一下，而是到点在手表上震一下，带你做一件事：看远处，站起来活动，伸伸手，休息 30–40 秒。

2026-12-08 用手机自带提醒实测了一天：18 次里跟上了约 8 次，中间被别的事打断比较多；30 分钟一次不烦，30–40 秒休息刚好能挤出来，晚上眼睛轻松了一点。所以直接按这个节奏做成应用，不再继续测。

## 用起来是什么样

手表是主角，手机只用来设置：

- 手表主界面：下次提醒的倒计时，今天跟上了几次、错过了几次，一个很大的“暂停”按钮，还有一个“现在休息一下”按钮。
- 提醒一到：手表震一下，全屏显示“眼睛休息一下 / 看远处，站起来活动”，中间一个圆圈倒计时，默认 35 秒。开始震一下，结束再震一下，数完自动关掉，不用点“完成”。倒计时分三步走：先看远处，再站起来活动，最后伸伸手。
- 开会暂停：手表上点一下暂停，可以选 30 分钟、60 分钟、直到我恢复。默认 60 分钟，到时自动恢复；想提前恢复，回主界面点“恢复提醒”就行。通知上也有一个“暂停 1 小时”的快捷按钮。
- 手机上：开关、休息时长（30 / 35 / 40 秒）、工作时间、午饭跳过、暂停、今天的次数。手机上不弹提醒，提醒只在手表上。

## 固定下来的节奏

- 每天都提醒，含周末。
- 每天 08:30–20:00，每 30 分钟一次。
- 午饭 11:30–13:00 自动跳过。
- 一天的提醒点一共 19 个：08:30、09:00、09:30、10:00、10:30、11:00、13:30、14:00、14:30、15:00、15:30、16:00、16:30、17:00、17:30、18:00、18:30、19:00、19:30。20:00 是结束时间，本身不是提醒点。
- 提醒默认只震动，不出声。
- 暂停期间不提醒，暂停结束自动恢复。

## 文件地图

```
EyeRest/
├── README.md                      本文件
├── SPEC.md                        需求清单：已确认 / 默认 / 未验证
├── EyeRest.xcodeproj/
│   └── project.pbxproj            Xcode 工程（iOS + watchOS 两个 target）
├── Shared/                        iPhone 与手表共用的逻辑
│   ├── EyeRestSettings.swift      设置模型：开关、35 秒、08:30–20:00、午饭跳过、暂停
│   ├── Schedule.swift             排程：一天 19 个提醒点、下一条、是否暂停中
│   ├── ReminderTexts.swift        提醒文案
│   └── NotificationScheduler.swift  只在手表上排本地通知（iPhone 端不用它）
├── iOS/                           iPhone 端：只做设置，不发提醒
│   ├── EyeRestApp.swift
│   ├── ContentView.swift          设置页
│   ├── SettingsViewModel.swift
│   ├── PhoneSyncManager.swift     用 WatchConnectivity 把设置发到手表
│   └── Info.plist                 Bundle ID：com.wang.eyerest
└── watchOS/                       手表端：提醒的唯一执行端
    ├── EyeRestWatchApp.swift
    ├── ContentView.swift          主界面：倒计时 + 大暂停按钮
    ├── ReminderView.swift         全屏休息倒计时，开始/结束各震一下
    ├── PauseView.swift            暂停 30 分钟 / 60 分钟 / 直到我恢复
    ├── WatchViewModel.swift
    ├── WatchSyncManager.swift     接收 iPhone 的设置、回传手表的暂停
    ├── NotificationController.swift  点通知进来时的界面与快捷动作
    └── Info.plist                 Bundle ID：com.wang.eyerest.watchapp
```

关键设计只有一句话：通知由手表自己排、自己发，不由 iPhone 发过来，这样提醒才只出现在手表上。iPhone 端的代码里没有任何排提醒的逻辑。

设置同步走 WatchConnectivity：iPhone 改完设置，手表收到就保存并重新排提醒；手表点暂停，也会把设置发回 iPhone，两边保持一致。

## 在 Mac 上安装（需要一台 Mac + Xcode）

这一步不能省，也没法在这台云端电脑上替你做——下面是实话，写在“没验证的事”里。

准备：

1. 一台 Mac，装好最新版 Xcode（从 App Store 免费下载）。
2. 你的 Apple ID（不用付费开发者账号，免费的个人账号就能装自己用的应用）。
3. 你的 iPhone 15 Pro 和 Apple Watch，数据线，手表戴在手上、已解锁。
4. 把整个 `EyeRest` 文件夹拷到 Mac 上。

安装步骤：

1. 在 Mac 上双击打开 `EyeRest.xcodeproj`。
2. 左边点最上面的 `EyeRest` 工程，选 iPhone 的 target `EyeRest`，再点 `Signing & Capabilities`。
3. 把 `Team` 改成你的 Apple ID（点 `Add Account…` 登录就行），勾上 `Automatically manage signing`。
4. 把 `Bundle Identifier` 改成你自己的、没人用过的名字，例如 `com.你的名字.eyerest`。手表那个 target 的 Bundle ID 也要跟着改，例如 `com.你的名字.eyerest.watchapp`，前面必须和 iPhone 的一致。
   - 为什么要改：`com.wang.eyerest` 只是占位名字，别人可能已经用过，签名会失败。
5. 同样给手表 target `EyeRestWatch` 选好同一个 Team。
6. 把 iPhone 用数据线连上 Mac，在 Xcode 顶部的设备栏选你的 iPhone。
7. 点运行（▶）。第一次会提示信任：去 iPhone 的“设置 → 通用 → VPN 与设备管理”里，信任你的 Apple ID 开发者证书。
8. 装好后打开手表上的“眼睛休息”，点“允许通知”。iPhone 上打开应用看一眼设置，确认同步过去了。
9. 之后更新：改完代码，在同一台 Mac 上再点一次运行就行；不用重新走一遍信任。

免费个人账号的已知限制：

- 应用每 7 天需要重新签名一次，也就是每 7 天要在 Mac 上再点一次运行，否则应用会打不开。这是苹果对免费个人账号的规定，不是这个应用的问题。
- 免费账号不能上架 App Store，也不能发给别人装——本来就是你自己用，正好。

## 没验证的事（实话）

1. **没有在 Xcode 里编译过。** 这份代码是在没有 Mac 的云端电脑上写的，Xcode 工程、Swift 代码都没有真正编译、安装、跑通过。第一次在 Mac 上打开时，很可能要修几个编译错误（比如 SwiftUI 在 watchOS 上的 API 细节、通知场景的写法）。不要把它当成“已经能装”的成品。
2. **不能自动知道你在开会。** 你的会在飞书上，日历里没有，手表也读不到飞书，所以只能靠你点一下暂停。
3. **手表要戴着、解锁了、没开勿扰 / 睡眠 / 剧场模式，提醒才会震。** 手表没电、没戴、开了勿扰，提醒就收不到。
4. **不能检测你到底有没有看远处、站起来。** 今天的“跟上 / 错过”只记你有没有走完倒计时，是诚实计数，不是眼睛检测。
5. **跨天要打开一次手表应用。** 本地通知是提前一天排好的；每天的提醒排好后，当天不用管。但第二天的提醒，需要你当天打开一次手表应用（或从 iPhone 同步一次设置）才会重新排好。如果一整天都没打开手表应用，第二天可能没有提醒。这是本地通知方案的已知限制，不假装它能全自动跨天。
6. **提醒时间是本地通知，不是服务器推送。** 好处是不用联网、不用服务器；坏处是第 5 条那个跨天限制。
7. **虚拟机装 macOS 跑 Xcode 不推荐。** 技术上有人这么试，但不稳定，也不符合苹果的规定，签名和装到手表上最后还是要一台真的 Mac。Mac 是目前最大的阻碍，这一点在动手前已经跟你确认过。

## 如果装上后发现不对

- 提醒没震：先看手表是不是戴着、解锁了、没开勿扰；再看手表应用里的开关是不是开着、是不是在暂停中；再打开一次手表应用，让它重新排提醒。
- 提醒弹到手机上了：说明装的不是这个版本，或者 iPhone 上还留着 2026-12-08 测试用的系统提醒。把测试用的 18 条提醒删掉，只留手表应用。
- 7 天后打不开：按上面第 9 步，在 Mac 上重新点一次运行。

```

### SPEC.md
```
# 眼睛休息（EyeRest）——需求清单

日期：2026-12-08。来源：用户本人在语音里一次一次确认的，不是推测。

## 一、已确认的需求（用户亲口说的）

### 问题
- 每天长时间伏案盯电脑，连续盯 1 个多小时，有时候都不知道盯了多久。
- 工作一直吸住注意力，眼睛移不开。
- 眼睛发胀、干涩，看远处模糊。
- 以前没试过手机闹钟，也没试过 20-20-20 法则。

### 提醒要带动作，不只响一下
- 提醒要带用户做点什么：看远处，站起来活动，伸伸手。
- 像手表那种“该休息一下、站立一下”的提示就比较好。

### 设备与提醒去向
- 设备：iPhone 15 Pro + Apple Watch。
- 提醒只在手表上弹（震动 / 弹窗），手机上不要弹。
- 个人自己用，不用上架 App Store。

### 时间与频率
- 工作日 08:30–20:00，每 30 分钟一次。
- 周末也提醒（2026-12-08 20:38 确认）。
- 午饭 11:30–13:00 自动跳过，不提醒。

### 休息时长
- 每次休息 30–40 秒，1 分钟太长。
- 默认 35 秒，用户可在 30 / 35 / 40 秒里选。

### 暂停
- 开会时要暂停。
- 会都在飞书上，日历里没有，所以不能靠日历自动暂停。
- 暂停方式：用户自己在手表上点一下。
- 暂停选项：30 分钟 / 60 分钟 / 直到我恢复；默认 60 分钟，到时自动恢复，点一下可提前恢复。

### 测试与决定
- 2026-12-08 实测：18 条 iPhone 提醒（09:00–11:00、13:30–19:30，每 30 分钟），跟上了约 8 次，中间被别的事打断比较多。
- 30 分钟一次不烦；30–40 秒休息刚好能挤出来。
- 到晚上眼睛轻松了一点（2026-12-08 20:38，用户亲口说）。
- 用户 2026-12-08 20:37 决定：不用再测，直接做。

## 二、默认项（用户没回答，由我先定好，写在这里）

- 提醒只震动，不出声。
- 休息倒计时数完自动结束，不用点“完成”。
- 一天 19 个提醒点（08:30–19:30，跳过午饭），20:00 是结束时间，不是提醒点。
- 今天的“跟上 / 错过”只记次数。
- Bundle ID 先用占位名 `com.wang.eyerest`，装的时候必须改成自己的。
- iOS 17.0、watchOS 10.0 起步；Xcode 16。

这些默认项都可以改，改一处设置就行，不用改逻辑。

## 三、未验证 / 未决定的事

1. **没有在 Xcode 里编译、安装、跑通过。** 没有 Mac，这是目前最大的阻碍。第一次在 Mac 上打开，很可能要修几个编译错误。
2. **免费个人账号每 7 天要重新签名一次。** 这是苹果的规定，不是猜测，但没在这台设备上实际走通过。
3. **跨天要打开一次手表应用才会排第二天的提醒。** 这是本地通知方案的已知限制，已写进 README，不假装全自动。
4. **不能自动检测飞书会议，不能检测用户是否真的看远处、站起来。** 只能记点没点、走没走完倒计时。
5. **周末的工作时间默认和工作日一样（08:30–20:00）。** 用户只说了周末也提醒，没说周末是不是同一个时间段；先按同一个做，如需改，改设置里的起止时间。
6. **手表型号、watchOS 版本未确认。** 只知道有 Apple Watch，没确认具体型号和系统版本；代码按 watchOS 10.0 起步写，老手表可能装不上。
7. **没有确认过用户有没有 Mac、能不能借到 Mac。** 用户手边只有 Windows，Mac 的事还在想。

```

### EyeRest.xcodeproj/project.pbxproj
```
// !$*UTF8*$!
{
	archiveVersion = 1;
	classes = {
	};
	objectVersion = 56;
	objects = {

/* Begin PBXBuildFile section */
		100000000000000000000001 /* EyeRestSettings.swift in Sources */ = {isa = PBXBuildFile; fileRef = 200000000000000000000001 /* EyeRestSettings.swift */; };
		100000000000000000000002 /* Schedule.swift in Sources */ = {isa = PBXBuildFile; fileRef = 200000000000000000000002 /* Schedule.swift */; };
		100000000000000000000003 /* ReminderTexts.swift in Sources */ = {isa = PBXBuildFile; fileRef = 200000000000000000000003 /* ReminderTexts.swift */; };
		100000000000000000000004 /* NotificationScheduler.swift in Sources */ = {isa = PBXBuildFile; fileRef = 200000000000000000000004 /* NotificationScheduler.swift */; };
		100000000000000000000011 /* EyeRestApp.swift in Sources */ = {isa = PBXBuildFile; fileRef = 200000000000000000000011 /* EyeRestApp.swift */; };
		100000000000000000000012 /* ContentView.swift in Sources */ = {isa = PBXBuildFile; fileRef = 200000000000000000000012 /* ContentView.swift */; };
		100000000000000000000013 /* SettingsViewModel.swift in Sources */ = {isa = PBXBuildFile; fileRef = 200000000000000000000013 /* SettingsViewModel.swift */; };
		100000000000000000000014 /* PhoneSyncManager.swift in Sources */ = {isa = PBXBuildFile; fileRef = 200000000000000000000014 /* PhoneSyncManager.swift */; };
		100000000000000000000021 /* EyeRestWatchApp.swift in Sources */ = {isa = PBXBuildFile; fileRef = 200000000000000000000021 /* EyeRestWatchApp.swift */; };
		100000000000000000000022 /* ContentView.swift in Sources */ = {isa = PBXBuildFile; fileRef = 200000000000000000000022 /* ContentView.swift */; };
		100000000000000000000023 /* ReminderView.swift in Sources */ = {isa = PBXBuildFile; fileRef = 200000000000000000000023 /* ReminderView.swift */; };
		100000000000000000000024 /* PauseView.swift in Sources */ = {isa = PBXBuildFile; fileRef = 200000000000000000000024 /* PauseView.swift */; };
		100000000000000000000025 /* WatchViewModel.swift in Sources */ = {isa = PBXBuildFile; fileRef = 200000000000000000000025 /* WatchViewModel.swift */; };
		100000000000000000000026 /* WatchSyncManager.swift in Sources */ = {isa = PBXBuildFile; fileRef = 200000000000000000000026 /* WatchSyncManager.swift */; };
		100000000000000000000027 /* NotificationController.swift in Sources */ = {isa = PBXBuildFile; fileRef = 200000000000000000000027 /* NotificationController.swift */; };
		100000000000000000000031 /* EyeRestWatch.app in Embed Watch Content */ = {isa = PBXBuildFile; fileRef = 200000000000000000000031 /* EyeRestWatch.app */; settings = {ATTRIBUTES = (RemoveHeadersOnCopy, ); }; };
/* End PBXBuildFile section */

/* Begin PBXContainerItemProxy section */
		300000000000000000000001 /* PBXContainerItemProxy */ = {isa = PBXContainerItemProxy; containerPortal = 400000000000000000000001 /* Project object */; proxyType = 1; remoteGlobalIDString = 500000000000000000000002 /* EyeRestWatch */; remoteInfo = EyeRestWatch; };
/* End PBXContainerItemProxy section */

/* Begin PBXCopyFilesBuildPhase section */
		600000000000000000000001 /* Embed Watch Content */ = {isa = PBXCopyFilesBuildPhase; buildActionMask = 2147483647; dstPath = "$(CONTENTS_FOLDER_PATH)/Watch"; dstSubfolderSpec = 16; files = (100000000000000000000031 /* EyeRestWatch.app in Embed Watch Content */, ); name = "Embed Watch Content"; runOnlyForDeploymentPostprocessing = 0; };
/* End PBXCopyFilesBuildPhase section */

/* Begin PBXFileReference section */
		200000000000000000000001 /* EyeRestSettings.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = EyeRestSettings.swift; sourceTree = "<group>"; };
		200000000000000000000002 /* Schedule.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = Schedule.swift; sourceTree = "<group>"; };
		200000000000000000000003 /* ReminderTexts.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = ReminderTexts.swift; sourceTree = "<group>"; };
		200000000000000000000004 /* NotificationScheduler.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = NotificationScheduler.swift; sourceTree = "<group>"; };
		200000000000000000000011 /* EyeRestApp.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = EyeRestApp.swift; sourceTree = "<group>"; };
		200000000000000000000012 /* ContentView.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = ContentView.swift; sourceTree = "<group>"; };
		200000000000000000000013 /* SettingsViewModel.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = SettingsViewModel.swift; sourceTree = "<group>"; };
		200000000000000000000014 /* PhoneSyncManager.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = PhoneSyncManager.swift; sourceTree = "<group>"; };
		200000000000000000000015 /* Info.plist */ = {isa = PBXFileReference; lastKnownFileType = text.plist.xml; path = Info.plist; sourceTree = "<group>"; };
		200000000000000000000021 /* EyeRestWatchApp.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = EyeRestWatchApp.swift; sourceTree = "<group>"; };
		200000000000000000000022 /* ContentView.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = ContentView.swift; sourceTree = "<group>"; };
		200000000000000000000023 /* ReminderView.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = ReminderView.swift; sourceTree = "<group>"; };
		200000000000000000000024 /* PauseView.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = PauseView.swift; sourceTree = "<group>"; };
		200000000000000000000025 /* WatchViewModel.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = WatchViewModel.swift; sourceTree = "<group>"; };
		200000000000000000000026 /* WatchSyncManager.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = WatchSyncManager.swift; sourceTree = "<group>"; };
		200000000000000000000027 /* NotificationController.swift */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = NotificationController.swift; sourceTree = "<group>"; };
		200000000000000000000028 /* Info.plist */ = {isa = PBXFileReference; lastKnownFileType = text.plist.xml; path = Info.plist; sourceTree = "<group>"; };
		200000000000000000000030 /* EyeRest.app */ = {isa = PBXFileReference; explicitFileType = wrapper.application; includeInIndex = 0; path = EyeRest.app; sourceTree = BUILT_PRODUCTS_DIR; };
		200000000000000000000031 /* EyeRestWatch.app */ = {isa = PBXFileReference; explicitFileType = wrapper.application; includeInIndex = 0; path = EyeRestWatch.app; sourceTree = BUILT_PRODUCTS_DIR; };
/* End PBXFileReference section */

/* Begin PBXFrameworksBuildPhase section */
		700000000000000000000001 /* Frameworks */ = {isa = PBXFrameworksBuildPhase; buildActionMask = 2147483647; files = (); runOnlyForDeploymentPostprocessing = 0; };
		700000000000000000000002 /* Frameworks */ = {isa = PBXFrameworksBuildPhase; buildActionMask = 2147483647; files = (); runOnlyForDeploymentPostprocessing = 0; };
/* End PBXFrameworksBuildPhase section */

/* Begin PBXGroup section */
		800000000000000000000001 = {isa = PBXGroup; children = (800000000000000000000002 /* Shared */, 800000000000000000000003 /* iOS */, 800000000000000000000004 /* watchOS */, 800000000000000000000005 /* Products */); sourceTree = "<group>"; };
		800000000000000000000002 /* Shared */ = {isa = PBXGroup; children = (200000000000000000000001 /* EyeRestSettings.swift */, 200000000000000000000002 /* Schedule.swift */, 200000000000000000000003 /* ReminderTexts.swift */, 200000000000000000000004 /* NotificationScheduler.swift */); path = Shared; sourceTree = "<group>"; };
		800000000000000000000003 /* iOS */ = {isa = PBXGroup; children = (200000000000000000000011 /* EyeRestApp.swift */, 200000000000000000000012 /* ContentView.swift */, 200000000000000000000013 /* SettingsViewModel.swift */, 200000000000000000000014 /* PhoneSyncManager.swift */, 200000000000000000000015 /* Info.plist */); path = iOS; sourceTree = "<group>"; };
		800000000000000000000004 /* watchOS */ = {isa = PBXGroup; children = (200000000000000000000021 /* EyeRestWatchApp.swift */, 200000000000000000000022 /* ContentView.swift */, 200000000000000000000023 /* ReminderView.swift */, 200000000000000000000024 /* PauseView.swift */, 200000000000000000000025 /* WatchViewModel.swift */, 200000000000000000000026 /* WatchSyncManager.swift */, 200000000000000000000027 /* NotificationController.swift */, 200000000000000000000028 /* Info.plist */); path = watchOS; sourceTree = "<group>"; };
		800000000000000000000005 /* Products */ = {isa = PBXGroup; children = (200000000000000000000030 /* EyeRest.app */, 200000000000000000000031 /* EyeRestWatch.app */); name = Products; sourceTree = "<group>"; };
/* End PBXGroup section */

/* Begin PBXNativeTarget section */
		500000000000000000000001 /* EyeRest */ = {isa = PBXNativeTarget; buildConfigurationList = 900000000000000000000001 /* Build configuration list for PBXNativeTarget "EyeRest" */; buildPhases = (600000000000000000000001 /* Embed Watch Content */, 700000000000000000000001 /* Frameworks */, 110000000000000000000001 /* Sources */, 120000000000000000000001 /* Resources */); buildRules = (); dependencies = (130000000000000000000001 /* PBXTargetDependency */); name = EyeRest; productName = EyeRest; productReference = 200000000000000000000030 /* EyeRest.app */; productType = "com.apple.product-type.application"; };
		500000000000000000000002 /* EyeRestWatch */ = {isa = PBXNativeTarget; buildConfigurationList = 900000000000000000000002 /* Build configuration list for PBXNativeTarget "EyeRestWatch" */; buildPhases = (700000000000000000000002 /* Frameworks */, 110000000000000000000002 /* Sources */, 120000000000000000000002 /* Resources */); buildRules = (); dependencies = (); name = EyeRestWatch; productName = EyeRestWatch; productReference = 200000000000000000000031 /* EyeRestWatch.app */; productType = "com.apple.product-type.application.watchapp2"; };
/* End PBXNativeTarget section */

/* Begin PBXProject section */
		400000000000000000000001 /* Project object */ = {isa = PBXProject; attributes = {BuildIndependentTargetsInParallel = 1; LastSwiftUpdateCheck = 1600; LastUpgradeCheck = 1600; TargetAttributes = {500000000000000000000001 /* EyeRest */ = {CreatedOnToolsVersion = 16.0; }; 500000000000000000000002 /* EyeRestWatch */ = {CreatedOnToolsVersion = 16.0; }; }; }; buildConfigurationList = 900000000000000000000003 /* Build configuration list for PBXProject "EyeRest" */; compatibilityVersion = "Xcode 16.0"; developmentRegion = zh_CN; hasScannedForEncodings = 0; knownRegions = (zh_CN, en, Base); mainGroup = 800000000000000000000001; productRefGroup = 800000000000000000000005 /* Products */; projectDirPath = ""; projectRoot = ""; targets = (500000000000000000000001 /* EyeRest */, 500000000000000000000002 /* EyeRestWatch */); };
/* End PBXProject section */

/* Begin PBXResourcesBuildPhase section */
		120000000000000000000001 /* Resources */ = {isa = PBXResourcesBuildPhase; buildActionMask = 2147483647; files = (); runOnlyForDeploymentPostprocessing = 0; };
		120000000000000000000002 /* Resources */ = {isa = PBXResourcesBuildPhase; buildActionMask = 2147483647; files = (); runOnlyForDeploymentPostprocessing = 0; };
/* End PBXResourcesBuildPhase section */

/* Begin PBXSourcesBuildPhase section */
		110000000000000000000001 /* Sources */ = {isa = PBXSourcesBuildPhase; buildActionMask = 2147483647; files = (100000000000000000000001 /* EyeRestSettings.swift in Sources */, 100000000000000000000002 /* Schedule.swift in Sources */, 100000000000000000000003 /* ReminderTexts.swift in Sources */, 100000000000000000000011 /* EyeRestApp.swift in Sources */, 100000000000000000000012 /* ContentView.swift in Sources */, 100000000000000000000013 /* SettingsViewModel.swift in Sources */, 100000000000000000000014 /* PhoneSyncManager.swift in Sources */); runOnlyForDeploymentPostprocessing = 0; };
		110000000000000000000002 /* Sources */ = {isa = PBXSourcesBuildPhase; buildActionMask = 2147483647; files = (100000000000000000000001 /* EyeRestSettings.swift in Sources */, 100000000000000000000002 /* Schedule.swift in Sources */, 100000000000000000000003 /* ReminderTexts.swift in Sources */, 100000000000000000000004 /* NotificationScheduler.swift in Sources */, 100000000000000000000021 /* EyeRestWatchApp.swift in Sources */, 100000000000000000000022 /* ContentView.swift in Sources */, 100000000000000000000023 /* ReminderView.swift in Sources */, 100000000000000000000024 /* PauseView.swift in Sources */, 100000000000000000000025 /* WatchViewModel.swift in Sources */, 100000000000000000000026 /* WatchSyncManager.swift in Sources */, 100000000000000000000027 /* NotificationController.swift in Sources */); runOnlyForDeploymentPostprocessing = 0; };
/* End PBXSourcesBuildPhase section */

/* Begin PBXTargetDependency section */
		130000000000000000000001 /* PBXTargetDependency */ = {isa = PBXTargetDependency; target = 500000000000000000000002 /* EyeRestWatch */; targetProxy = 300000000000000000000001 /* PBXContainerItemProxy */; };
/* End PBXTargetDependency section */

/* Begin XCBuildConfiguration section */
		140000000000000000000001 /* Debug */ = {isa = XCBuildConfiguration; buildSettings = {ALWAYS_SEARCH_USER_PATHS = NO; ASSETCATALOG_COMPILER_GENERATE_SWIFT_ASSET_SYMBOL_EXTENSIONS = YES; CLANG_ANALYZER_NONNULL = YES; CLANG_CXX_LANGUAGE_STANDARD = "gnu++20"; CODE_SIGN_STYLE = Automatic; CURRENT_PROJECT_VERSION = 1; DEVELOPMENT_TEAM = ""; ENABLE_USER_SCRIPT_SANDBOXING = YES; GCC_C_LANGUAGE_STANDARD = gnu17; INFOPLIST_FILE = iOS/Info.plist; IPHONEOS_DEPLOYMENT_TARGET = 17.0; LD_RUNPATH_SEARCH_PATHS = ("$(inherited)", "@executable_path/Frameworks"); MARKETING_VERSION = 1.0; PRODUCT_BUNDLE_IDENTIFIER = com.wang.eyerest; PRODUCT_NAME = "$(TARGET_NAME)"; SWIFT_VERSION = 5.0; TARGETED_DEVICE_FAMILY = "1,2"; }; name = Debug; };
		140000000000000000000002 /* Release */ = {isa = XCBuildConfiguration; buildSettings = {ALWAYS_SEARCH_USER_PATHS = NO; ASSETCATALOG_COMPILER_GENERATE_SWIFT_ASSET_SYMBOL_EXTENSIONS = YES; CLANG_ANALYZER_NONNULL = YES; CLANG_CXX_LANGUAGE_STANDARD = "gnu++20"; CODE_SIGN_STYLE = Automatic; CURRENT_PROJECT_VERSION = 1; DEVELOPMENT_TEAM = ""; ENABLE_USER_SCRIPT_SANDBOXING = YES; GCC_C_LANGUAGE_STANDARD = gnu17; INFOPLIST_FILE = iOS/Info.plist; IPHONEOS_DEPLOYMENT_TARGET = 17.0; LD_RUNPATH_SEARCH_PATHS = ("$(inherited)", "@executable_path/Frameworks"); MARKETING_VERSION = 1.0; PRODUCT_BUNDLE_IDENTIFIER = com.wang.eyerest; PRODUCT_NAME = "$(TARGET_NAME)"; SWIFT_VERSION = 5.0; TARGETED_DEVICE_FAMILY = "1,2"; }; name = Release; };
		140000000000000000000011 /* Debug */ = {isa = XCBuildConfiguration; buildSettings = {ALWAYS_SEARCH_USER_PATHS = NO; ASSETCATALOG_COMPILER_GENERATE_SWIFT_ASSET_SYMBOL_EXTENSIONS = YES; CLANG_ANALYZER_NONNULL = YES; CODE_SIGN_STYLE = Automatic; CURRENT_PROJECT_VERSION = 1; DEVELOPMENT_TEAM = ""; INFOPLIST_FILE = watchOS/Info.plist; MARKETING_VERSION = 1.0; PRODUCT_BUNDLE_IDENTIFIER = com.wang.eyerest.watchapp; PRODUCT_NAME = "$(TARGET_NAME)"; SKIP_INSTALL = YES; SWIFT_VERSION = 5.0; TARGETED_DEVICE_FAMILY = 4; WATCHOS_DEPLOYMENT_TARGET = 10.0; }; name = Debug; };
		140000000000000000000012 /* Release */ = {isa = XCBuildConfiguration; buildSettings = {ALWAYS_SEARCH_USER_PATHS = NO; ASSETCATALOG_COMPILER_GENERATE_SWIFT_ASSET_SYMBOL_EXTENSIONS = YES; CLANG_ANALYZER_NONNULL = YES; CODE_SIGN_STYLE = Automatic; CURRENT_PROJECT_VERSION = 1; DEVELOPMENT_TEAM = ""; INFOPLIST_FILE = watchOS/Info.plist; MARKETING_VERSION = 1.0; PRODUCT_BUNDLE_IDENTIFIER = com.wang.eyerest.watchapp; PRODUCT_NAME = "$(TARGET_NAME)"; SKIP_INSTALL = YES; SWIFT_VERSION = 5.0; TARGETED_DEVICE_FAMILY = 4; WATCHOS_DEPLOYMENT_TARGET = 10.0; }; name = Release; };
		140000000000000000000021 /* Debug */ = {isa = XCBuildConfiguration; buildSettings = {ALWAYS_SEARCH_USER_PATHS = NO; ASSETCATALOG_COMPILER_GENERATE_SWIFT_ASSET_SYMBOL_EXTENSIONS = YES; CLANG_ANALYZER_NONNULL = YES; CLANG_CXX_LANGUAGE_STANDARD = "gnu++20"; CODE_SIGN_STYLE = Automatic; CURRENT_PROJECT_VERSION = 1; DEBUG_INFORMATION_FORMAT = dwarf; DEVELOPMENT_TEAM = ""; ENABLE_USER_SCRIPT_SANDBOXING = YES; GCC_C_LANGUAGE_STANDARD = gnu17; IPHONEOS_DEPLOYMENT_TARGET = 17.0; MARKETING_VERSION = 1.0; PRODUCT_BUNDLE_IDENTIFIER = com.wang.eyerest; PRODUCT_NAME = "$(TARGET_NAME)"; SWIFT_VERSION = 5.0; }; name = Debug; };
		140000000000000000000022 /* Release */ = {isa = XCBuildConfiguration; buildSettings = {ALWAYS_SEARCH_USER_PATHS = NO; ASSETCATALOG_COMPILER_GENERATE_SWIFT_ASSET_SYMBOL_EXTENSIONS = YES; CLANG_ANALYZER_NONNULL = YES; CLANG_CXX_LANGUAGE_STANDARD = "gnu++20"; CODE_SIGN_STYLE = Automatic; CURRENT_PROJECT_VERSION = 1; DEBUG_INFORMATION_FORMAT = "dwarf-with-dsym"; DEVELOPMENT_TEAM = ""; ENABLE_USER_SCRIPT_SANDBOXING = YES; GCC_C_LANGUAGE_STANDARD = gnu17; IPHONEOS_DEPLOYMENT_TARGET = 17.0; MARKETING_VERSION = 1.0; PRODUCT_BUNDLE_IDENTIFIER = com.wang.eyerest; PRODUCT_NAME = "$(TARGET_NAME)"; SWIFT_VERSION = 5.0; }; name = Release; };
/* End XCBuildConfiguration section */

/* Begin XCConfigurationList section */
		900000000000000000000001 /* Build configuration list for PBXNativeTarget "EyeRest" */ = {isa = XCConfigurationList; buildConfigurations = (140000000000000000000001 /* Debug */, 140000000000000000000002 /* Release */); defaultConfigurationIsVisible = 0; defaultConfigurationName = Release; };
		900000000000000000000002 /* Build configuration list for PBXNativeTarget "EyeRestWatch" */ = {isa = XCConfigurationList; buildConfigurations = (140000000000000000000011 /* Debug */, 140000000000000000000012 /* Release */); defaultConfigurationIsVisible = 0; defaultConfigurationName = Release; };
		900000000000000000000003 /* Build configuration list for PBXProject "EyeRest" */ = {isa = XCConfigurationList; buildConfigurations = (140000000000000000000021 /* Debug */, 140000000000000000000022 /* Release */); defaultConfigurationIsVisible = 0; defaultConfigurationName = Release; };
/* End XCConfigurationList section */
	};
	rootObject = 400000000000000000000001 /* Project object */;
}

```

### Shared/EyeRestSettings.swift
```swift
import Foundation

/// 共享的设置模型：iPhone 端与手表端共用同一份定义。
/// 同步方式：iPhone 通过 WatchConnectivity 的 Application Context
/// 把 JSON 发到手表；手表是提醒的唯一执行端。
public struct EyeRestSettings: Codable, Equatable {

    /// 总开关。关掉后手表不再排任何提醒。
    public var isEnabled: Bool = true

    /// 提醒间隔（分钟）。已确认固定为 30，不提供改动入口，
    /// 避免误触改乱节奏；如需改，改这里并同步到手表。
    public var intervalMinutes: Int = 30

    /// 每次休息时长（秒）。用户可选 30 / 35 / 40，默认 35。
    public var restDurationSeconds: Int = 35

    /// 工作窗口：每天 08:30–20:00，含周末。
    public var workStartHour: Int = 8
    public var workStartMinute: Int = 30
    public var workEndHour: Int = 20
    public var workEndMinute: Int = 0

    /// 午饭自动跳过：11:30–13:00。
    public var lunchSkipEnabled: Bool = true
    public var lunchStartHour: Int = 11
    public var lunchStartMinute: Int = 30
    public var lunchEndHour: Int = 13
    public var lunchEndMinute: Int = 0

    /// 暂停截止时间。nil 表示未暂停。
    /// 暂停 30 分钟 / 60 分钟时填入对应时间；
    /// “直到我恢复”时填入一个很远的时间（见 Schedule.pauseUntilNever），
    /// 恢复时再清掉。
    public var pauseUntil: Date? = nil

    public static let allowedRestDurations = [30, 35, 40]

    public init() {}

    public var restDurationLabel: String { "\(restDurationSeconds) 秒" }

    public var workWindowLabel: String {
        String(format: "%02d:%02d–%02d:%02d",
               workStartHour, workStartMinute, workEndHour, workEndMinute)
    }

    public var lunchWindowLabel: String {
        String(format: "%02d:%02d–%02d:%02d",
               lunchStartHour, lunchStartMinute, lunchEndHour, lunchEndMinute)
    }
}

/// 当天统计：完成 / 错过。只记数量，不记任何健康数据，
/// 也不检测用户到底有没有看远处、站起来——那是做不到的。
public struct TodayStats: Codable, Equatable {
    public var dateKey: String = TodayStats.todayKey()
    public var completed: Int = 0
    public var missed: Int = 0

    public init() {}

    public static func todayKey(for date: Date = Date()) -> String {
        let f = DateFormatter()
        f.calendar = Calendar(identifier: .gregorian)
        f.dateFormat = "yyyy-MM-dd"
        return f.string(from: date)
    }

    /// 跨天后清零。
    public mutating func resetIfNeeded() {
        let key = Self.todayKey()
        if key != dateKey {
            dateKey = key
            completed = 0
            missed = 0
        }
    }
}

/// 本地持久化。iPhone 与手表各自存一份（不共用 App Group，
/// 因为个人免费 provisioning 下 App Group 常常配不通；
/// 同步走 WatchConnectivity，见 iOS/PhoneSyncManager 与
/// watchOS/WatchSyncManager）。
public enum SettingsStore {
    private static let settingsKey = "EyeRest.settings.v1"
    private static let statsKey = "EyeRest.todayStats.v1"

    public static func loadSettings() -> EyeRestSettings {
        guard let data = UserDefaults.standard.data(forKey: settingsKey),
              let s = try? JSONDecoder().decode(EyeRestSettings.self, from: data)
        else { return EyeRestSettings() }
        return s
    }

    public static func saveSettings(_ settings: EyeRestSettings) {
        if let data = try? JSONEncoder().encode(settings) {
            UserDefaults.standard.set(data, forKey: settingsKey)
        }
    }

    public static func loadStats() -> TodayStats {
        guard let data = UserDefaults.standard.data(forKey: statsKey),
              var s = try? JSONDecoder().decode(TodayStats.self, from: data)
        else { return TodayStats() }
        s.resetIfNeeded()
        return s
    }

    public static func saveStats(_ stats: TodayStats) {
        if let data = try? JSONEncoder().encode(stats) {
            UserDefaults.standard.set(data, forKey: statsKey)
        }
    }
}

```

### Shared/NotificationScheduler.swift
```swift
#if os(watchOS)
import Foundation
import UserNotifications

/// 只在手表端调用。关键设计：通知由手表自己排、自己发，
/// 而不是由 iPhone 发过来——这样提醒才只出现在手表上。
///
/// - 不用远程推送，不用服务器，不用联网；
/// - 只请求 alert（弹窗）权限，不请求声音（默认只震动，见 SPEC）；
/// - 每次排当天剩余的全部提醒点；每天早上、改设置、改暂停后
///   都重新排一遍（先清掉旧的，再按新规则排）。
///
/// 注意：iPhone 端禁止调用此类。iPhone 只做设置同步，
/// 绝不在 iPhone 上排提醒，否则提醒会弹到手机上，
/// 违背“只推手表”的要求。
public enum WatchNotificationScheduler {

    public static func requestAuthorization() {
        UNUserNotificationCenter.current().requestAuthorization(
            options: [.alert, .badge]
        ) { _, _ in }
        // 提醒动作：开始休息 / 暂停 1 小时。
        // 动作本身不发声音，靠手表震动。
        let start = UNNotificationAction(
            identifier: ReminderTexts.startActionIdentifier,
            title: "开始休息",
            options: [.foreground]
        )
        let pause = UNNotificationAction(
            identifier: ReminderTexts.pauseActionIdentifier,
            title: "暂停 1 小时",
            options: []
        )
        let category = UNNotificationCategory(
            identifier: ReminderTexts.categoryIdentifier,
            actions: [start, pause],
            intentIdentifiers: [],
            options: []
        )
        UNUserNotificationCenter.current().setNotificationCategories([category])
    }

    /// 重新排当天剩余的提醒。`now` 之后、暂停之外的点才排。
    public static func reschedule(settings: EyeRestSettings, now: Date = Date()) {
        let center = UNUserNotificationCenter.current()
        center.removeAllPendingNotificationRequests()
        guard settings.isEnabled else { return }

        let calendar = Calendar.current
        let slots = Schedule.dailySlots(for: now, settings: settings, calendar: calendar)
            .filter { $0 > now && !Schedule.isPaused(at: $0, settings: settings) }

        for slot in slots {
            let content = UNMutableNotificationContent()
            content.title = ReminderTexts.title
            content.body = ReminderTexts.body
            content.categoryIdentifier = ReminderTexts.categoryIdentifier
            // 不设 sound：默认只震动、不出声。
            content.sound = nil
            content.badge = 0

            let comps = calendar.dateComponents(
                [.year, .month, .day, .hour, .minute], from: slot
            )
            let trigger = UNCalendarNotificationTrigger(dateMatching: comps, repeats: false)
            let id = "eyerest-\(slot.timeIntervalSince1970)"
            let request = UNNotificationRequest(
                identifier: id, content: content, trigger: trigger
            )
            center.add(request)
        }
    }

    /// 明天 00:05 自动再排一次的兜底：本应用在每天
    /// 00:05 排一个静默触发点没有意义，改为——每次手表
    /// 应用打开、每次设置同步到达、每次暂停变化时都调用
    /// reschedule；同时在每天第一个提醒点之前，
    /// 应用若在后台会被系统唤醒一次（见 watchOS/App 入口注释）。
    /// 若用户一整天都没打开手表应用，仍以当天已排好的
    /// 本地通知为准；跨天后需打开一次应用或收到一次同步
    /// 才会排第二天的提醒。这是本地通知方案的已知限制，
    /// 已写入 README 与 SPEC，不假装它能全自动跨天。
    public static func cancelAll() {
        UNUserNotificationCenter.current().removeAllPendingNotificationRequests()
    }
}
#endif

```

### Shared/ReminderTexts.swift
```swift
import Foundation

/// 提醒文案。只做一件事：把动作说清楚。
/// 实测（2026-12-08）用的就是同一句话，用户已确认。
public enum ReminderTexts {
    public static let title = "眼睛休息一下"
    public static let body = "看远处，站起来活动"
    public static let restSteps = [
        "1. 看远处，放松眼睛",
        "2. 站起来，活动一下",
        "3. 伸伸手，动动肩膀",
    ]
    public static let categoryIdentifier = "EYE_REST"
    public static let startActionIdentifier = "EYE_REST_START"
    public static let pauseActionIdentifier = "EYE_REST_PAUSE"
}

```

### Shared/Schedule.swift
```swift
import Foundation

/// 排程逻辑（纯函数，不碰通知、不碰 UI，iPhone 与手表共用）。
///
/// 已确认的规则：
/// - 每天 08:30–20:00，每 30 分钟一次，含周末；
/// - 午饭 11:30–13:00 自动跳过；
/// - 暂停期间不提醒，暂停结束自动恢复。
///
/// 由此算出一天的提醒点（20:00 是结束时间，本身不是提醒点）：
/// 08:30, 09:00, 09:30, 10:00, 10:30, 11:00,
/// 13:30, 14:00, 14:30, 15:00, 15:30, 16:00,
/// 16:30, 17:00, 17:30, 18:00, 18:30, 19:00, 19:30
/// 共 19 次。2026-12-08 用系统提醒实测时是 09:00–11:00 与
/// 13:30–19:30 共 18 次，那是因为当天从 09:00 才开始测，
/// 不是正式排程。
public enum Schedule {

    /// “直到我恢复”在技术上没有无限期，用 7 天后表示；
    /// 用户点恢复时会立即清掉，不会真的等 7 天。
    public static let pauseUntilNeverInterval: TimeInterval = 7 * 24 * 3600

    public static func dailySlots(
        for day: Date,
        settings: EyeRestSettings,
        calendar: Calendar = Calendar.current
    ) -> [Date] {
        var slots: [Date] = []
        var cursor = startOfWork(on: day, settings: settings, calendar: calendar)
        let end = endOfWork(on: day, settings: settings, calendar: calendar)
        let lunchStart = lunchStart(on: day, settings: settings, calendar: calendar)
        let lunchEnd = lunchEnd(on: day, settings: settings, calendar: calendar)

        while cursor < end {
            // 午饭窗口内的点直接跳过（11:30、12:00、12:30 三个点）。
            if !(settings.lunchSkipEnabled && cursor >= lunchStart && cursor < lunchEnd) {
                slots.append(cursor)
            }
            guard let next = calendar.date(
                byAdding: .minute,
                value: settings.intervalMinutes,
                to: cursor
            ) else { break }
            cursor = next
        }
        return slots
    }

    /// 现在之后最近的一个提醒点；没有则返回 nil（今天已结束）。
    public static func nextSlot(
        after now: Date,
        settings: EyeRestSettings,
        calendar: Calendar = Calendar.current
    ) -> Date? {
        // 先看今天剩余的点。
        for slot in dailySlots(for: now, settings: settings, calendar: calendar) {
            if slot > now && !isPaused(at: slot, settings: settings) {
                return slot
            }
        }
        // 今天没了：看明天的第一个点（暂停若跨天也一并判断）。
        guard let tomorrow = calendar.date(byAdding: .day, value: 1, to: now) else {
            return nil
        }
        for slot in dailySlots(for: tomorrow, settings: settings, calendar: calendar) {
            if !isPaused(at: slot, settings: settings) {
                return slot
            }
        }
        return nil
    }

    /// 该时刻是否处于暂停中。
    public static func isPaused(at date: Date, settings: EyeRestSettings) -> Bool {
        guard let until = settings.pauseUntil else { return false }
        return date < until
    }

    public static func pauseRemaining(
        at now: Date,
        settings: EyeRestSettings
    ) -> TimeInterval? {
        guard let until = settings.pauseUntil, until > now else { return nil }
        return until.timeIntervalSince(now)
    }

    // MARK: - 一天内的边界时间

    public static func startOfWork(
        on day: Date,
        settings: EyeRestSettings,
        calendar: Calendar = Calendar.current
    ) -> Date {
        calendar.date(
            bySettingHour: settings.workStartHour,
            minute: settings.workStartMinute,
            second: 0,
            of: day
        ) ?? day
    }

    public static func endOfWork(
        on day: Date,
        settings: EyeRestSettings,
        calendar: Calendar = Calendar.current
    ) -> Date {
        calendar.date(
            bySettingHour: settings.workEndHour,
            minute: settings.workEndMinute,
            second: 0,
            of: day
        ) ?? day
    }

    public static func lunchStart(
        on day: Date,
        settings: EyeRestSettings,
        calendar: Calendar = Calendar.current
    ) -> Date {
        calendar.date(
            bySettingHour: settings.lunchStartHour,
            minute: settings.lunchStartMinute,
            second: 0,
            of: day
        ) ?? day
    }

    public static func lunchEnd(
        on day: Date,
        settings: EyeRestSettings,
        calendar: Calendar = Calendar.current
    ) -> Date {
        calendar.date(
            bySettingHour: settings.lunchEndHour,
            minute: settings.lunchEndMinute,
            second: 0,
            of: day
        ) ?? day
    }
}

/// 暂停选项：手表暂停页的三个选择。
public enum PauseOption: String, CaseIterable, Identifiable {
    case thirtyMinutes = "30 分钟"
    case sixtyMinutes = "60 分钟"
    case untilResume = "直到我恢复"

    public var id: String { rawValue }

    /// 默认 60 分钟，到时自动恢复；点一下可提前恢复。
    public static let `default`: PauseOption = .sixtyMinutes

    public func pauseUntil(from now: Date = Date()) -> Date {
        switch self {
        case .thirtyMinutes:
            return now.addingTimeInterval(30 * 60)
        case .sixtyMinutes:
            return now.addingTimeInterval(60 * 60)
        case .untilResume:
            return now.addingTimeInterval(Schedule.pauseUntilNeverInterval)
        }
    }
}

```

### iOS/ContentView.swift
```swift
import SwiftUI

/// iPhone 端：设置页。没有提醒弹窗，没有倒计时，
/// 提醒只在手表上。
struct ContentView: View {
    @EnvironmentObject private var store: SettingsViewModel

    var body: some View {
        NavigationView {
            Form {
                Section(header: Text("提醒总开关")) {
                    Toggle("眼睛休息提醒", isOn: $store.settings.isEnabled)
                    Text(store.nextSlotText)
                        .font(.footnote)
                        .foregroundColor(.secondary)
                }

                Section(header: Text("节奏（已按你的测试定好）")) {
                    HStack {
                        Text("每 30 分钟一次")
                        Spacer()
                        Text("固定")
                            .foregroundColor(.secondary)
                    }
                    Picker("每次休息", selection: $store.settings.restDurationSeconds) {
                        ForEach(EyeRestSettings.allowedRestDurations, id: \.self) { seconds in
                            Text("\(seconds) 秒").tag(seconds)
                        }
                    }
                    .pickerStyle(.segmented)
                    Text("休息时：看远处，站起来活动，伸伸手。")
                        .font(.footnote)
                        .foregroundColor(.secondary)
                }

                Section(header: Text("时间")) {
                    HStack {
                        Text("每天")
                        Spacer()
                        Text(store.settings.workWindowLabel)
                    }
                    HStack {
                        Text("午饭自动跳过")
                        Spacer()
                        Text(store.settings.lunchWindowLabel)
                    }
                    Text("含周末。午饭 11:30–13:00 不提醒。")
                        .font(.footnote)
                        .foregroundColor(.secondary)
                }

                Section(header: Text("开会暂停")) {
                    if store.isPaused {
                        Text(store.pauseRemainingText ?? "已暂停")
                        Button("现在恢复提醒") { store.resume() }
                    } else {
                        Text("你的会在飞书上，日历里没有，所以不能自动暂停。开会时在手表上点一下暂停最方便，也可以在这里点。")
                            .font(.footnote)
                            .foregroundColor(.secondary)
                        Button("暂停 30 分钟") { store.pause(.thirtyMinutes) }
                        Button("暂停 60 分钟") { store.pause(.sixtyMinutes) }
                        Button("暂停，直到我恢复") { store.pause(.untilResume) }
                    }
                }

                Section(header: Text("今天")) {
                    HStack {
                        Text("跟上了")
                        Spacer()
                        Text("\(store.stats.completed) 次")
                    }
                    HStack {
                        Text("错过了")
                        Spacer()
                        Text("\(store.stats.missed) 次")
                    }
                    Text("只记次数，不检测你到底有没有看远处、站起来。")
                        .font(.footnote)
                        .foregroundColor(.secondary)
                }

                Section(header: Text("提醒去哪了？")) {
                    Text("提醒只在 Apple Watch 上震动弹出，不会在这台手机上弹。想改设置来这里改，改完会自动同步到手表。")
                        .font(.footnote)
                        .foregroundColor(.secondary)
                }
            }
            .navigationTitle("眼睛休息")
            .onAppear { PhoneSyncManager.shared.activate() }
            .onReceive(
                NotificationCenter.default.publisher(
                    for: .eyeRestSettingsDidChange
                )
            ) { note in
                if let s = note.object as? EyeRestSettings {
                    store.settings = s
                }
            }
        }
    }
}

struct ContentView_Previews: PreviewProvider {
    static var previews: some View {
        ContentView().environmentObject(SettingsViewModel())
    }
}

```

### iOS/EyeRestApp.swift
```swift
import SwiftUI

/// iPhone 端入口：只做设置与查看，不发提醒。
/// 提醒只在手表上排、只在手表上响。
@main
struct EyeRestApp: App {
    @StateObject private var store = SettingsViewModel()

    var body: some Scene {
        WindowGroup {
            ContentView()
                .environmentObject(store)
        }
    }
}

```

### iOS/Info.plist
```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>CFBundleDevelopmentRegion</key>
	<string>zh_CN</string>
	<key>CFBundleDisplayName</key>
	<string>眼睛休息</string>
	<key>CFBundleExecutable</key>
	<string>$(EXECUTABLE_NAME)</string>
	<key>CFBundleIdentifier</key>
	<string>com.wang.eyerest</string>
	<key>CFBundleInfoDictionaryVersion</key>
	<string>6.0</string>
	<key>CFBundleName</key>
	<string>EyeRest</string>
	<key>CFBundlePackageType</key>
	<string>$(PRODUCT_BUNDLE_PACKAGE_TYPE)</string>
	<key>CFBundleShortVersionString</key>
	<string>1.0</string>
	<key>CFBundleVersion</key>
	<string>1</string>
	<key>LSRequiresIPhoneOS</key>
	<true/>
	<key>UIApplicationSceneManifest</key>
	<dict>
		<key>UIApplicationSupportsMultipleScenes</key>
		<false/>
	</dict>
	<key>UIApplicationSupportsIndirectInputEvents</key>
	<true/>
	<key>UILaunchStoryboardName</key>
	<string>LaunchScreen</string>
	<key>UIRequiredDeviceCapabilities</key>
	<array>
		<string>armv7</string>
	</array>
	<key>UISupportedInterfaceOrientations</key>
	<array>
		<string>UIInterfaceOrientationPortrait</string>
	</array>
	<!-- 注意：iPhone 端不注册任何通知类别、不排任何本地通知。
	     提醒只在手表端排（见 Shared/NotificationScheduler.swift）。 -->
</dict>
</plist>

```

### iOS/PhoneSyncManager.swift
```swift
import Foundation
import WatchConnectivity

/// iPhone → 手表同步：用 WatchConnectivity 的 Application Context
/// 把设置 JSON 发过去。手表收到后保存并重新排提醒。
/// 这是单向的“设置下发”；手表上的暂停操作也会反向发回
///（见 watchOS/WatchSyncManager），保证两边一致。
final class PhoneSyncManager: NSObject, WCSessionDelegate {
    static let shared = PhoneSyncManager()
    private override init() { super.init() }

    func activate() {
        guard WCSession.isSupported() else { return }
        let session = WCSession.default
        session.delegate = self
        session.activate()
    }

    func send(settings: EyeRestSettings) {
        guard WCSession.isSupported() else { return }
        guard let data = try? JSONEncoder().encode(settings) else { return }
        do {
            try WCSession.default.updateApplicationContext(
                ["settings": data]
            )
        } catch {
            // 手表暂时连不上时不报错：下次手表打开应用、
            // 或下次同步时会自动拿到最新的一份。
        }
    }

    // MARK: - WCSessionDelegate（iPhone 端只需接收手表的暂停回传）

    func session(
        _ session: WCSession,
        didReceiveApplicationContext applicationContext: [String: Any]
    ) {
        guard let data = applicationContext["settings"] as? Data,
              let settings = try? JSONDecoder().decode(EyeRestSettings.self, from: data)
        else { return }
        DispatchQueue.main.async {
            SettingsStore.saveSettings(settings)
            NotificationCenter.default.post(
                name: .eyeRestSettingsDidChange, object: settings
            )
        }
    }

    func sessionDidBecomeInactive(_ session: WCSession) {}
    func sessionDidDeactivate(_ session: WCSession) {
        WCSession.default.activate()
    }
    func session(_ session: WCSession, activationDidCompleteWith state: WCSessionActivationState, error: Error?) {}
}

public extension Notification.Name {
    static let eyeRestSettingsDidChange = Notification.Name("EyeRest.settingsDidChange")
}

```

### iOS/SettingsViewModel.swift
```swift
import Foundation
import Combine

/// iPhone 端的设置状态机：改动即保存、即同步到手表。
final class SettingsViewModel: ObservableObject {
    @Published var settings: EyeRestSettings {
        didSet {
            SettingsStore.saveSettings(settings)
            PhoneSyncManager.shared.send(settings: settings)
        }
    }
    @Published var stats: TodayStats

    init() {
        self.settings = SettingsStore.loadSettings()
        self.stats = SettingsStore.loadStats()
    }

    func pause(_ option: PauseOption) {
        settings.pauseUntil = option.pauseUntil()
    }

    func resume() {
        settings.pauseUntil = nil
    }

    var isPaused: Bool {
        Schedule.isPaused(at: Date(), settings: settings)
    }

    var pauseRemainingText: String? {
        guard let remaining = Schedule.pauseRemaining(at: Date(), settings: settings) else {
            return nil
        }
        if remaining > 24 * 3600 { return "已暂停，直到你恢复" }
        let minutes = Int(remaining / 60)
        return "已暂停，还剩约 \(minutes) 分钟"
    }

    var nextSlotText: String {
        guard settings.isEnabled else { return "提醒已关闭" }
        guard let next = Schedule.nextSlot(after: Date(), settings: settings) else {
            return "今天的提醒已结束，明天 08:30 继续"
        }
        let f = DateFormatter()
        f.dateFormat = "HH:mm"
        return "下次提醒 \(f.string(from: next))"
    }
}

```

### watchOS/ContentView.swift
```swift
import SwiftUI

/// 手表主界面：只放三样东西——下次提醒、休息时长、
/// 一个很大的暂停按钮。字要大，按钮要大，开会时
/// 抬腕点一下就能暂停。
struct ContentView: View {
    @EnvironmentObject private var store: WatchViewModel
    @State private var showingPause = false
    @State private var showingRest = false

    var body: some View {
        ScrollView {
            VStack(spacing: 12) {
                Text(ReminderTexts.title)
                    .font(.headline)

                Text(store.nextSlotCountdownText)
                    .font(.title3)
                    .monospacedDigit()

                Text("每次休息 \(store.settings.restDurationSeconds) 秒 · 08:30–20:00")
                    .font(.footnote)
                    .foregroundColor(.secondary)
                    .multilineTextAlignment(.center)

                Text("今天：跟上 \(store.stats.completed) 次 · 错过 \(store.stats.missed) 次")
                    .font(.footnote)
                    .foregroundColor(.secondary)

                if store.isPaused {
                    Button("恢复提醒") {
                        store.resume()
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(.green)
                } else {
                    Button("暂停") {
                        showingPause = true
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(.orange)
                }

                Button("现在休息一下") {
                    showingRest = true
                }
                .buttonStyle(.bordered)
            }
            .padding()
        }
        .sheet(isPresented: $showingPause) {
            PauseView()
        }
        .sheet(isPresented: $showingRest) {
            ReminderView()
        }
    }
}

struct ContentView_Previews: PreviewProvider {
    static var previews: some View {
        ContentView().environmentObject(WatchViewModel())
    }
}

```

### watchOS/EyeRestWatchApp.swift
```swift
import SwiftUI
import UserNotifications

/// 手表端入口：提醒的唯一执行端。
@main
struct EyeRestWatchApp: App {
    @StateObject private var store = WatchViewModel()

    var body: some Scene {
        WindowGroup {
            ContentView()
                .environmentObject(store)
        }
        // 通知点进来时显示的界面（见 NotificationController.swift）。
        // watchOS 上本地通知的自定义界面用 WKNotificationScene 承载，
        // 与 SwiftUI 的 WindowGroup 并存。
        WKNotificationScene(
            controller: NotificationController.self,
            category: ReminderTexts.categoryIdentifier
        )
    }
}

```

### watchOS/Info.plist
```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>CFBundleDevelopmentRegion</key>
	<string>zh_CN</string>
	<key>CFBundleDisplayName</key>
	<string>眼睛休息</string>
	<key>CFBundleExecutable</key>
	<string>$(EXECUTABLE_NAME)</string>
	<key>CFBundleIdentifier</key>
	<string>com.wang.eyerest.watchapp</string>
	<key>CFBundleInfoDictionaryVersion</key>
	<string>6.0</string>
	<key>CFBundleName</key>
	<string>EyeRestWatch</string>
	<key>CFBundlePackageType</key>
	<string>$(PRODUCT_BUNDLE_PACKAGE_TYPE)</string>
	<key>CFBundleShortVersionString</key>
	<string>1.0</string>
	<key>CFBundleVersion</key>
	<string>1</string>
	<key>UISupportedInterfaceOrientations</key>
	<array>
		<string>UIInterfaceOrientationPortrait</string>
	</array>
	<key>WKApplication</key>
	<true/>
	<key>WKCompanionAppBundleIdentifier</key>
	<string>com.wang.eyerest</string>
	<key>WKRunsIndependentlyOfCompanionApp</key>
	<true/>
	<!-- 独立运行：手表不依赖手机也能按已排好的本地通知提醒。
	     但跨天重新排提醒仍需打开一次手表应用（见 README 限制）。 -->
</dict>
</plist>

```

### watchOS/NotificationController.swift
```swift
import WatchKit
import SwiftUI
import UserNotifications

/// 本地通知点进来时显示的界面。
/// 点通知上的“开始休息”会打开手表应用并进入
/// 休息倒计时；点“暂停 1 小时”则直接暂停，
/// 不打开应用。
///
/// 注意：watchOS 上通知的默认界面由系统提供，
/// 这里只做自定义展示；真正的倒计时在
/// ReminderView 里，不在这里。
class NotificationController: WKUserNotificationHostingController<NotificationView> {
    override var body: NotificationView {
        NotificationView()
    }

    override func didReceive(_ notification: UNNotification) {
        // 系统已把标题/正文带过来，这里不需要再解析。
    }

    override func didReceive(
        _ response: UNNotificationResponse,
        withCompletion completionHandler: @escaping () -> Void
    ) {
        let settings = SettingsStore.loadSettings()
        switch response.actionIdentifier {
        case ReminderTexts.startActionIdentifier:
            // 打开应用后由 ContentView 的“现在休息一下”
            // 等价流程接管；这里只记一次打开，不重复计数。
            break
        case ReminderTexts.pauseActionIdentifier:
            var updated = settings
            updated.pauseUntil = PauseOption.sixtyMinutes.pauseUntil()
            SettingsStore.saveSettings(updated)
            WatchNotificationScheduler.reschedule(settings: updated)
        default:
            break
        }
        completionHandler()
    }
}

struct NotificationView: View {
    var body: some View {
        VStack(spacing: 8) {
            Text(ReminderTexts.title)
                .font(.headline)
            Text(ReminderTexts.body)
                .font(.subheadline)
                .foregroundColor(.secondary)
                .multilineTextAlignment(.center)
            Text("点“开始休息”，跟着倒计时休息 35 秒。")
                .font(.footnote)
                .foregroundColor(.secondary)
                .multilineTextAlignment(.center)
        }
    }
}

```

### watchOS/PauseView.swift
```swift
import SwiftUI

/// 暂停页：开会时抬腕点一下就能停。
/// 三个选择，默认 60 分钟，到时自动恢复；
/// 想提前恢复，回主界面点“恢复提醒”即可。
struct PauseView: View {
    @EnvironmentObject private var store: WatchViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        ScrollView {
            VStack(spacing: 12) {
                Text("暂停多久？")
                    .font(.headline)
                Text("到时自动恢复，也可以提前恢复。")
                    .font(.footnote)
                    .foregroundColor(.secondary)
                    .multilineTextAlignment(.center)

                ForEach(PauseOption.allCases) { option in
                    Button(option.rawValue) {
                        store.pause(option)
                        dismiss()
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(option == .sixtyMinutes ? .orange : .gray)
                }

                Text("飞书会议不会自动暂停，因为手表读不到飞书。")
                    .font(.footnote)
                    .foregroundColor(.secondary)
                    .multilineTextAlignment(.center)
            }
            .padding()
        }
    }
}

```

### watchOS/ReminderView.swift
```swift
import SwiftUI
import WatchKit

/// 提醒界面：全屏，只做一件事——带用户休息 30–40 秒。
///
/// 流程：
/// 1. 打开即震动一下（.notification），提示开始；
/// 2. 圆圈倒计时，默认 35 秒，跟着三步走：
///    看远处 → 站起来活动 → 伸伸手；
/// 3. 数完再震动一下（.success），自动关闭，不用点“完成”。
///    如果用户中途划掉/按表冠退出，记一次“错过”。
struct ReminderView: View {
    @EnvironmentObject private var store: WatchViewModel
    @Environment(\.dismiss) private var dismiss

    @State private var remaining: Int = 35
    @State private var timer: Timer?
    @State private var finished = false
    @State private var counted = false

    private var total: Int { store.settings.restDurationSeconds }

    var body: some View {
        VStack(spacing: 10) {
            Text(ReminderTexts.title)
                .font(.headline)
            Text(ReminderTexts.body)
                .font(.subheadline)
                .foregroundColor(.secondary)
                .multilineTextAlignment(.center)

            ZStack {
                Circle()
                    .stroke(Color.gray.opacity(0.3), lineWidth: 8)
                    .frame(width: 120, height: 120)
                Circle()
                    .trim(from: 0, to: progress)
                    .stroke(Color.green, style: StrokeStyle(lineWidth: 8, lineCap: .round))
                    .frame(width: 120, height: 120)
                    .rotationEffect(.degrees(-90))
                Text("\(remaining)")
                    .font(.system(size: 44, weight: .bold))
                    .monospacedDigit()
            }

            Text(currentStep)
                .font(.footnote)
                .foregroundColor(.secondary)
                .multilineTextAlignment(.center)

            Button("跳过这次") {
                if !counted {
                    counted = true
                    store.markMissed()
                }
                dismiss()
            }
            .buttonStyle(.bordered)
        }
        .padding()
        .onAppear {
            remaining = total
            WKInterfaceDevice.current().play(.notification)
            timer = Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { _ in
                if remaining > 1 {
                    remaining -= 1
                } else {
                    finish()
                }
            }
        }
        .onDisappear {
            timer?.invalidate()
            // 没走完就退出，算错过一次；已记过的不再重复。
            if !finished && !counted {
                counted = true
                store.markMissed()
            }
        }
    }

    private var progress: CGFloat {
        guard total > 0 else { return 0 }
        return CGFloat(total - remaining) / CGFloat(total)
    }

    private var currentStep: String {
        // 前 1/3 看远处，中间站起来，后 1/3 伸手。
        let elapsed = total - remaining
        if elapsed < total / 3 { return "看远处，放松眼睛" }
        if elapsed < total * 2 / 3 { return "站起来，活动一下" }
        return "伸伸手，动动肩膀"
    }

    private func finish() {
        guard !finished else { return }
        finished = true
        counted = true
        timer?.invalidate()
        WKInterfaceDevice.current().play(.success)
        store.markCompleted()
        dismiss()
    }
}

```

### watchOS/WatchSyncManager.swift
```swift
import Foundation
import WatchConnectivity

/// 手表 → iPhone / iPhone → 手表同步。
/// iPhone 改设置后，手表收到即保存并重新排提醒；
/// 手表点暂停后，也把设置发回 iPhone，保证两边一致。
final class WatchSyncManager: NSObject, WCSessionDelegate {
    static let shared = WatchSyncManager()
    private var onSettings: ((EyeRestSettings) -> Void)?

    private override init() { super.init() }

    func activate(onSettings: @escaping (EyeRestSettings) -> Void) {
        self.onSettings = onSettings
        guard WCSession.isSupported() else { return }
        let session = WCSession.default
        session.delegate = self
        session.activate()
    }

    func send(settings: EyeRestSettings) {
        guard WCSession.isSupported() else { return }
        guard let data = try? JSONEncoder().encode(settings) else { return }
        do {
            try WCSession.default.updateApplicationContext(["settings": data])
        } catch {
            // iPhone 暂时连不上时不报错，下次同步自动补齐。
        }
    }

    func session(
        _ session: WCSession,
        didReceiveApplicationContext applicationContext: [String: Any]
    ) {
        guard let data = applicationContext["settings"] as? Data,
              let settings = try? JSONDecoder().decode(EyeRestSettings.self, from: data)
        else { return }
        DispatchQueue.main.async { self.onSettings?(settings) }
    }

    func session(_ session: WCSession, activationDidCompleteWith state: WCSessionActivationState, error: Error?) {}
}

```

### watchOS/WatchViewModel.swift
```swift
import Foundation
import Combine

/// 手表端的状态机：设置、暂停、今天统计、下一条提醒。
final class WatchViewModel: ObservableObject {
    @Published var settings: EyeRestSettings {
        didSet {
            SettingsStore.saveSettings(settings)
            WatchSyncManager.shared.send(settings: settings)
            WatchNotificationScheduler.reschedule(settings: settings)
        }
    }
    @Published var stats: TodayStats
    @Published var now: Date = Date()

    private var timer: Timer?

    init() {
        self.settings = SettingsStore.loadSettings()
        self.stats = SettingsStore.loadStats()
        WatchNotificationScheduler.requestAuthorization()
        WatchNotificationScheduler.reschedule(settings: settings)
        WatchSyncManager.shared.activate { [weak self] settings in
            DispatchQueue.main.async { self?.settings = settings }
        }
        // 每秒刷新一次“下次提醒”倒计时；同时跨天时
        // 统计会自动清零（TodayStats.resetIfNeeded）。
        timer = Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { [weak self] _ in
            guard let self else { return }
            self.now = Date()
            var s = self.stats
            s.resetIfNeeded()
            self.stats = s
        }
    }

    var isPaused: Bool {
        Schedule.isPaused(at: now, settings: settings)
    }

    var nextSlot: Date? {
        Schedule.nextSlot(after: now, settings: settings)
    }

    var nextSlotCountdownText: String {
        guard settings.isEnabled else { return "提醒已关闭" }
        guard let next = nextSlot else { return "今天已结束" }
        let seconds = max(0, Int(next.timeIntervalSince(now)))
        let minutes = seconds / 60
        let secs = seconds % 60
        return String(format: "下次提醒 %02d:%02d", minutes, secs)
    }

    func pause(_ option: PauseOption) {
        settings.pauseUntil = option.pauseUntil()
    }

    func resume() {
        settings.pauseUntil = nil
    }

    func markCompleted() {
        stats.completed += 1
        SettingsStore.saveStats(stats)
    }

    func markMissed() {
        stats.missed += 1
        SettingsStore.saveStats(stats)
    }
}

```

warning: Code Mode is unavailable because failed to spawn code-mode host /opt/hatch-image/bin/codex-code-mode-host: host executable was not found. Code mode will fail closed; enable `features.code_mode_host` and install `codex-code-mode-host`.
codex
我会按你给出的终审尺度独立核对，区分功能与文案的实质矛盾和不挡通过的建议；只审查，不改代码。行号以本条消息中各文件代码块的首行为第 1 行。
2026-12-08T12:59:53.725990Z ERROR codex_core::tools::router: error=failed to spawn code-mode host /opt/hatch-image/bin/codex-code-mode-host: No such file or directory (os error 2)
2026-12-08T12:59:55.204645Z ERROR codex_core::tools::router: error=failed to spawn code-mode host /opt/hatch-image/bin/codex-code-mode-host: No such file or directory (os error 2)
2026-12-08T12:59:59.616794Z ERROR codex_core::tools::router: error=failed to spawn code-mode host /opt/hatch-image/bin/codex-code-mode-host: No such file or directory (os error 2)
2026-12-08T13:00:02.959045Z ERROR codex_core::tools::router: error=collab spawn failed: no thread with id: 01a255bd-2421-7e03-bdca-419cf60f7003
2026-12-08T13:00:05.769861Z ERROR codex_memories_write::phase2::agent: memory consolidation artifacts are invalid: read consolidated memory artifact /home/hatch/.codex/memories/MEMORY.md
codex
**终审结论：FAIL。** 存在代码行为与 SPEC／交付说明的实质矛盾；不是因为缺少 Mac 而否决。全程未改代码。

复核范围是你贴出的 20 个文件全文，未验证磁盘文件或 SHA-256。以下行号按各代码块首行为第 1 行，并附代码锚点便于定位。工具执行环境启动失败，因此本次没有实际运行脚本、Swift 编译器或 Xcode；下面的算式与控制流检查均可直接从所贴文本复核。

**一审 4 项的独立裁定**

1. **MF-1 成立，必须修正：实际是 20 个提醒点，包含 13:00。**

   `Shared/Schedule.swift:34–45` 的边界是：

   ```swift
   while cursor < end
   cursor >= lunchStart && cursor < lunchEnd
   ```

   08:30 至 19:30，每 30 分钟一个，共：

   `(19:30 − 08:30) ÷ 30 分钟 + 1 = 23 个`

   午饭只排除 11:30、12:00、12:30，故 **23 − 3 = 20 个**。13:00 不小于 `lunchEnd`，会保留；20:00 不会排入。

   这与 `SPEC.md` 第二节的 19 个、`README.md`“固定下来的节奏”列出的 19 个，以及 `Schedule.swift:9–15` 的注释矛盾。必须统一午饭结束点是否包含 13:00，以及相应数量和列表。

2. **MF-2 的输出事实成立，但降为建议，不否决通过。**

   `watchOS/WatchViewModel.swift:45–52` 使用总分钟数：

   ```swift
   let minutes = seconds / 60
   return String(format: "下次提醒 %02d:%02d", minutes, secs)
   ```

   11:05 到代码实际安排的 13:00 是 115 分钟，显示 `115:00`；19:35 到次日 08:30 是 775 分钟，显示 `775:00`。

   **这是正确的“总分钟:秒”，没有算错。** `%02d` 只是最小宽度，不限制两位。SPEC 没规定必须使用时分秒，因此“用户看不懂”不足以成为实质否决理由。建议显示“1小时55分后”或下次提醒钟点。

3. **MF-3 核心成立，必须修正；一审的 README 引用不准确。**

   `watchOS/NotificationController.swift:27–31` 对开始动作只有 `break`，没有设置导航状态或展示 `ReminderView`。

   `watchOS/ContentView.swift:44–56` 中，只有点击“现在休息一下”才把 `showingRest` 置为 `true`，随后展示倒计时。没有通知动作接入该状态的路径。

   明确承诺“点开始休息进入倒计时”的地方是：

   - `NotificationController.swift:5–7` 的注释；
   - 同文件 `NotificationView` 中的“点‘开始休息’，跟着倒计时休息 35 秒”。

   **所贴 README 没有一审声称的那句原文**，不能沿用其引用。但用户可见按钮说明与实现确实矛盾。应实现入口，或如实调整动作名称和说明；仅修改 README 不足以消除当前界面里的误导。

4. **MF-4 成立，必须修正：手机统计没有更新来源。**

   - `watchOS/WatchViewModel.swift:62–70`：完成／错过只在手表修改并本地保存。
   - `watchOS/WatchSyncManager.swift:22–29`、`iOS/PhoneSyncManager.swift:19–25`：同步载荷只有 `"settings"`。
   - `iOS/SettingsViewModel.swift:15–17`：手机统计只在初始化时从本机加载。
   - `iOS/ContentView.swift:66–80`：手机却展示“今天”的完成／错过次数。

   因此，在这份代码的正常使用路径中，手机统计不会反映手表记录，初始值会一直是 0／0。应同步统计，或删除手机统计及对应交付承诺。

**独立检查发现的另外两项必须修正**

5. **“直到我恢复”实际会在 7 天后自行恢复。**

   证据：`Shared/Schedule.swift:18–20` 将该暂停定义为 7 天；同文件 `PauseOption.pauseUntil` 的 `.untilResume` 分支直接使用该值。`Schedule.isPaused` 只比较当前时间是否早于截止时间。

   这是 SPEC 第一节明确要求的“直到我恢复”与实际行为矛盾，不能只作为内部实现备注。没有需要用 7 天代替无限期的逻辑必然性。

   应实现真正持续至手动恢复的状态；若保留期限，则必须把该选项如实改成有期限的暂停，并明确这是需求变更。**仅在文档中补一句“技术代理值”不能让现有按钮语义成立。**

6. **“当天重新打开手表应用即可重排”缺少对应生命周期处理。**

   证据：

   - `Shared/NotificationScheduler.swift:43–50` 只排 `now` 所在当天的提醒。
   - `watchOS/WatchViewModel.swift:18–35` 只在初始化、设置变化时重排；每秒定时器只更新时间与统计。
   - `watchOS/EyeRestWatchApp.swift:9–21` 和 `watchOS/ContentView.swift` 没有进入前台或日期变化时的重排处理。

   可复现的控制流场景：第一天已创建 `WatchViewModel`，应用随后驻留后台；第二天重新进入前台，**只要进程仍存活，就不会再次执行初始化**，也没有其他前台重排入口。打开应用不保证排出当天通知。

   README“跨天要打开一次手表应用”因此不是可靠的使用办法。应补进入前台时重排，或如实收窄说明。已披露“不能自动跨天”不等于已披露“打开应用仍可能不重排”。

**其他核对结果与建议，均不挡通过**

- **Watch-only：代码结构符合。** iOS Sources 不包含通知调度文件；调度器整体受 `#if os(watchOS)` 保护。手机没有本地通知发送路径。
- **35 秒与自动结束：正常前台路径符合。** `ReminderView` 打开时使用设置时长；默认 35，可选 30／35／40；最后一次计时调用 `finish()`，记录完成、播放结束震动并关闭。开始也有显式震动调用。
- **通知震动不能据文本判定已通过。** `sound = nil` 能证明未指定通知声音，不能单凭它证明后台通知必定产生所需触觉反馈；需真机验证。倒计时开始／结束则确有 `play` 调用。
- **30／60 分钟暂停的排程过滤正确。** 截止前的提醒被排除，截止时刻及之后保留，不要求到期时再调用一次恢复。暂停页实际需要先点“暂停”再选时长；声明的默认选项没有实现为一键默认暂停。
- **通知快捷暂停有状态一致性风险。** `NotificationController.swift:32–36` 直接保存设置和重排，没有通知现有 `WatchViewModel` 或同步手机。建议让快捷动作与应用内暂停共用更新路径。
- **“错过”的统计范围需说明。** 当前只统计进入倒计时后跳过／退出；完全忽略通知不会增加错过次数。建议明确为“中断的休息次数”，或定义遗漏通知如何计数。
- **工程清单：所贴文本内部一致。** 共 15 个 Swift 文件；iOS 编入 7 个、watchOS 编入 11 个，共享文件重复编入两端符合设计。加上 README、SPEC、pbxproj、两个 plist，共 20 个文件。两端 Bundle ID 和伴侣引用在当前占位配置下相符。
- **安装说明有遗漏。** README 要求修改 target 的 Bundle Identifier，但两个 plist 的 `CFBundleIdentifier` 以及手表的 `WKCompanionAppBundleIdentifier` 都是硬编码。建议改为构建变量或在安装步骤中明确这些字段也须同步修改。
- **Info.plist／编译检查建议：** 核对不存在的 `LaunchScreen` 引用、`armv7`、图标资源，以及通知控制器的响应方法是否确属 SDK 可覆盖入口。没有 SDK 验证，本次不把这些宣称为已确定的 Swift 编译错误。
- 同步接收后再次发送设置、通知说明写死 35 秒、手表工作窗口写死、过时后台唤醒注释，均建议修整；本次不据此增加否决项。

**验证上限与结论关系**

无 Mac／未编译，限制的是“能否构建、安装、真机运行”的结论；它本身不构成本次代码一致性终审的否决理由。上述 **5 项必须修正（原 MF-1、MF-3、MF-4，加新增两项）** 已有文本依据，足以判定 FAIL。取得 Mac 或编译成功不会自动消除这些矛盾；修正后也仍需另做 Xcode 与真机验收。

终审模型：Codex（GPT-6）；用量 token 数：当前接口未提供可核实的实际统计。
tokens used
37,351
**终审结论：FAIL。** 存在代码行为与 SPEC／交付说明的实质矛盾；不是因为缺少 Mac 而否决。全程未改代码。

复核范围是你贴出的 20 个文件全文，未验证磁盘文件或 SHA-256。以下行号按各代码块首行为第 1 行，并附代码锚点便于定位。工具执行环境启动失败，因此本次没有实际运行脚本、Swift 编译器或 Xcode；下面的算式与控制流检查均可直接从所贴文本复核。

**一审 4 项的独立裁定**

1. **MF-1 成立，必须修正：实际是 20 个提醒点，包含 13:00。**

   `Shared/Schedule.swift:34–45` 的边界是：

   ```swift
   while cursor < end
   cursor >= lunchStart && cursor < lunchEnd
   ```

   08:30 至 19:30，每 30 分钟一个，共：

   `(19:30 − 08:30) ÷ 30 分钟 + 1 = 23 个`

   午饭只排除 11:30、12:00、12:30，故 **23 − 3 = 20 个**。13:00 不小于 `lunchEnd`，会保留；20:00 不会排入。

   这与 `SPEC.md` 第二节的 19 个、`README.md`“固定下来的节奏”列出的 19 个，以及 `Schedule.swift:9–15` 的注释矛盾。必须统一午饭结束点是否包含 13:00，以及相应数量和列表。

2. **MF-2 的输出事实成立，但降为建议，不否决通过。**

   `watchOS/WatchViewModel.swift:45–52` 使用总分钟数：

   ```swift
   let minutes = seconds / 60
   return String(format: "下次提醒 %02d:%02d", minutes, secs)
   ```

   11:05 到代码实际安排的 13:00 是 115 分钟，显示 `115:00`；19:35 到次日 08:30 是 775 分钟，显示 `775:00`。

   **这是正确的“总分钟:秒”，没有算错。** `%02d` 只是最小宽度，不限制两位。SPEC 没规定必须使用时分秒，因此“用户看不懂”不足以成为实质否决理由。建议显示“1小时55分后”或下次提醒钟点。

3. **MF-3 核心成立，必须修正；一审的 README 引用不准确。**

   `watchOS/NotificationController.swift:27–31` 对开始动作只有 `break`，没有设置导航状态或展示 `ReminderView`。

   `watchOS/ContentView.swift:44–56` 中，只有点击“现在休息一下”才把 `showingRest` 置为 `true`，随后展示倒计时。没有通知动作接入该状态的路径。

   明确承诺“点开始休息进入倒计时”的地方是：

   - `NotificationController.swift:5–7` 的注释；
   - 同文件 `NotificationView` 中的“点‘开始休息’，跟着倒计时休息 35 秒”。

   **所贴 README 没有一审声称的那句原文**，不能沿用其引用。但用户可见按钮说明与实现确实矛盾。应实现入口，或如实调整动作名称和说明；仅修改 README 不足以消除当前界面里的误导。

4. **MF-4 成立，必须修正：手机统计没有更新来源。**

   - `watchOS/WatchViewModel.swift:62–70`：完成／错过只在手表修改并本地保存。
   - `watchOS/WatchSyncManager.swift:22–29`、`iOS/PhoneSyncManager.swift:19–25`：同步载荷只有 `"settings"`。
   - `iOS/SettingsViewModel.swift:15–17`：手机统计只在初始化时从本机加载。
   - `iOS/ContentView.swift:66–80`：手机却展示“今天”的完成／错过次数。

   因此，在这份代码的正常使用路径中，手机统计不会反映手表记录，初始值会一直是 0／0。应同步统计，或删除手机统计及对应交付承诺。

**独立检查发现的另外两项必须修正**

5. **“直到我恢复”实际会在 7 天后自行恢复。**

   证据：`Shared/Schedule.swift:18–20` 将该暂停定义为 7 天；同文件 `PauseOption.pauseUntil` 的 `.untilResume` 分支直接使用该值。`Schedule.isPaused` 只比较当前时间是否早于截止时间。

   这是 SPEC 第一节明确要求的“直到我恢复”与实际行为矛盾，不能只作为内部实现备注。没有需要用 7 天代替无限期的逻辑必然性。

   应实现真正持续至手动恢复的状态；若保留期限，则必须把该选项如实改成有期限的暂停，并明确这是需求变更。**仅在文档中补一句“技术代理值”不能让现有按钮语义成立。**

6. **“当天重新打开手表应用即可重排”缺少对应生命周期处理。**

   证据：

   - `Shared/NotificationScheduler.swift:43–50` 只排 `now` 所在当天的提醒。
   - `watchOS/WatchViewModel.swift:18–35` 只在初始化、设置变化时重排；每秒定时器只更新时间与统计。
   - `watchOS/EyeRestWatchApp.swift:9–21` 和 `watchOS/ContentView.swift` 没有进入前台或日期变化时的重排处理。

   可复现的控制流场景：第一天已创建 `WatchViewModel`，应用随后驻留后台；第二天重新进入前台，**只要进程仍存活，就不会再次执行初始化**，也没有其他前台重排入口。打开应用不保证排出当天通知。

   README“跨天要打开一次手表应用”因此不是可靠的使用办法。应补进入前台时重排，或如实收窄说明。已披露“不能自动跨天”不等于已披露“打开应用仍可能不重排”。

**其他核对结果与建议，均不挡通过**

- **Watch-only：代码结构符合。** iOS Sources 不包含通知调度文件；调度器整体受 `#if os(watchOS)` 保护。手机没有本地通知发送路径。
- **35 秒与自动结束：正常前台路径符合。** `ReminderView` 打开时使用设置时长；默认 35，可选 30／35／40；最后一次计时调用 `finish()`，记录完成、播放结束震动并关闭。开始也有显式震动调用。
- **通知震动不能据文本判定已通过。** `sound = nil` 能证明未指定通知声音，不能单凭它证明后台通知必定产生所需触觉反馈；需真机验证。倒计时开始／结束则确有 `play` 调用。
- **30／60 分钟暂停的排程过滤正确。** 截止前的提醒被排除，截止时刻及之后保留，不要求到期时再调用一次恢复。暂停页实际需要先点“暂停”再选时长；声明的默认选项没有实现为一键默认暂停。
- **通知快捷暂停有状态一致性风险。** `NotificationController.swift:32–36` 直接保存设置和重排，没有通知现有 `WatchViewModel` 或同步手机。建议让快捷动作与应用内暂停共用更新路径。
- **“错过”的统计范围需说明。** 当前只统计进入倒计时后跳过／退出；完全忽略通知不会增加错过次数。建议明确为“中断的休息次数”，或定义遗漏通知如何计数。
- **工程清单：所贴文本内部一致。** 共 15 个 Swift 文件；iOS 编入 7 个、watchOS 编入 11 个，共享文件重复编入两端符合设计。加上 README、SPEC、pbxproj、两个 plist，共 20 个文件。两端 Bundle ID 和伴侣引用在当前占位配置下相符。
- **安装说明有遗漏。** README 要求修改 target 的 Bundle Identifier，但两个 plist 的 `CFBundleIdentifier` 以及手表的 `WKCompanionAppBundleIdentifier` 都是硬编码。建议改为构建变量或在安装步骤中明确这些字段也须同步修改。
- **Info.plist／编译检查建议：** 核对不存在的 `LaunchScreen` 引用、`armv7`、图标资源，以及通知控制器的响应方法是否确属 SDK 可覆盖入口。没有 SDK 验证，本次不把这些宣称为已确定的 Swift 编译错误。
- 同步接收后再次发送设置、通知说明写死 35 秒、手表工作窗口写死、过时后台唤醒注释，均建议修整；本次不据此增加否决项。

**验证上限与结论关系**

无 Mac／未编译，限制的是“能否构建、安装、真机运行”的结论；它本身不构成本次代码一致性终审的否决理由。上述 **5 项必须修正（原 MF-1、MF-3、MF-4，加新增两项）** 已有文本依据，足以判定 FAIL。取得 Mac 或编译成功不会自动消除这些矛盾；修正后也仍需另做 Xcode 与真机验收。

终审模型：Codex（GPT-6）；用量 token 数：当前接口未提供可核实的实际统计。
CODEX_EXIT=0
