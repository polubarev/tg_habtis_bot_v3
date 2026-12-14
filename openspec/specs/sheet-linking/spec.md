# sheet-linking Specification

## Purpose
Restrict diary spreadsheet linking to a verified editor in a private Telegram chat and keep each verified spreadsheet bound to one Telegram account.

## Requirements

### Requirement: Verify spreadsheet editing access
The bot SHALL require a short-lived random challenge that the requesting Telegram account puts in a dedicated verification cell in the target spreadsheet before it can establish a new binding. The bot SHALL issue and verify the challenge only in a private chat. The challenge is evidence of spreadsheet edit access.

#### Scenario: User submits a link without proof
- **WHEN** a Telegram user provides an unbound spreadsheet ID
- **THEN** the bot issues a challenge without reading diary cells, creating diary tabs or saving the binding

#### Scenario: User verifies the challenge
- **WHEN** the user confirms before expiry and the target cell contains the challenge issued to that account
- **THEN** the bot may initialize the spreadsheet and attempt the binding

#### Scenario: Invalid or expired proof
- **WHEN** the proof is missing, mismatched, expired or inaccessible
- **THEN** the bot leaves the binding unchanged

### Requirement: Enforce exclusive spreadsheet binding
The repository SHALL serialize new bindings for the same spreadsheet and retain the verified claimant across profile updates and reset. Existing profile bindings SHALL be recognized during rollout.

#### Scenario: Two accounts try to bind the same spreadsheet
- **WHEN** two accounts attempt to finalize a binding for one spreadsheet
- **THEN** at most one account obtains it and the second cannot replace it

#### Scenario: Existing account submits its current spreadsheet
- **WHEN** the account resubmits its current spreadsheet
- **THEN** the bot can validate the existing binding without a new challenge

#### Scenario: Ownership storage is unavailable
- **WHEN** a configured Firestore backend cannot check or commit ownership
- **THEN** the bot refuses the binding change
