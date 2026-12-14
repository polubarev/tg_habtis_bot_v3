
# Habits & Diary Telegram Bot 2.0

Early scaffold based on the provided project/technical description. The goal is a modular
Telegram bot (FastAPI webhook on Cloud Run) that captures diary and habits, extracts
structured data with an LLM, and writes everything to user-managed Google Sheets.

## Capabilities
- Diary + habits logging with LLM extraction into Google Sheets.
- Dream, thought, and reflection logging (reflection answers are parsed from a single reply).
- Weekly analysis: LLM summary over the last 7 completed days (habits, dreams, thoughts, reflections).
- Voice messages: optional Whisper-based transcription for voice input.
- Configurable habit fields and reflection questions.
- Multi-language interface (RU/EN) with per-user settings.
- User feedback capture.
- Timezone and reminder scheduling (Cloud Tasks): daily reminder + smart nudges (conditional).

## Getting started
1. Create and activate a Python 3.11+ virtualenv.
2. Install dependencies: `pip install -e '.[dev]'` or `pip install -r requirements.txt` once added.
3. Copy `.env.example` to `.env` and fill tokens/IDs (Telegram bot token, OpenRouter key, OpenAI key for Whisper, webhook secret, GCP project info).
4. Run locally: `uvicorn src.main:app --reload --port 8001`.

## Set Telegram webhook
- Fill `TELEGRAM_BOT_TOKEN`, `TELEGRAM_WEBHOOK_URL` (base service URL), and optionally `TELEGRAM_WEBHOOK_SECRET` in `.env`.
- Run `python scripts/setup_webhook.py` to register the webhook; the script appends `/telegram/webhook` to the base URL automatically.

## Deploy to Cloud Run
Deployment is handled by `scripts/deploy_cloud_run.sh`. Run it from Git Bash, WSL, Linux, macOS, or Google Cloud Shell.
Shell scripts are tracked with LF line endings via `.gitattributes`, so the same checkout works from macOS and WSL.

On Windows PowerShell, use the native equivalent:

```powershell
.\scripts\deploy_cloud_run.ps1 -ProjectId tg-bot-sso -Region europe-west1
```

1. Install and authenticate the Google Cloud CLI:
   ```bash
   gcloud auth login
   gcloud auth application-default login
   gcloud config set project "$GCP_PROJECT_ID"
   ```

2. Enable required APIs:
   ```bash
   gcloud services enable \
     run.googleapis.com \
     artifactregistry.googleapis.com \
     cloudbuild.googleapis.com \
     secretmanager.googleapis.com \
     firestore.googleapis.com \
     cloudtasks.googleapis.com \
     sheets.googleapis.com
   ```

3. Create the Artifact Registry repo once:
   ```bash
   gcloud artifacts repositories create habits-bot \
     --repository-format=docker \
     --location="$GCP_REGION"
   ```

4. Create the runtime service account once:
   ```bash
   gcloud iam service-accounts create tg-habits-bot \
     --display-name="Telegram Habits Bot"

   gcloud projects add-iam-policy-binding "$GCP_PROJECT_ID" \
     --member="serviceAccount:tg-habits-bot@$GCP_PROJECT_ID.iam.gserviceaccount.com" \
     --role="roles/datastore.user"
   ```

5. Copy `.env.example` to `.env` and set at least:
   ```dotenv
   GCP_PROJECT_ID=your-project-id
   GCP_REGION=europe-west1
   TELEGRAM_BOT_TOKEN=...
   TELEGRAM_WEBHOOK_SECRET=...
   REMINDERS_DISPATCH_SECRET=...
   TRANSCRIPTION_DISPATCH_SECRET=...
   OPENROUTER_API_KEY=...
   OPENAI_API_KEY=...
   SERVICE_NAME=habits-diary-bot
   REPO=habits-bot
   BUILD_STRATEGY=cloud
   SET_TELEGRAM_WEBHOOK=true
   ```

   Long-running operation budgets are independently configurable:
   `TELEGRAM_DOWNLOAD_TIMEOUT_SECONDS`, `TRANSCRIPTION_TIMEOUT_SECONDS`,
   `LLM_TIMEOUT_SECONDS`, and `SHEETS_TIMEOUT_SECONDS`. The legacy
   `OPERATION_TIMEOUT_SECONDS` remains available as a shared fallback.

6. Recommended: create Secret Manager secrets for sensitive values. Secret names must exactly match the env var names:
   ```bash
   printf '%s' "$TELEGRAM_BOT_TOKEN" | gcloud secrets create TELEGRAM_BOT_TOKEN --data-file=-
   printf '%s' "$TELEGRAM_WEBHOOK_SECRET" | gcloud secrets create TELEGRAM_WEBHOOK_SECRET --data-file=-
   printf '%s' "$REMINDERS_DISPATCH_SECRET" | gcloud secrets create REMINDERS_DISPATCH_SECRET --data-file=-
   printf '%s' "$TRANSCRIPTION_DISPATCH_SECRET" | gcloud secrets create TRANSCRIPTION_DISPATCH_SECRET --data-file=-
   printf '%s' "$OPENROUTER_API_KEY" | gcloud secrets create OPENROUTER_API_KEY --data-file=-
   printf '%s' "$OPENAI_API_KEY" | gcloud secrets create OPENAI_API_KEY --data-file=-

   BOT_PRINCIPAL="serviceAccount:tg-habits-bot@$GCP_PROJECT_ID.iam.gserviceaccount.com"
   for secret in TELEGRAM_BOT_TOKEN TELEGRAM_WEBHOOK_SECRET REMINDERS_DISPATCH_SECRET \
     TRANSCRIPTION_DISPATCH_SECRET OPENROUTER_API_KEY OPENAI_API_KEY; do
     gcloud secrets add-iam-policy-binding "$secret" --project="$GCP_PROJECT_ID" \
       --member="$BOT_PRINCIPAL" --role=roles/secretmanager.secretAccessor
   done
   ```

   For a quick test without Secret Manager, set `USE_SECRET_MANAGER=false` in `.env`; this passes secrets as Cloud Run env vars.

7. Create the bot's Cloud Tasks queues in a new project and grant access on each queue.
   The reminders queue also needs task deletion so the bot can cancel or reschedule a reminder.
   ```bash
   REMINDERS_QUEUE="${REMINDERS_QUEUE_NAME:-reminders}"
   TRANSCRIPTION_QUEUE="${TRANSCRIPTION_QUEUE_NAME:-transcriptions}"
   BOT_PRINCIPAL="serviceAccount:tg-habits-bot@$GCP_PROJECT_ID.iam.gserviceaccount.com"
   gcloud tasks queues create "$REMINDERS_QUEUE" --location="$GCP_REGION" --project="$GCP_PROJECT_ID"
   gcloud tasks queues create "$TRANSCRIPTION_QUEUE" --location="$GCP_REGION" --project="$GCP_PROJECT_ID" \
     --max-concurrent-dispatches=2 --max-dispatches-per-second=1 \
     --max-attempts="${TRANSCRIPTION_TASK_MAX_ATTEMPTS:-5}"
   for queue in "$REMINDERS_QUEUE" "$TRANSCRIPTION_QUEUE"; do
     gcloud tasks queues add-iam-policy-binding "$queue" --location="$GCP_REGION" \
       --project="$GCP_PROJECT_ID" --member="$BOT_PRINCIPAL" --role=roles/cloudtasks.enqueuer
   done
   gcloud tasks queues add-iam-policy-binding "$REMINDERS_QUEUE" --location="$GCP_REGION" \
     --project="$GCP_PROJECT_ID" --member="$BOT_PRINCIPAL" --role=roles/cloudtasks.taskDeleter
   ```

8. Deploy:
   ```bash
   bash scripts/deploy_cloud_run.sh
   ```

The script builds the container, deploys `src.main:app` to Cloud Run on port `8080`, prints the service URL, and if `SET_TELEGRAM_WEBHOOK=true` registers Telegram to `https://SERVICE_URL/telegram/webhook`.
For a custom Telegram webhook base URL, set `TELEGRAM_SET_WEBHOOK_URL`; otherwise leave it empty so the script uses the deployed Cloud Run service URL automatically.

After deploy, check:
```bash
curl "$SERVICE_URL/health"
```

If webhook registration fails with HTTP 401, the bot token used by the deploy script is invalid. With `USE_SECRET_MANAGER=true`, the script reads Secret Manager secret `TELEGRAM_BOT_TOKEN` for the `setWebhook` call when that secret exists; otherwise it uses local `TELEGRAM_BOT_TOKEN`.

For Google Sheets writes in production, share each target spreadsheet with the runtime service account email, usually `tg-habits-bot@GCP_PROJECT_ID.iam.gserviceaccount.com`, with Editor access.

## Google Sheets setup (local/dev)
1) Create a Service Account in your GCP project, generate a JSON key, and **do not commit it**. Store it outside the repo or under `src/secrets/` (ignored by git).
2) Set `google_credentials_path` in `.env` to the JSON location, e.g. `google_credentials_path=~/.config/habits-bot/service_account.json` or `google_credentials_path=src/secrets/sa.json`.
3) Share your target Google Sheet with the service account email (from the JSON) with **Editor** access.
4) Send the Sheet link or ID to the bot in a private Telegram chat using `/config`.
5) For a new link, put the temporary code in cell A1 of a tab named `Bot Verification`
   and send `Verify` in the chat. The code expires in 10 minutes and you can clear
   the cell after linking. A verified link stays reserved for the same Telegram account after reset.

## Persistence (Firestore)
- Session/user state can persist across restarts if Firestore is available. Set `gcp_project_id` in `.env` and `google_credentials_path` to a service account with Firestore access. If Firestore API is disabled or unreachable, the bot automatically falls back to in-memory stores (state resets on restarts).
- Collections used: `users`, `sessions` (see `src/config/settings.py` for names).

### Session TTL (required)
In-progress sessions hold raw diary text in `pending_entry` / `temp_data`. Application code
only deletes an expired session the next time that same user is seen, so an abandoned
session would otherwise keep its content forever. Create the TTL policy once per project:

```bash
gcloud firestore fields ttls update expires_at --collection-group=sessions --enable-ttl --project="$GCP_PROJECT_ID"
gcloud firestore fields ttls update expires_at --collection-group=text_entry_collections --enable-ttl --project="$GCP_PROJECT_ID"
```

Verify it is active (`state: ACTIVE`, may take a few minutes):

```bash
gcloud firestore fields ttls list --collection-group=sessions --project="$GCP_PROJECT_ID"
gcloud firestore fields ttls list --collection-group=text_entry_collections --project="$GCP_PROJECT_ID"
```

Firestore TTL only acts on native timestamp fields; `SessionRepository.save` writes
`expires_at` as a timestamp specifically for this, so don't change it back to a string.

## Commands
- `/start` — welcome, shows keyboard
- `/config` — set/change Google Sheet (prompts to share with service account)
- `/habits` — diary + habits flow
- `/dream` — dream log
- `/thought` — quick note
- `/reflect` — answer custom questions
- `/habits_config` — add/remove/reset habit fields
- `/reflect_config` — manage reflection questions
- `/help` — help text + keyboard

Text-entry flows collect one or more text or voice messages. Use the inline
**Done** button to process the combined entry, **Undo last** to remove the most
recent part, or **Cancel** to discard it. Combined entries are limited to
30,000 Telegram UTF-16 units; long confirmations are returned in safe chunks.

## Menu actions (main/config keyboard)

The main menu has four sections in two rows:

| 📓 Records | 📊 Review |
| --- | --- |
| 🧰 Tools | ⚙️ Config |

- **Records:** Habits / Day, Dream, Thought, and Reflection.
- **Review:** Week Analysis and On this day.
- **Tools:** Transcription and Help.
- **Config:** existing settings, including Sheet, habit fields, questions, and reminders.

Each section has a **Back** button to return to the main menu. Finish or cancel an
active input flow before switching sections; category buttons are never added to
entry text. Use the flow's **Cancel** control or `/cancel` to stop the current action.
Existing commands and action buttons from older keyboards continue to work.

Settings and review actions:

- Week analysis — weekly LLM summary from the last 7 days
- Language — switch interface language
- Feedback — send feedback to maintainers
- Timezone — set timezone used for reminders and weekly analysis
- Reminders — configure daily reminder and smart nudges (or disable)
- Reset — delete the bot profile/settings/session and cancel reminders. Existing Google Sheets
  rows, submitted feedback, and usage analytics are retained.

## Next steps
- Add tests (unit + integration) per the technical description.
- Expand validation and error handling around Sheets/LLM integrations.

# TODOs
- update habit feature
- option to choose habit for deletion using buttons
# Voice transcription

Send or forward voice notes, videos, or round video messages directly to get a transcript in reply to each message. Videos do not enter an active diary or other input workflow. The Telegram download limit is 20 MB per file.

Open `🧰 Инструменты / 🧰 Tools` → `🎙 Расшифровка / 🎙 Transcription`, or use
`/transcription`. It collects up to ten
Telegram voice notes, audio files, videos, or video notes and processes them through a
dedicated Cloud Tasks queue.

Batch transcripts and file identifiers are cleared after delivery or the final failed
delivery attempt. An interrupted batch expires after 24 hours without progress. New
media, initial submission, the first processing claim and new successful transcripts
refresh this window. Once it expires, start a new batch and resend the media.

The worker clears expired content when it encounters the batch. Background deletion
of abandoned documents requires a separate Firestore TTL policy on
`transcription_batches.purge_at` (a Timestamp). Verify the deployed writer before
enabling that policy. Keep `expires_at` for the shorter media collection window.
Existing documents without `purge_at` are outside that policy until updated.

Production configuration requires `TRANSCRIPTION_DISPATCH_SECRET` plus a Cloud Tasks queue
named by `TRANSCRIPTION_QUEUE_NAME` (default: `transcriptions`). The deployment script prints
the recommended `gcloud tasks queues create` command. The worker endpoint is
`/transcriptions/dispatch`; `TRANSCRIPTION_DISPATCH_URL` may override its public base URL.
