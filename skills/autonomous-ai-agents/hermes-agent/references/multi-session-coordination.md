# Coordinating two sessions ("wait for my other tab")

The desktop app can run several chats at once. When the user says "another tab is doing X — wait for
it, then use the result", you cannot see that tab directly, but you can find it in the session store
and wait on it.

## 1. Identify the other session

- `session_search` with no args browses recent sessions: id, title, `last_active`, message count,
  preview. The active tab shows `last_active` seconds ago and a growing message count.
- `session_search(query=..., sort='newest')` narrows by topic; a result's `link` is
  `@session:default/<id>` and can be read with `session_id=<id>` (optionally
  `around_message_id` to scroll the tail).
- The session store is `$HERMES_HOME/state.db` (tables `sessions`, `messages`). Open it read-only:
  `sqlite3.connect('file:...state.db?mode=ro', uri=True)`. Never write while the gateway runs.

## 2. Detect whether that turn is still running

`session_turn_leases` has one row per live turn (`conversation_id`, `holder`, `acquired_at`,
`expires_at`). A row for the other session means it is mid-turn; the row disappears when the turn
finishes. This is more reliable than watching message counts or `last_active`.

```python
lease = con.execute(
    "select count(*) from session_turn_leases where conversation_id=?", (sid,)).fetchone()[0]
```

## 3. Wait with a notify background job

Do not block the chat or poll in a loop. Run a small watcher with
`terminal(background=True, notify=True, persist_on_release=True)`: it polls the lease every ~15 s,
records the latest message, exits once the lease is gone and the session has been quiet for ~60 s,
and prints a short report (final assistant text + any new/changed `SKILL.md` files). The completion
notification re-enters the conversation as a new turn, which is when you continue.

Put the watcher under the scratch dir, not the system temp dir, and give it a hard timeout (90 min)
so an abandoned tab cannot leave it running forever.

## 4. Pitfall: notification turns are unattended

A turn started by a background-process notification is treated as unattended: `execute_code` is
refused ("This turn was started by a background process notification…"), even when the user is at the
keyboard. Use `terminal`, `patch`/`write_file`, and normal tool calls in those turns; schedule any
arbitrary-Python work for a user-initiated turn.

## 5. What to carry across

Read the other session's final assistant message and any skill files it changed. If it built a skill
the user wants you to use ("use the new skill"), `skill_view` that skill before acting — the other
tab's summary is a self-report; the file is the source of truth.
