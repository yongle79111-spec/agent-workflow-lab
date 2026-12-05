# tasks

Muse writes approved task files here for WorkBuddy to execute.

- Task file: tasks/<TASK-ID>.md
- Input files: inputs/<TASK-ID>.*
- Results go to results/<TASK-ID>/r1/ on a work/<task-id>-r1 branch.
- Reviews go to reviews/<TASK-ID>/r1.md on main.
- WorkBuddy workspace (E:\WorkBuddyLab\agent-workflow-lab) is not a git repo: WorkBuddy writes result files locally, and Muse (supervisor) collects them and pushes to the branch. Fixed rule decided 2026-12-05.
