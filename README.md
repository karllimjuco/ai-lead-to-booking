# ⚡ AI Lead to Booking (Step 1: Intake & Deep-Link Handshake)

An open-source, **$0-budget automated inbound qualification and booking engine** built with self-hosted **n8n**, **Supabase Postgres**, **Cloudflare Tunnels**, **Tally Forms**, and the **Telegram Bot API**.

This repository contains **Step 1: Intake & Telegram Deep-Link Handoff**. It bridges web-form submissions directly into a two-way conversational Telegram bot with zero lost context.

---

## 📸 Workflow Architecture

The entire flow is managed within a single, unified n8n workflow designed to handle webhook-based intake and real-time Telegram updates without webhook collisions.

![n8n AI Lead to Booking Workflow](docs/workflow-diagram.png)

---

## 🎯 How It Works (Step 1 MVP)

```mermaid
sequenceDiagram
    autonumber
    actor Prospect
    participant Tally as Tally Form
    participant n8n as n8n (Intake Webhook)
    participant Supabase as Supabase Postgres
    participant Telegram as Telegram Bot

    Prospect->>Tally: Submits form (Name, Contact, Service)
    Tally->>n8n: POST /webhook/tally-intake
    n8n->>Supabase: Insert lead (status='new', source_submission_id)
    n8n-->>Tally: 200 OK
    Tally-->>Prospect: Redirect to https://t.me/BOT?start=<submission_id>
    Prospect->>Telegram: Taps "Start" (/start <submission_id>)
    Telegram->>n8n: Telegram Webhook Trigger
    n8n->>Supabase: Query lead by submission_id & Link chat_id
    n8n->>Supabase: Update status -> 'qualifying'
    n8n->>Telegram: Send personalized greeting (Lead Name + Service)
    n8n->>Supabase: Log assistant message in messages table
```

### Branch A: Form Intake
1. **Tally Webhook Trigger:** Catches incoming submission data at `/webhook/tally-intake`.
2. **Normalize Payload (Code Node):** Standardizes field names (name, contact handle, service requested) and generates/sanitizes a deep-link safe `source_submission_id` (supporting both Tally's submission ID or pre-generated hidden keys).
3. **Supabase Insert:** Stores the lead into `leads` table with `status = 'new'`. Duplicate submissions are gracefully handled.
4. **Immediate 200 OK Response:** Confirms receipt back to Tally.

### Branch B: Telegram Deep-Link Handshake
1. **Telegram Trigger:** Listens for bot updates (`message` & `callback_query`).
2. **Switch Router:** Inspects incoming payloads:
   - Starts with `/start <key>`: Parses the deep-link token.
   - `callback_query`: Reserved for inline booking calendars (Step 3).
   - Other text: Reserved for conversational LLM qualification (Step 2).
3. **Lookup & Link Lead:** Queries Supabase using the submission key (with built-in retry logic). When matched, links `telegram_chat_id` and advances lead status to `'qualifying'`.
4. **Personalized Greeting:** Dispatches a dynamic greeting referencing the prospect's name and selected service.
5. **Message Logging:** Logs the outbound assistant message into the `messages` table for conversational memory.

---

## 🛠️ Tech Stack & Budget

| Component | Technology | Cost |
| :--- | :--- | :--- |
| **Workflow Engine** | [n8n](https://n8n.io/) Community Edition (Docker) | **$0** (Self-hosted) |
| **Database** | [Supabase](https://supabase.com/) Postgres + Row Level Security | **$0** (Free Tier) |
| **Tunneling** | [Cloudflare Quick Tunnels](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/) (`cloudflared`) | **$0** (Free) |
| **Web Forms** | [Tally](https://tally.so/) | **$0** (Free Tier) |
| **Messaging** | Telegram Bot API | **$0** (Free) |

> **Host Resource Profile:** Capped at **600MB container RAM**, optimized to run smoothly on lightweight machines and WSL2.

---

## 📁 Repository Structure

```text
├── .env.example              # Template for environment variables
├── .gitignore                # Protects secrets (.env, logs)
├── .wslconfig                # Memory capping for WSL2 (Windows users)
├── docker-compose.yml        # Lightweight n8n container definition
├── docs/
│   ├── SETUP.md              # Detailed step-by-step setup walkthrough
│   └── workflow-diagram.png  # Rendered visual architecture of the n8n canvas
├── scripts/
│   ├── code-nodes/           # Source JS for n8n code nodes (version-controlled)
│   ├── fake-tally-post.sh    # E2E test script to simulate form submission
│   ├── generate-diagram.py   # Script to generate workflow diagram image
│   ├── generate-workflow.py  # Builds the workflow JSON from JS modules
│   ├── start-tunnel.ps1      # PowerShell script for Cloudflare tunnel
│   └── start-tunnel.sh       # Bash script for Cloudflare tunnel
├── sql/
│   └── schema.sql            # Supabase Postgres schema, indexes, RLS & seed data
└── workflows/
    └── 01-intake-and-start.json  # Importable n8n workflow file
```

---

## 🚀 Quick Start

For detailed step-by-step instructions, see **[docs/SETUP.md](docs/SETUP.md)**.

### 1. Database Setup
Copy [`sql/schema.sql`](sql/schema.sql) and execute it in your **Supabase SQL Editor**. This creates:
- `clients` (Multi-tenant configuration & seed contractor row)
- `leads` (Lead states: `new` -> `qualifying` -> `qualified` -> `booked` -> `disqualified`)
- `messages` (Chat transcripts and role tracking)

### 2. Configure Environment
```bash
cp .env.example .env
# Fill in your N8N_ENCRYPTION_KEY, SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, TELEGRAM_BOT_TOKEN
```

### 3. Launch n8n & Tunnel
```bash
# Start container
docker compose up -d

# Start Cloudflare tunnel (PowerShell or Bash)
.\scripts\start-tunnel.ps1
```
Update `WEBHOOK_URL` in `.env` with the generated URL and run `docker compose restart`.

### 4. Import Workflow
1. Open n8n at `http://localhost:5678`.
2. Navigate to **Workflows** → **Import from File** → select `workflows/01-intake-and-start.json`.
3. Add your Supabase and Telegram credentials, then toggle the workflow to **Active**.

---

## 🧪 Testing the Pipeline

Test the complete handoff without needing a live Tally form:

```bash
# 1. Fire a mock submission
bash scripts/fake-tally-post.sh http://localhost:5678

# 2. Click the output URL in your terminal:
# https://t.me/<YOUR_BOT>?start=test-...

# 3. Press "Start" in Telegram -> receive your personalized greeting!
```

---

## 🔮 Roadmap

- [x] **Step 1: Inbound Intake & Deep-Link Handshake**
- [ ] **Step 2: AI Qualification Dialogue** (Gemini / OpenAI tool-calling for qualification criteria)
- [ ] **Step 3: Interactive Booking** (Cal.com / Google Calendar inline keyboard integration)
- [ ] **Step 4: Automated Follow-ups & Reminders**
