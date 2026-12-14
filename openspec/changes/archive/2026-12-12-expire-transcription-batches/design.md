# Design

## Deadline

Keep `expires_at` as the media collection deadline. Store `purge_at` separately as a timezone-aware UTC datetime and write it as a native Firestore Timestamp. Creation starts a 24-hour window. Accepting new media, first submission, first transition to processing, and a newly saved successful transcript each start a new 24-hour window. Reads, duplicate operations, no-op claims, failed attempts, error checkpoints, and delivery retries leave the deadline unchanged. A retry cannot repeat a previously counted transition to extend the deadline.

The current collection limits of ten items and 60 minutes of media still apply. The dispatch attempt keeps its configured deadline, currently 30 minutes by default. Five attempts and a one-hour maximum backoff leave room for ordinary retries within the proposed window. Queue delay has no guaranteed bound, so a sufficiently delayed task can expire and its media may need to be submitted again.

## Dispatch and cleanup

Check the batch ID and deadline together when claiming or changing a batch. At or after the deadline, clear stored file identifiers and transcript content for the matching batch and acknowledge a late dispatch without retrying. A dispatch for a missing or replaced batch has no effect. Allow a user to start a new batch after the old one expires.

An attempt already underway uses the smaller of its remaining processing budget and the time until expiry for work that can block. Check eligibility before starting further downloads, transcription, or delivery. A response that arrives late cannot be saved to an expired or replaced batch. A request already accepted by an external service may finish there.

Keep immediate content cleanup after delivery and final delivery failure. Preserve content-free delivery metadata until the existing inactivity deadline so a replay can be recognized. Once a document is gone, a dispatch with its old batch ID is stale.

## Existing documents and rollout

Read documents without `purge_at`. For legacy batches with a recorded creation time, use that time as the fallback baseline because historical updates can include failed attempts. Persist the timestamp when an ordinary operation writes the document. When there is no reliable baseline, start the deadline at the next substantive successful step and leave untouched records for separate review. No bulk migration or deletion is part of this change.

The application can clean up expired batches it encounters. Automatic physical deletion of untouched documents requires a separate Firestore TTL policy and is asynchronous. An application rollback restores the prior behavior. Content already purged cannot be recovered by rolling back.
