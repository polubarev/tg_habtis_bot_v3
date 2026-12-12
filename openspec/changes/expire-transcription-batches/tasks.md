## 1. Implementation after proposal approval

- [x] 1.1 Add a separate native UTC `purge_at` field and update it only on successful steps. Preserve the collection deadline and handle legacy documents without a data migration.
- [x] 1.2 Enforce expiry and batch identity when claiming, processing, and starting batches. Preserve immediate content cleanup and retry checkpoints.

## 2. Local verification

- [x] 2.1 Run `tests/test_session_expiry.py` and `tests/test_batch_transcription.py` with synthetic data and mocked services.
- [x] 2.2 Verify native Timestamp serialization, interruption after a checkpoint, successful resume, expiry at the deadline, late dispatch for a replaced batch, and legacy documents.
