## Decisions

Use an edit challenge in a dedicated cell to avoid requesting users' Google credentials or reading diary content. Store its digest and expiry in the Telegram account's session. An editor can complete this challenge. Existing active bindings and durable claim records take precedence over new proof.

Use one Firestore transaction to read the per-sheet claim, check legacy profile bindings and write the claim and profile. Keep the claim when someone resets their profile or moves to another spreadsheet so retained diary data stays protected. Transfer to another Telegram account requires an operator to verify the transfer. A configured Firestore store must answer authoritatively.

During rollout, avoid serving the old linking code alongside the changed code. Existing profiles supply the legacy ownership check without a backfill.
