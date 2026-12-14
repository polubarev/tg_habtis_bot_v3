# Change: Verify Google Sheet linking

## Why

An unclaimed spreadsheet ID can currently be linked by a Telegram user whenever the bot's shared service account can open it. Existing diary bindings also need protection from concurrent requests and stale profile updates.

## What Changes

- Require a short-lived edit challenge in a private Telegram chat before linking a new spreadsheet.
- Atomically bind each spreadsheet to one Telegram account and preserve existing bindings during profile updates.
- Keep existing diary bindings usable and reject requests when authorization cannot be verified.

## Impact

- Affected capabilities: Google Sheet linking and Telegram diary privacy.
- Affected code: Telegram config handlers, Sheets adapter, user/session persistence and regression tests.
