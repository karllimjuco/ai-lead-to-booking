// Code Node: Build personalized greeting from lead + client rows
// Pure JS (no process.env or fetch needed – works in n8n's JS sandbox).
const startData = $('Code - Parse Start Command').first().json;
const lead = $('Supabase - Update Lead').first().json;
const client = $input.first().json || {};

const firstName = startData.first_name || '';
const leadName = lead.full_name || firstName || 'there';
const businessName = client.business_name || 'our team';

const svcLine = lead.service_requested
  ? 'You mentioned you need help with ' + lead.service_requested + '.'
  : 'Let us know how we can help you.';

const greeting =
  '\ud83d\udc4b Hi ' + leadName + '!\n\n' +
  'Thanks for reaching out to ' + businessName + '!\n' +
  svcLine + '\n\n' +
  "I'll ask you a few quick questions so we can get you the right help. Ready to get started?";

return [{
  json: {
    chat_id: startData.chat_id,
    lead_id: lead.id,
    greeting: greeting
  }
}];
