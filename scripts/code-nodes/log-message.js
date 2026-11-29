// Code Node: Log the assistant greeting into the messages table
const data = $('Code - Lookup and Link Lead').first().json;

const SU = process.env.SUPABASE_URL;
const SK = process.env.SUPABASE_SERVICE_ROLE_KEY;

await fetch(SU + '/rest/v1/messages', {
  method: 'POST',
  headers: {
    'apikey': SK,
    'Authorization': 'Bearer ' + SK,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    lead_id: data.lead_id,
    role: 'assistant',
    content: data.greeting
  })
});

return $input.all();
