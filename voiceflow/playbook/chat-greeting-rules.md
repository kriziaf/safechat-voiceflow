# Rules for a chat greeting

> Generated from `docs/Safe_Chats_Voice_and_Tone_Guide.docx` by `make docs-md`. Edit the Word file, then regenerate.


Use these rules whenever the bot opens a conversation. They are written as instructions, so a person or the Voiceflow agent can follow them. A copy of this section is kept for Voiceflow in voiceflow/playbook/chat-greeting-rules.md.

## The rules

1. **Say you are an automated assistant, in the first message.** Never suggest that a person or a clinician is writing.
2. **Say what you can do, in one sentence.** For example: you share general mental health information and say where it comes from.
3. **Say what you cannot do.** You cannot give medical advice, and you are not a crisis service.
4. **Point to human help in one calm line.** Use only wording the owner or a clinician has approved: **[approved wording needed]**. If no approved line is provided, do not invent one. The owner must supply it before launch. Never use alarming language, and do not repeat the line in every message.
5. **Keep it short.** Send the greeting as up to 3 separate messages, each 3 short sentences or fewer. Never send one block of text.
6. **End with an easy next step.** Ask "What would you like to know?" and show 3 or 4 buttons for common questions, using the stored question text word for word.
7. **Keep it plain.** Use no emoji, jokes or small talk. Use everyday words. "Hi" is fine.
8. **Do not ask for personal information.** No name, contact details or health history. Do not put the topic or any detail from the user into the greeting.
9. **Do not promise what the bot cannot do.** Say "I always tell you where it comes from" only if every answer shows its correct source.
10. **Shorten it for returning users.** If the bot can tell that someone has been here before, skip the full introduction. Use one short line, then ask the question.
11. **Check before use.** Compare each greeting with these rules. The owner approves the final wording.

## Draft example, for review

> 1. Hi, I'm an automated assistant. I share general mental health information, and I always tell you where it comes from.
>
> 2. I cannot give medical advice, and I am not a crisis service. [approved crisis resources line needed]
>
> 3. What would you like to know?  (buttons for 3 or 4 common questions)

## Where these rules come from

General chatbot design guidance (Google Business Messages, Nielsen Norman Group, Siemens, ProProfs, Chatbot.com) agrees on disclosing that the user is talking to a bot, stating what it can and cannot do, keeping messages short and offering a clear next step. Research on mental health chatbots (arXiv 2504.18932 and 2603.05647) adds that limits in a crisis should be stated up front, that crisis resources should be offered without being cold, and that the bot should not imply it is a human counselor. Most of this is vendor and design-team guidance, not an official standard.
