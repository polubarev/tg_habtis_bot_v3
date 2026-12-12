# Change: Expire inactive transcription batches

## Why

An interrupted batch can retain Telegram file identifiers and transcripts after its retries stop. The existing collection deadline governs how long the user can add media. It does not cover queued or processing batches.

## What Changes

- Give each batch a 24-hour inactivity deadline based on its last successful step.
- Apply the deadline during dispatch and when starting or resuming a batch. Keep the existing immediate cleanup after delivery and final delivery failure.
- Write the deadline as a Firestore Timestamp so a separately approved TTL policy can remove inactive documents.

## Impact

- Affected specs: batch-transcription
- Affected code: transcription batch model and repository, dispatch processing, and the Telegram transcription flow
- Rollout: deployment, Firestore TTL configuration, and cleanup of untouched legacy documents require separate approval.
