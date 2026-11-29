#!/usr/bin/env bash
# fake-tally-post.sh – Fire a mock Tally webhook at the n8n Intake endpoint
# Usage:  bash scripts/fake-tally-post.sh [BASE_URL]
#   e.g.  bash scripts/fake-tally-post.sh https://abc-123.trycloudflare.com
#   Default: http://localhost:5678
set -euo pipefail

BASE_URL="${1:-http://localhost:5678}"
SID="test-$(date +%s)-$RANDOM"

echo "POST -> $BASE_URL/webhook/tally-intake"
echo "Submission ID: $SID"
echo ""

HTTP_CODE=$(curl -s -o /tmp/tally-response.txt -w "%{http_code}" \
  -X POST "$BASE_URL/webhook/tally-intake" \
  -H "Content-Type: application/json" \
  -d "{
    \"eventId\": \"evt-$SID\",
    \"eventType\": \"FORM_RESPONSE\",
    \"createdAt\": \"$(date -u +%Y-%m-%dT%H:%M:%SZ)\",
    \"data\": {
      \"responseId\": \"$SID\",
      \"submissionId\": \"$SID\",
      \"formId\": \"test-form\",
      \"formName\": \"Roofing Inquiry\",
      \"createdAt\": \"$(date -u +%Y-%m-%dT%H:%M:%SZ)\",
      \"fields\": [
        {\"key\":\"q_name\",   \"label\":\"Full Name\",       \"type\":\"INPUT_TEXT\",        \"value\":\"Jane Doe\"},
        {\"key\":\"q_email\",  \"label\":\"Email\",           \"type\":\"INPUT_EMAIL\",       \"value\":\"jane@example.com\"},
        {\"key\":\"q_phone\",  \"label\":\"Phone\",           \"type\":\"INPUT_PHONE_NUMBER\",\"value\":\"+15551234567\"},
        {\"key\":\"q_service\",\"label\":\"Service Needed\",  \"type\":\"DROPDOWN\",          \"value\":\"Roof Repair\"}
      ]
    }
  }")

echo "HTTP $HTTP_CODE"
cat /tmp/tally-response.txt 2>/dev/null
echo ""
echo ""
echo "=== NEXT STEP ==="
echo "Open in browser (replace YOUR_BOT with your bot username):"
echo "  https://t.me/YOUR_BOT?start=$SID"
