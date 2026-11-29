// Code Node: Parse /start deep-link command
const text = $input.first().json.message.text || '';
const chatId = $input.first().json.message.chat.id;
const firstName = ($input.first().json.message.from || {}).first_name || '';

const lookupKey = text.replace('/start ', '').trim();
if (!lookupKey) throw new Error('No lookup key in /start command');

return [{
  json: {
    lookup_key: lookupKey,
    chat_id: chatId,
    first_name: firstName
  }
}];
