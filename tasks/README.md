# tasks

Muse writes approved task files here for WorkBuddy to execute.

- Task file: tasks/<TASK-ID>.md
- 状态行（2026-12-30 起）：标题下第二段写 `状态: 进行中/已完成/已关闭/暂停（说明与日期）`，状态变化时同步更新；停滞扫描只把「进行中」或无状态行的任务单计为停滞，已完成/已关闭/暂停自动过滤。
- Input files: inputs/<TASK-ID>.*
- Results go to results/<TASK-ID>/r1/ on a work/<task-id>-r1 branch.
- Reviews go to reviews/<TASK-ID>/r1.md on main.
- WorkBuddy workspace (E:\WorkBuddyLab\agent-workflow-lab) is not a git repo: WorkBuddy writes result files locally, and Muse (supervisor) collects them and pushes to the branch. Fixed rule decided 2026-12-05.
- Skills library: skills/ — after a task passes Codex final review, Muse seals the qualified method as a skill file there. New tasks check skills/ first and reuse a sealed method instead of starting from scratch. See skills/README.md. Rule set 2026-12-06.
