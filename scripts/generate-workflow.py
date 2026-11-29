#!/usr/bin/env python3
"""
generate-workflow.py
Reads the Code-node JS files and assembles the n8n workflow JSON.
Run:  python scripts/generate-workflow.py
"""

import json, os, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CODE = ROOT / "scripts" / "code-nodes"

def read_js(name):
    return (CODE / name).read_text(encoding="utf-8")

# ── JavaScript sources ──────────────────────────────────────────
normalize_tally_js   = read_js("normalize-tally.js")
parse_start_js       = read_js("parse-start.js")
lookup_link_lead_js  = read_js("lookup-link-lead.js")
log_message_js       = read_js("log-message.js")

# ── Credential placeholders (user replaces after import) ───────
SUPA_CRED  = {"supabaseApi":  {"id": "CHANGE_ME", "name": "Supabase"}}
TGRAM_CRED = {"telegramApi":  {"id": "CHANGE_ME", "name": "Telegram Bot"}}

# ── Nodes ───────────────────────────────────────────────────────
nodes = [
    # ===== Branch A: Tally Intake =====
    {
        "parameters": {
            "path": "tally-intake",
            "httpMethod": "POST",
            "responseMode": "responseNode",
            "options": {}
        },
        "id": "a0000001-0001-4000-8000-000000000001",
        "name": "Webhook - Tally Intake",
        "type": "n8n-nodes-base.webhook",
        "typeVersion": 2,
        "position": [0, 0],
        "webhookId": "tally-intake"
    },
    {
        "parameters": {
            "mode": "runOnceForAllItems",
            "jsCode": normalize_tally_js
        },
        "id": "a0000001-0002-4000-8000-000000000002",
        "name": "Code - Normalize Tally Payload",
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [300, 0]
    },
    {
        "parameters": {
            "tableId": "leads",
            "options": {}
        },
        "id": "a0000001-0003-4000-8000-000000000003",
        "name": "Supabase - Insert Lead",
        "type": "n8n-nodes-base.supabase",
        "typeVersion": 1,
        "position": [580, 0],
        "credentials": SUPA_CRED,
        "onError": "continueRegularOutput"
    },
    {
        "parameters": {
            "options": {}
        },
        "id": "a0000001-0004-4000-8000-000000000004",
        "name": "Respond to Webhook",
        "type": "n8n-nodes-base.respondToWebhook",
        "typeVersion": 1,
        "position": [840, 0]
    },

    # ===== Branch B: Telegram Trigger =====
    {
        "parameters": {
            "updates": ["message", "callback_query"]
        },
        "id": "b0000001-0001-4000-8000-000000000001",
        "name": "Telegram Trigger",
        "type": "n8n-nodes-base.telegramTrigger",
        "typeVersion": 1,
        "position": [0, 440],
        "webhookId": "telegram-trigger",
        "credentials": TGRAM_CRED
    },
    {
        "parameters": {
            "rules": {
                "values": [
                    {
                        "conditions": {
                            "conditions": [
                                {
                                    "leftValue": "={{ $json.message?.text || '' }}",
                                    "rightValue": "/start ",
                                    "operator": {
                                        "type": "string",
                                        "operation": "startsWith"
                                    }
                                }
                            ],
                            "combinator": "and"
                        },
                        "renameOutput": True,
                        "outputKey": "Start Command"
                    },
                    {
                        "conditions": {
                            "conditions": [
                                {
                                    "leftValue": "={{ $json.callback_query?.id || '' }}",
                                    "rightValue": "",
                                    "operator": {
                                        "type": "string",
                                        "operation": "isNotEmpty"
                                    }
                                }
                            ],
                            "combinator": "and"
                        },
                        "renameOutput": True,
                        "outputKey": "Callback Query"
                    }
                ]
            },
            "options": {
                "fallbackOutput": "extra"
            }
        },
        "id": "b0000001-0002-4000-8000-000000000002",
        "name": "Switch - Route Update",
        "type": "n8n-nodes-base.switch",
        "typeVersion": 3,
        "position": [300, 440]
    },

    # ── /start path ──
    {
        "parameters": {
            "mode": "runOnceForAllItems",
            "jsCode": parse_start_js
        },
        "id": "b0000001-0003-4000-8000-000000000003",
        "name": "Code - Parse Start Command",
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [560, 320]
    },
    {
        "parameters": {
            "mode": "runOnceForAllItems",
            "jsCode": lookup_link_lead_js
        },
        "id": "b0000001-0004-4000-8000-000000000004",
        "name": "Code - Lookup and Link Lead",
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [820, 320]
    },
    {
        "parameters": {
            "conditions": {
                "options": {
                    "caseSensitive": True,
                    "leftValue": "",
                    "typeValidation": "strict"
                },
                "conditions": [
                    {
                        "id": "cond-found",
                        "leftValue": "={{ $json.found }}",
                        "rightValue": True,
                        "operator": {
                            "type": "boolean",
                            "operation": "true"
                        }
                    }
                ],
                "combinator": "and"
            }
        },
        "id": "b0000001-0005-4000-8000-000000000005",
        "name": "IF - Lead Linked",
        "type": "n8n-nodes-base.if",
        "typeVersion": 2,
        "position": [1080, 320]
    },
    {
        "parameters": {
            "chatId": "={{ $json.chat_id }}",
            "text": "={{ $json.greeting }}",
            "additionalFields": {
                "parseMode": "Markdown"
            }
        },
        "id": "b0000001-0006-4000-8000-000000000006",
        "name": "Telegram - Send Greeting",
        "type": "n8n-nodes-base.telegram",
        "typeVersion": 1,
        "position": [1340, 220],
        "credentials": TGRAM_CRED
    },
    {
        "parameters": {
            "mode": "runOnceForAllItems",
            "jsCode": log_message_js
        },
        "id": "b0000001-0007-4000-8000-000000000007",
        "name": "Code - Log Assistant Message",
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [1600, 220]
    },
    {
        "parameters": {
            "chatId": "={{ $json.chat_id }}",
            "text": "Sorry, I couldn't find your submission. Please fill out the inquiry form first, then come back and tap Start!\n\nIf you already submitted, please wait a moment and try /start again.",
            "additionalFields": {}
        },
        "id": "b0000001-0008-4000-8000-000000000008",
        "name": "Telegram - Send Not Found",
        "type": "n8n-nodes-base.telegram",
        "typeVersion": 1,
        "position": [1340, 500],
        "credentials": TGRAM_CRED
    },

    # ── Placeholders ──
    {
        "parameters": {},
        "id": "b0000001-0009-4000-8000-000000000009",
        "name": "NoOp - Callback Query (Step 3)",
        "type": "n8n-nodes-base.noOp",
        "typeVersion": 1,
        "position": [560, 520]
    },
    {
        "parameters": {},
        "id": "b0000001-000a-4000-8000-00000000000a",
        "name": "NoOp - Other Messages (Step 2)",
        "type": "n8n-nodes-base.noOp",
        "typeVersion": 1,
        "position": [560, 660]
    },
]

# ── Connections ─────────────────────────────────────────────────
connections = {
    "Webhook - Tally Intake": {
        "main": [[{"node": "Code - Normalize Tally Payload", "type": "main", "index": 0}]]
    },
    "Code - Normalize Tally Payload": {
        "main": [[{"node": "Supabase - Insert Lead", "type": "main", "index": 0}]]
    },
    "Supabase - Insert Lead": {
        "main": [[{"node": "Respond to Webhook", "type": "main", "index": 0}]]
    },
    "Telegram Trigger": {
        "main": [[{"node": "Switch - Route Update", "type": "main", "index": 0}]]
    },
    "Switch - Route Update": {
        "main": [
            [{"node": "Code - Parse Start Command", "type": "main", "index": 0}],
            [{"node": "NoOp - Callback Query (Step 3)", "type": "main", "index": 0}],
            [{"node": "NoOp - Other Messages (Step 2)", "type": "main", "index": 0}],
        ]
    },
    "Code - Parse Start Command": {
        "main": [[{"node": "Code - Lookup and Link Lead", "type": "main", "index": 0}]]
    },
    "Code - Lookup and Link Lead": {
        "main": [[{"node": "IF - Lead Linked", "type": "main", "index": 0}]]
    },
    "IF - Lead Linked": {
        "main": [
            [{"node": "Telegram - Send Greeting", "type": "main", "index": 0}],
            [{"node": "Telegram - Send Not Found", "type": "main", "index": 0}],
        ]
    },
    "Telegram - Send Greeting": {
        "main": [[{"node": "Code - Log Assistant Message", "type": "main", "index": 0}]]
    },
}

# ── Assemble workflow ───────────────────────────────────────────
workflow = {
    "name": "01 - Intake and Telegram Start",
    "nodes": nodes,
    "connections": connections,
    "active": False,
    "settings": {
        "executionOrder": "v1"
    },
    "pinData": {},
    "tags": []
}

# ── Write ───────────────────────────────────────────────────────
out_dir = ROOT / "workflows"
out_dir.mkdir(parents=True, exist_ok=True)
out_path = out_dir / "01-intake-and-start.json"
out_path.write_text(json.dumps(workflow, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"OK  {out_path}")
