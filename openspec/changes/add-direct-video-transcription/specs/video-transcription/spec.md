## ADDED Requirements
### Requirement: Direct video transcription
The bot SHALL transcribe sent or forwarded Telegram videos and video notes without requiring a button and reply to each message with its transcript.

#### Scenario: Standalone video
- **WHEN** a user sends or forwards a video or video note outside an explicit transcription batch
- **THEN** the bot replies to that message with its transcript
- **AND** the transcript does not change an active diary or other input workflow

#### Scenario: Explicit batch
- **WHEN** a user sends or forwards a video or video note while collecting a transcription batch
- **THEN** the bot adds it to the batch instead of transcribing it directly

#### Scenario: Transcription failure
- **WHEN** a video cannot be downloaded or transcribed, or exceeds the download limit
- **THEN** the bot provides a localized error message
