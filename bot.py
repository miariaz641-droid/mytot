import os
import asyncio
from telethon import TelegramClient, events
from telethon.sessions import StringSession
from telethon.tl.functions.messages import SetTypingRequest
from telethon.tl.types import SendMessageTypingAction
from groq import Groq

# --- Render Environment থেকে নেওয়া ---
API_ID = int(os.environ.get("API_ID", "0"))
API_HASH = os.environ.get("API_HASH", "")
SESSION = os.environ.get("SESSION", "")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")

client = TelegramClient(StringSession(SESSION), API_ID, API_HASH)
groq_client = Groq(api_key=GROQ_API_KEY)

# --- AI রিপ্লাই বানানো ---
async def get_ai_reply(user_text):
    try:
        completion = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "Tumi ekjon helpful assistant. User jemon vabe kotha bole, temon vabe (Bangla / English mix) sundor kore reply diba. Choto kore, manuser moto reply diba."},
                {"role": "user", "content": user_text}
            ],
            temperature=0.7,
            max_tokens=500
        )
        return completion.choices[0].message.content
    except Exception as e:
        print("Groq Error:", e)
        return "Sorry, ektu problem hoiche. Abar bolen."

@client.on(events.NewMessage(incoming=True))
async def handler(event):
    # নিজের মেসেজে রিপ্লাই দিবে না
    if event.out:
        return

    user_text = event.raw_text
    if not user_text:
        return

    text_low = user_text.lower()
    print(f"Msg from {event.sender_id}: {user_text}")

    # --- 1. Riaz কে চাইলে স্পেশাল রিপ্লাই ---
    if "riaz" in text_low and ("koi" in text_low or "kache" in text_low or "dao" in text_low or "de" in text_low or "kothay" in text_low or "kothai" in text_low or "ache" in text_low):
        try:
            await client(SetTypingRequest(event.chat_id, SendMessageTypingAction()))
            await asyncio.sleep(2)
            await event.reply("Ok sir, oke janiye diyechi. Uni ektu busy ache, ektu pore apnake reply dibe.")
        except Exception as e:
            print("Riaz reply error:", e)
        return

    # --- 2. নরমাল রিপ্লাই: Typing দেখাবে + 2-3 সেকেন্ড Wait ---
    try:
        # Typing... দেখাবে
        await client(SetTypingRequest(event.chat_id, SendMessageTypingAction()))
        await asyncio.sleep(2.5)

        # AI দিয়ে রিপ্লাই বানাও
        reply_text = await get_ai_reply(user_text)

        # রিপ্লাই পাঠানোর আগে আবার একটু Typing
        await client(SetTypingRequest(event.chat_id, SendMessageTypingAction()))
        await asyncio.sleep(1)

        await event.reply(reply_text)

    except Exception as e:
        print("Handler Error:", e)

print("Bot Starting...")
client.start()
print("Bot Started Successfully!")
client.run_until_disconnected()
