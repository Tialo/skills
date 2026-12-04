# Subagents in Antigravity

| Term | Antigravity |
|---|---|
| spawn a subagent | `invoke_subagent` with `TypeName`, `Role`, `Prompt`, and optional `Model` and `Workspace`. Subagents run in the background and wake the parent automatically when done, so do not poll. |
| general worker | `TypeName: "self"`, which inherits the parent configuration and tools. |
| `tialo-agent` | Use `TypeName: "tialo-agent"` when it appears in Available subagents. It ships with `mainAgent: false` and runs only as a delegate. Otherwise use `TypeName: "self"`. In its kickoff, right after the line to read `worker.md`, tell the subagent to read the [tialo-mode skill](../../tialo-mode/SKILL.md) in full by absolute path. |
| read-only subagent | `TypeName: "research"`. It runs in a read-only sandbox with no network access and only read-only codebase, file, and web-search tools. |
| cloud worker | Antigravity Remote Agents, started with `agy --remote-agent` or a Remote Project, applies at the session level instead of per subagent. For parallel writers in the current session, pass `Workspace: "share"` for an isolated working copy that shares repository storage. Pass `Workspace: "branch"` for an isolated Git worktree that carries over uncommitted local changes. Use `Workspace: "inherit"` for readers or single-writer work. |
| a role's model | Read the role's line in `.gemini/tstack.md` in the project. Pass the role's tier (`pro`, `flash`, `flash_lite`, or `inherit`) as `Model`. With no role line, omit `Model` or pass `inherit`. |
| one level up or down | Move `Model` on the Gemini tier ladder `flash_lite` < `flash` < `pro`. `inherit` stays `inherit` unless you pick a concrete tier. |
| model family | `pro`, `flash`, or `flash_lite`. When the parent runs a non-Gemini model selected in Antigravity settings, such as Claude, Gemini tiers differ from the parent family. When the parent also runs Gemini, tiers act as distinct seats, or skip the cross-judge when no different family is available. |
| resume a subagent | `send_message` with `Recipient` set to the returned `conversationId`. |
| stop a subagent | Call `manage_subagents` with `Action: "kill"` and `ConversationIds: ["<id>"]`. Killing a subagent also stops its descendants and deletes its `share` or `branch` workspace, so integrate edits first. |
