# batch-transcription Specification

## Purpose
Limit how long interrupted batches retain transcripts and Telegram file identifiers while allowing active work to resume from saved results.

## Requirements

### Requirement: Transcription batch inactivity deadline
The system SHALL store a native UTC Firestore Timestamp for batch cleanup, separate from the media collection deadline. The cleanup deadline SHALL be 24 hours after batch creation or the most recent successful step. Successful steps are acceptance of new media, first submission, first transition to processing, and saving a previously unsaved successful transcript. Reads, no-op transitions, duplicate requests, and errors SHALL leave the deadline unchanged.

#### Scenario: Retry within the inactivity window
- **WHEN** a task resumes before its cleanup deadline after an interruption
- **THEN** it continues from stored checkpoints and only a newly saved successful transcript extends the deadline during resumed processing

#### Scenario: Dispatch reaches the inactivity deadline
- **WHEN** a matching task is dispatched at or after the cleanup deadline
- **THEN** the system purges the batch content and acknowledges the task without downloading, transcribing, delivering, or retrying it
- **AND** a dispatch for a missing or replaced batch leaves any current batch untouched

#### Scenario: Time runs out during an attempt
- **WHEN** an attempt reaches the cleanup deadline during processing
- **THEN** it starts no further download, transcription, or delivery and does not save late results to the expired batch

#### Scenario: Start again after expiry
- **WHEN** the user starts transcription after their previous batch has expired
- **THEN** the system allows a new batch with a new batch ID

#### Scenario: Delivery completes before expiry
- **WHEN** delivery succeeds or its final attempt fails
- **THEN** the system immediately purges the content and retains content-free metadata until the existing cleanup deadline

#### Scenario: Existing batch has no cleanup timestamp
- **WHEN** the system encounters a legacy batch without a cleanup timestamp
- **THEN** it uses a reliable recorded creation time as the fallback baseline and persists the timestamp on an ordinary write
- **AND** it does not scan or delete other legacy documents
