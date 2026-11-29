// Code Node: Lookup lead, link Telegram chat, get client, build greeting
// Uses Supabase REST API directly for reliable lookup with retry.
const lookupKey = $input.first().json.lookup_key;
const chatId   = $input.first().json.chat_id;
const firstName = $input.first().json.first_name;

const SU = process.env.SUPABASE_URL;
const SK = process.env.SUPABASE_SERVICE_ROLE_KEY;
if (!SU || !SK) {
  throw new Error('Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in .env');
}

const headers = {
  'apikey': SK,
  'Authorization': 'Bearer ' + SK,
  'Content-Type': 'application/json',
  'Prefer': 'return=representation'
};

async function lookupLead() {
  const url = SU + '/rest/v1/leads?source_submission_id=eq.' +
    encodeURIComponent(lookupKey) + '&select=*';
  const res = await fetch(url, { headers });
  if (!res.ok) throw new Error('Supabase lookup error: ' + res.status);
  return res.json();
}

let leads = await lookupLead();
if (!leads || leads.length === 0) {
  // Retry once after 3 s – webhook may arrive before the DB write settles
  await new Promise(r => setTimeout(r, 3000));
  leads = await lookupLead();
}

if (!leads || leads.length === 0) {
  return [{ json: { found: false, chat_id: chatId, first_name: firstName } }];
}

const lead = leads[0];

// Update lead: link Telegram chat, begin qualifying
await fetch(SU + '/rest/v1/leads?id=eq.' + lead.id, {
  method: 'PATCH',
  headers,
  body: JSON.stringify({
    telegram_chat_id: chatId,
    status: 'qualifying',
    last_interaction_at: new Date().toISOString()
  })
});

// Fetch client row for the greeting
const cRes = await fetch(
  SU + '/rest/v1/clients?slug=eq.' + encodeURIComponent(lead.client_slug) + '&select=*',
  { headers }
);
const client = (await cRes.json())[0] || {};

// Build greeting (hard-coded template; LLM replaces this in Step 2)
const svcLine = lead.service_requested
  ? 'You mentioned you need help with *' + lead.service_requested + '*.'
  : 'Let us know how we can help you.';

const greeting =
  '\ud83d\udc4b Hi ' + (lead.full_name || firstName || 'there') + '!\n\n' +
  'Thanks for reaching out to *' + (client.business_name || 'us') + '*!\n' +
  svcLine + '\n\n' +
  'I\'ll ask you a few quick questions so we can get you the right help. Ready to get started?';

return [{
  json: {
    found: true,
    chat_id: chatId,
    lead_id: lead.id,
    lead_name: lead.full_name,
    client_slug: lead.client_slug,
    client_name: client.business_name,
    service_requested: lead.service_requested,
    greeting: greeting
  }
}];
