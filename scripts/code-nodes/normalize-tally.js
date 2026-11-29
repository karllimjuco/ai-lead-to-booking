// Code Node: Normalize Tally Payload
// Works with both Option A (Tally submission ID) and Option B (custom lookup_key field)
const body = $input.first().json.body || $input.first().json;
const data = body.data || body;
const fields = data.fields || [];

function findField(labels) {
  for (const label of labels) {
    const found = fields.find(f =>
      f.label && f.label.toLowerCase().includes(label.toLowerCase())
    );
    if (found && found.value != null) return String(found.value);
  }
  return null;
}

// Option A: Tally's own submission / response ID
let submissionId = data.responseId || data.submissionId || body.eventId || '';

// Option B: custom hidden field overrides if present
const customKey = findField(['lookup_key', 'lookup key', 'code']);
if (customKey) submissionId = customKey;

// Sanitize for Telegram deep link (a-zA-Z0-9 _ - only, max 64)
submissionId = String(submissionId).replace(/[^a-zA-Z0-9_-]/g, '').substring(0, 64);
if (!submissionId) throw new Error('No submission ID found in Tally payload');

return [{
  json: {
    source_submission_id: submissionId,
    full_name: findField(['name', 'full name']) || 'Unknown',
    contact_handle: findField(['email', 'phone', 'contact']) || '',
    service_requested: findField(['service', 'service needed']) || '',
    client_slug: 'demo-roofing'
  }
}];
