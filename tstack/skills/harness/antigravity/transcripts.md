# Transcripts in Antigravity

- This workspace's transcripts: `<appDataDir>/brain/<conversation-id>/.system_generated/logs/transcript.jsonl` (compact) and `transcript_full.jsonl` (when `truncated_fields` appears). `<appDataDir>` is `~/.gemini/antigravity` in Antigravity 2.0 (`~/.gemini/antigravity-cli` in the CLI, `~/.gemini/antigravity-ide` in the IDE). Because `brain/` stores conversations across projects, scope to this workspace by calling `ConversationService/ListConversations` filtered with `projectId: "$ANTIGRAVITY_PROJECT_ID"` (see the built-in `conversations` skill). Read no other project's chats.
- Current session: `$ANTIGRAVITY_CONVERSATION_ID`, shown as `Conversation ID` in session metadata.
- Subagent transcripts: search for `invoke_subagent` in the parent `transcript.jsonl`, or call `ListConversations` with `parentConversationId`, to get each child `conversationId`, then read its `transcript.jsonl`.
- Format: each line is one JSON event. Start with `transcript.jsonl` and read only the matching line in `transcript_full.jsonl` when `truncated_fields` appears. The `<conversation-id>` UUID is the chat id.
