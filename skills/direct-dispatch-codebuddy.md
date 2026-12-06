# 直发 CodeBuddy CLI（skill）

来源：WB-002 直接派发验证通过（2026-12-06 ~00:00）。CodeBuddy CLI v2.189.0。

## 命令形（在 WSL 里执行）

timeout 900 "/mnt/c/Program Files/nodejs/node.exe" "C:\Users\TUF\AppData\Roaming\npm\node_modules\@tencent-ai\codebuddy-code\bin\codebuddy" -p -y --add-dir "E:\WorkBuddyLab\agent-workflow-lab" --session-id <task-id>-r1 "<中文指令>"

## 关键点

- 必须用 Windows node.exe + Windows 风格路径（C:\...、E:\...）；WSL 的 /mnt/c 路径会被转成 \\wsl.localhost UNC 而失败；codebuddy.cmd 不能在 WSL bash 里直接跑。
- 指令里写绝对 Windows 路径：任务单、输入文件、结果目录。
- 指令要求 WorkBuddy 开工前先复述理解。
- 加 --session-id，方便追踪同一任务的多轮。
- 超时设 900 秒；超时不等于失败，先查结果文件是否已生成。

## 已知坑

- Muse 的 VM 重启会断掉 SSH 会话，但 Windows 侧的 headless 进程会自己跑完；重连后先查 E 盘结果文件，别急着重发。
- VM 重启会清空 ~/.ssh/known_hosts，SSH 要加 -o StrictHostKeyChecking=accept-new。
- 固定由 Muse 代收代推：E 盘工作区不是 git 仓库，WorkBuddy 只写本地文件，Muse 收集后推到 GitHub 分支 work/<task-id>-r1。
