# Step 1 — Setup Guide

> **Goal:** Tally form → n8n → Supabase lead → Telegram deep-link → personalized greeting.
> Do **not** build the LLM conversation, Cal.com booking, or reminders yet.

---

## 0. Prerequisites

| Tool | Install |
|------|---------|
| Docker Desktop + WSL 2 | <https://docs.docker.com/desktop/install/windows-install/> |
| cloudflared | `winget install Cloudflare.cloudflared` |
| Git | `winget install Git.Git` |

**Cap WSL memory** — copy `.wslconfig` from this repo to `C:\Users\<you>\.wslconfig`, then:
```powershell
wsl --shutdown          # wait ~10 s
# reopen Docker Desktop
```

---

## 1. Create the Supabase project

1. Go to <https://supabase.com/dashboard> → **New Project** (free tier).
2. Note your **Project URL** and **service_role key** (Settings → API).
3. Open the **SQL Editor**, paste the contents of [`sql/schema.sql`](../sql/schema.sql), and **Run**.
4. Verify: in **Table Editor** you should see `clients`, `leads`, `messages`, and one row in `clients` (`demo-roofing`).

---

## 2. Create the Telegram bot

1. Open Telegram → talk to [@BotFather](https://t.me/BotFather).
2. `/newbot` → pick a name and username (e.g. `ApexRoofingBot`).
3. Copy the **bot token** (`123456789:AAxx...`).
4. Note the bot **username** (without `@`).

---

## 3. Create the Tally form

Build a simple form with these fields (names can vary — the Code node does fuzzy matching):

| Field | Tally type |
|-------|-----------|
| Full Name | Short text |
| Email **or** Phone | Email / Phone |
| Service Needed | Dropdown: `Roof Repair`, `Full Roof Replacement`, `Roof Inspection`, `Storm Damage Assessment` |

### Thank-you page redirect — pick one option

> [!IMPORTANT]
> You need the prospect to land on the Telegram deep-link **with the submission ID** after they submit.

**Option A — Tally redirect with submission ID variable**

1. In Tally → form settings → **After submit** → **Redirect to URL**.
2. Try: `https://t.me/<BOT_USERNAME>?start={{submissionId}}`
   (or `{responseId}` — Tally's merge-tag syntax may vary; check their docs).
3. Submit a test entry and see if the URL contains a real ID. If yes, you're done.

**Option B — Hidden field with a pre-generated code**

If Tally cannot inject the submission ID into the redirect:

1. Add a **Hidden Field** called `lookup_key` to the form.
2. Pre-fill it via the form URL: `https://tally.so/r/FORM_ID?lookup_key=UNIQUE_CODE`
   - You (or your landing page) must generate a unique code per visitor.
   - Quick test: just open the form URL with `?lookup_key=manual-test-123`.
3. Set redirect to `https://t.me/<BOT_USERNAME>?start=UNIQUE_CODE`
   - If Tally supports merge tags in the redirect, use `?start={{lookup_key}}`.
   - If not, your landing page must generate the code AND build both the form URL and the redirect URL with the same code.

The **Code – Normalize Tally Payload** node checks for both: it prefers a `lookup_key` hidden field if present, otherwise falls back to `data.responseId` / `data.submissionId`.

### Tally webhook

1. Tally → **Integrations** → **Webhooks** → add a webhook.
2. Leave the URL blank for now — you'll paste the tunnel URL in step 8.

---

## 4. Set up the `.env` file

```powershell
cp .env.example .env
# Edit .env — fill in every value:
#   N8N_ENCRYPTION_KEY   → openssl rand -hex 32  (or any long string)
#   SUPABASE_URL         → your project URL
#   SUPABASE_SERVICE_ROLE_KEY → the service_role key
#   TELEGRAM_BOT_TOKEN   → from BotFather
#   TELEGRAM_BOT_USERNAME → bot username without @
#   WEBHOOK_URL          → leave as placeholder; updated after tunnel starts
```

---

## 5. Start n8n

```powershell
docker compose up -d
# wait ~20 s, then open http://localhost:5678
# create your n8n owner account on first visit
```

---

## 6. Create n8n credentials

In n8n → **Settings → Credentials** → **Add Credential**:

### Supabase credential
- **Type:** Supabase
- **Name:** `Supabase`  (must match the workflow JSON)
- **Host:** your Supabase project URL (e.g. `https://xxxx.supabase.co`)
- **Service Role Key:** your service_role key

### Telegram credential
- **Type:** Telegram
- **Name:** `Telegram Bot`  (must match the workflow JSON)
- **Bot Token:** from BotFather

---

## 7. Import the workflow

1. In n8n → **Workflows → Import from File**.
2. Select `workflows/01-intake-and-start.json`.
3. **Open every node** and fix credentials / parameters (see checklist below).
4. **Do not activate yet** — wait until the tunnel is running.

### Nodes to verify after import

| Node | What to check |
|------|---------------|
| **Webhook – Tally Intake** | Path should be `tally-intake`, method `POST`, response mode `Respond to Webhook node`. |
| **Code – Normalize Tally Payload** | Open and review the JS. Confirm it runs without syntax errors (use *Test Step*). |
| **Supabase – Insert Lead** | Assign the **Supabase** credential. Set table to `leads`. Set field mapping to **Auto-Map Input Data** or manually map: `source_submission_id`, `full_name`, `contact_handle`, `service_requested`, `client_slug`. Set error handling to **Continue on Fail** (so duplicates don't crash the workflow). |
| **Respond to Webhook** | Defaults are fine (200 OK). |
| **Telegram Trigger** | Assign **Telegram Bot** credential. Confirm updates include `message` and `callback_query`. |
| **Switch – Route Update** | Rule 0: `$json.message?.text` *starts with* `/start `. Rule 1: `$json.callback_query?.id` *is not empty*. Fallback output enabled. The expression syntax and operator names may differ in your n8n version — rebuild the rules in the UI if import garbles them. |
| **Code – Parse Start Command** | Review JS. |
| **Supabase – Get Lead** | Assign the **Supabase** credential. Operation `Get`, table `leads`, filter `source_submission_id` = `{{ $('Code - Parse Start Command').first().json.lookup_key }}`, **Always Output Data** = ON. |
| **IF – Lead Found** | Condition: `{{ Boolean($json.id) }}` is `true` (boolean). |
| **Wait – 3s Before Retry** | Resume after time interval: `3` seconds. |
| **Supabase – Get Lead Retry** | Same settings as **Supabase – Get Lead** (**Always Output Data** = ON). |
| **IF – Lead Found Retry** | Condition: `{{ Boolean($json.id) }}` is `true` (boolean). |
| **Supabase – Update Lead** | Assign **Supabase** credential. Operation `Update`, table `leads`, filter `id` equals `{{ $json.id }}`, fields: `telegram_chat_id`, `status` = `qualifying`, `last_interaction_at`. |
| **Supabase – Get Client** | Assign **Supabase** credential. Operation `Get`, table `clients`, filter `slug` = `{{ $json.client_slug }}`. |
| **Code – Build Greeting** | Pure JS (no `process.env` or `fetch`). Review template text. |
| **Telegram – Send Greeting** | Assign credential. `chatId` = `{{ $json.chat_id }}`, `text` = `{{ $json.greeting }}`. |
| **Supabase – Insert Message** | Assign **Supabase** credential. Operation `Create`, table `messages`, fields: `lead_id`, `role` = `assistant`, `content`. |
| **Telegram – Send Not Found** | Assign credential. `chatId` = `{{ $('Code - Parse Start Command').first().json.chat_id }}`. |
| **NoOp** nodes | Placeholders — nothing to configure. |

> [!WARNING]
> The JSON is **not guaranteed** to import cleanly across n8n versions. Treat it as a scaffold — you will likely need to re-create the Switch conditions and Supabase field mappings in the UI.

---

## 8. Start the Cloudflare tunnel

```powershell
.\scripts\start-tunnel.ps1
# or in WSL:  bash scripts/start-tunnel.sh
```

The script prints the tunnel URL. Copy it, then:

1. **Update `.env`** — set `WEBHOOK_URL` to the tunnel URL.
2. **Restart n8n:**
   ```powershell
   docker compose restart
   ```
3. **Update Tally webhook URL** — paste `<TUNNEL_URL>/webhook/tally-intake` into Tally's webhook settings.

---

## 9. Activate the workflow

In n8n, toggle the workflow **Active** (top-right switch).

n8n's Telegram Trigger node will automatically call Telegram's `setWebhook` API using your `WEBHOOK_URL`. Verify:

```bash
curl -s "https://api.telegram.org/bot<BOT_TOKEN>/getWebhookInfo" | python -m json.tool
```

You should see `"url": "https://<tunnel>/webhook-waiting/..."` and `"pending_update_count": 0`.

> If the webhook URL is wrong or missing, deactivate → reactivate the workflow. n8n re-registers on each activation.

---

## 10. End-to-end test

### Test A — fake Tally POST (no form needed)

```bash
# In WSL:
bash scripts/fake-tally-post.sh https://<TUNNEL_URL>
```

The script prints the submission ID and the deep-link URL.

### Test B — open the deep link

1. Open `https://t.me/<BOT_USERNAME>?start=<SUBMISSION_ID>` in your browser or Telegram.
2. Tap **Start** in the bot chat.
3. You should receive the personalized greeting within a few seconds.

### Verify in Supabase

- `leads` table: a row with the submission ID, `status = 'qualifying'`, `telegram_chat_id` populated.
- `messages` table: one row with `role = 'assistant'` and the greeting text.

### Test C — real Tally form (optional)

1. Open your Tally form, fill it out, and submit.
2. Check that the thank-you page redirects to the Telegram deep link.
3. Tap **Start** in Telegram and confirm the greeting arrives.

---

## What's next (not built yet)

| Step | Description |
|------|-------------|
| **Step 2** | Wire the "Other Messages" branch to an LLM (Gemini / OpenAI) for qualification conversations. |
| **Step 3** | Wire the "Callback Query" branch for inline-keyboard interactions and Cal.com booking. |
| **Step 4** | Add booking confirmations and follow-up reminders. |
