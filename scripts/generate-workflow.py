#!/usr/bin/env python3
"""
generate-workflow.py
Reads the Code-node JS files and assembles the n8n workflow JSON
using native Supabase, Wait, and Telegram nodes (compatible with n8n v2.x sandbox).
Run:  python scripts/generate-workflow.py
"""

import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CODE = ROOT / "scripts" / "code-nodes"

def read_js(name):
    return (CODE / name).read_text(encoding="utf-8")

# ── JavaScript sources ──────────────────────────────────────────
normalize_tally_js = read_js("normalize-tally.js")
parse_start_js     = read_js("parse-start.js")
build_greeting_js  = read_js("build-greeting.js")

# ── Credential placeholders (user replaces after import) ───────
SUPA_CRED  = {"supabaseApi": {"id": "CHANGE_ME", "name": "Supabase"}}
TGRAM_CRED = {"telegramApi": {"id": "CHANGE_ME", "name": "Telegram Bot"}}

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
        "position": [280, 0]
    },
    {
        "parameters": {
            "tableId": "leads",
            "fieldsUi": {
                "fieldValues": [
                    {"fieldId": "source_submission_id", "fieldValue": "={{ $json.source_submission_id }}"},
                    {"fieldId": "full_name", "fieldValue": "={{ $json.full_name }}"},
                    {"fieldId": "contact_handle", "fieldValue": "={{ $json.contact_handle }}"},
                    {"fieldId": "service_requested", "fieldValue": "={{ $json.service_requested }}"},
                    {"fieldId": "client_slug", "fieldValue": "={{ $json.client_slug }}"}
                ]
            }
        },
        "id": "a0000001-0003-4000-8000-000000000003",
        "name": "Supabase - Insert Lead",
        "type": "n8n-nodes-base.supabase",
        "typeVersion": 1,
        "position": [560, 0],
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
        "position": [820, 0]
    },

    # ===== Branch B: Telegram Trigger =====
    {
        "parameters": {
            "updates": ["message", "callback_query"],
            "additionalFields": {}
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
                            "combinator": "and",
                            "options": {
                                "caseSensitive": True,
                                "leftValue": "",
                                "typeValidation": "strict",
                                "version": 1
                            }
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
                                        "operation": "notEmpty",
                                        "singleValue": True
                                    }
                                }
                            ],
                            "combinator": "and",
                            "options": {
                                "caseSensitive": True,
                                "leftValue": "",
                                "typeValidation": "strict",
                                "version": 1
                            }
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
        "position": [280, 440]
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
        "position": [540, 280]
    },
    {
        "parameters": {
            "operation": "get",
            "tableId": "leads",
            "filters": {
                "conditions": [
                    {
                        "keyName": "source_submission_id",
                        "keyValue": "={{ $('Code - Parse Start Command').first().json.lookup_key }}"
                    }
                ]
            }
        },
        "id": "b0000001-0004-4000-8000-000000000004",
        "name": "Supabase - Get Lead",
        "type": "n8n-nodes-base.supabase",
        "typeVersion": 1,
        "alwaysOutputData": True,
        "position": [780, 280],
        "credentials": SUPA_CRED
    },
    {
        "parameters": {
            "conditions": {
                "options": {
                    "caseSensitive": True,
                    "leftValue": "",
                    "typeValidation": "strict",
                    "version": 1
                },
                "conditions": [
                    {
                        "id": "cond-lead-id",
                        "leftValue": "={{ Boolean($json.id) }}",
                        "rightValue": True,
                        "operator": {
                            "type": "boolean",
                            "operation": "true"
                        }
                    }
                ],
                "combinator": "and"
            },
            "options": {}
        },
        "id": "b0000001-0005-4000-8000-000000000005",
        "name": "IF - Lead Found",
        "type": "n8n-nodes-base.if",
        "typeVersion": 2,
        "position": [1020, 280]
    },
    {
        "parameters": {
            "resume": "timeInterval",
            "amount": 3,
            "unit": "seconds"
        },
        "id": "b0000001-000b-4000-8000-00000000000b",
        "name": "Wait - 3s Before Retry",
        "type": "n8n-nodes-base.wait",
        "typeVersion": 1,
        "position": [1020, 480],
        "webhookId": "wait-3s-retry"
    },
    {
        "parameters": {
            "operation": "get",
            "tableId": "leads",
            "filters": {
                "conditions": [
                    {
                        "keyName": "source_submission_id",
                        "keyValue": "={{ $('Code - Parse Start Command').first().json.lookup_key }}"
                    }
                ]
            }
        },
        "id": "b0000001-000c-4000-8000-00000000000c",
        "name": "Supabase - Get Lead Retry",
        "type": "n8n-nodes-base.supabase",
        "typeVersion": 1,
        "alwaysOutputData": True,
        "position": [1260, 480],
        "credentials": SUPA_CRED
    },
    {
        "parameters": {
            "conditions": {
                "options": {
                    "caseSensitive": True,
                    "leftValue": "",
                    "typeValidation": "strict",
                    "version": 1
                },
                "conditions": [
                    {
                        "id": "cond-lead-retry",
                        "leftValue": "={{ Boolean($json.id) }}",
                        "rightValue": True,
                        "operator": {
                            "type": "boolean",
                            "operation": "true"
                        }
                    }
                ],
                "combinator": "and"
            },
            "options": {}
        },
        "id": "b0000001-000d-4000-8000-00000000000d",
        "name": "IF - Lead Found Retry",
        "type": "n8n-nodes-base.if",
        "typeVersion": 2,
        "position": [1500, 480]
    },
    {
        "parameters": {
            "operation": "update",
            "tableId": "leads",
            "filterType": "manual",
            "matchType": "allFilters",
            "filters": {
                "conditions": [
                    {
                        "keyName": "id",
                        "condition": "eq",
                        "keyValue": "={{ $json.id }}"
                    }
                ]
            },
            "dataToSend": "defineBelow",
            "fieldsUi": {
                "fieldValues": [
                    {
                        "fieldId": "telegram_chat_id",
                        "fieldValue": "={{ $('Code - Parse Start Command').first().json.chat_id }}"
                    },
                    {
                        "fieldId": "status",
                        "fieldValue": "qualifying"
                    },
                    {
                        "fieldId": "last_interaction_at",
                        "fieldValue": "={{ new Date().toISOString() }}"
                    }
                ]
            }
        },
        "id": "b0000001-000e-4000-8000-00000000000e",
        "name": "Supabase - Update Lead",
        "type": "n8n-nodes-base.supabase",
        "typeVersion": 1,
        "position": [1740, 280],
        "credentials": SUPA_CRED
    },
    {
        "parameters": {
            "operation": "get",
            "tableId": "clients",
            "filters": {
                "conditions": [
                    {
                        "keyName": "slug",
                        "keyValue": "={{ $json.client_slug }}"
                    }
                ]
            }
        },
        "id": "b0000001-000f-4000-8000-00000000000f",
        "name": "Supabase - Get Client",
        "type": "n8n-nodes-base.supabase",
        "typeVersion": 1,
        "alwaysOutputData": True,
        "position": [1980, 280],
        "credentials": SUPA_CRED
    },
    {
        "parameters": {
            "mode": "runOnceForAllItems",
            "jsCode": build_greeting_js
        },
        "id": "b0000001-0010-4000-8000-000000000010",
        "name": "Code - Build Greeting",
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [2220, 280]
    },
    {
        "parameters": {
            "chatId": "={{ $json.chat_id }}",
            "text": "={{ $json.greeting }}",
            "additionalFields": {}
        },
        "id": "b0000001-0006-4000-8000-000000000006",
        "name": "Telegram - Send Greeting",
        "type": "n8n-nodes-base.telegram",
        "typeVersion": 1,
        "position": [2460, 280],
        "credentials": TGRAM_CRED
    },
    {
        "parameters": {
            "operation": "create",
            "tableId": "messages",
            "dataToSend": "defineBelow",
            "fieldsUi": {
                "fieldValues": [
                    {
                        "fieldId": "lead_id",
                        "fieldValue": "={{ $('Code - Build Greeting').first().json.lead_id }}"
                    },
                    {
                        "fieldId": "role",
                        "fieldValue": "assistant"
                    },
                    {
                        "fieldId": "content",
                        "fieldValue": "={{ $('Code - Build Greeting').first().json.greeting }}"
                    }
                ]
            }
        },
        "id": "b0000001-0007-4000-8000-000000000007",
        "name": "Supabase - Insert Message",
        "type": "n8n-nodes-base.supabase",
        "typeVersion": 1,
        "position": [2700, 280],
        "credentials": SUPA_CRED
    },
    {
        "parameters": {
            "chatId": "={{ $('Code - Parse Start Command').first().json.chat_id }}",
            "text": "Sorry, I couldn't find your submission. Please fill out the inquiry form first, then come back and tap Start!\n\nIf you already submitted, please wait a moment and try /start again.",
            "additionalFields": {}
        },
        "id": "b0000001-0008-4000-8000-000000000008",
        "name": "Telegram - Send Not Found",
        "type": "n8n-nodes-base.telegram",
        "typeVersion": 1,
        "position": [1740, 520],
        "credentials": TGRAM_CRED
    },

    # ── Placeholders ──
    {
        "parameters": {},
        "id": "b0000001-0009-4000-8000-000000000009",
        "name": "NoOp - Callback Query (Step 3)",
        "type": "n8n-nodes-base.noOp",
        "typeVersion": 1,
        "position": [540, 520]
    },
    {
        "parameters": {},
        "id": "b0000001-000a-4000-8000-00000000000a",
        "name": "NoOp - Other Messages (Step 2)",
        "type": "n8n-nodes-base.noOp",
        "typeVersion": 1,
        "position": [540, 680]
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
        "main": [[{"node": "Supabase - Get Lead", "type": "main", "index": 0}]]
    },
    "Supabase - Get Lead": {
        "main": [[{"node": "IF - Lead Found", "type": "main", "index": 0}]]
    },
    "IF - Lead Found": {
        "main": [
            [{"node": "Supabase - Update Lead", "type": "main", "index": 0}],
            [{"node": "Wait - 3s Before Retry", "type": "main", "index": 0}],
        ]
    },
    "Wait - 3s Before Retry": {
        "main": [[{"node": "Supabase - Get Lead Retry", "type": "main", "index": 0}]]
    },
    "Supabase - Get Lead Retry": {
        "main": [[{"node": "IF - Lead Found Retry", "type": "main", "index": 0}]]
    },
    "IF - Lead Found Retry": {
        "main": [
            [{"node": "Supabase - Update Lead", "type": "main", "index": 0}],
            [{"node": "Telegram - Send Not Found", "type": "main", "index": 0}],
        ]
    },
    "Supabase - Update Lead": {
        "main": [[{"node": "Supabase - Get Client", "type": "main", "index": 0}]]
    },
    "Supabase - Get Client": {
        "main": [[{"node": "Code - Build Greeting", "type": "main", "index": 0}]]
    },
    "Code - Build Greeting": {
        "main": [[{"node": "Telegram - Send Greeting", "type": "main", "index": 0}]]
    },
    "Telegram - Send Greeting": {
        "main": [[{"node": "Supabase - Insert Message", "type": "main", "index": 0}]]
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

out_path = ROOT / "workflows" / "01-intake-and-start.json"
out_path.write_text(json.dumps(workflow, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"OK  {out_path}")
