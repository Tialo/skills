# Interaction in Antigravity

| Term | Antigravity |
|---|---|
| todo list | Call `update_steps` alongside the first tool call of each step with 3 to 12 ordered steps (`title`, `status`). It renders a live step checklist in both Antigravity App and Antigravity CLI. Use `update_focus` for live status within a step. |
| structured question | `ask_question` with unnumbered `options` and `is_multi_select: true` for several answers. Omit "Other" because the UI adds numbering and "Other" itself. Ask trivial yes or no questions in plain text. |
| repeat until a predicate holds | `schedule` with `CronExpression` or `DurationSeconds` and a `Prompt` that names the check. Cancel with `manage_task` once the predicate holds. Users can also invoke `/goal` or `/schedule`. |
| wake on an event | Run a background `run_command` with a low `WaitMsBeforeAsync` and an optional `NotificationTimeoutSeconds` for a command that exits on the event, or call `schedule` with `DurationSeconds` and `TimerCondition`. End the turn with no tool calls, and the system wakes you automatically. Never use shell `sleep`. |
| show media to the user | Link files with `file://` URLs in replies, or copy the file into `<Artifact Directory Path>` and embed it as `![caption](<Artifact Directory Path>/<file>)` in a markdown artifact. |
| user command | `/<name>` |
| keep a skill on across turns | A loaded skill stays in the conversation until `/compact` or a new conversation. For a new task, run `/<name>` again. |
