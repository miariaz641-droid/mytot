from telethon import TelegramClient, events
from telethon.sessions import StringSession
from openai import OpenAI
import asyncio, os

API_ID = int(os.environ.get("API_ID"))
API_HASH = os.environ.get("API_HASH")
SESSION = os.environ.get("SESSION")
GROQ_KEY = os.environ.get("GROQ_KEY")

client_ai = OpenAI(base_url="https://api.groq.com/openai/v1", api_key=GROQ_KEY)
MODELS = ["openai/gpt-oss-20b", "moonshotai/kimi-k2-instruct", "openai/gpt-oss-120b"]

def ai_reply(prompt):
    for m in MODELS:
        try:
            res = client_ai.chat.completions.create(model=m, messages=[{"role": "user", "content": prompt}], max_tokens=500, temperature=0.7)
            text = res.choices[0].message.content
            if text and text.strip(): return text.strip()
        except: continue
    return "আসসালামু আলাইকুম স্যার, বলেন স্যার কেমন সাহায্য করতে পারি?"

client = TelegramClient(StringSession(SESSION), API_ID, API_HASH)
greeted = set(); history = {}; paused = set()

@client.on(events.NewMessage(outgoing=True))
async def control(event):
    if event.is_private:
        chat_id = event.chat_id
        text = (event.text or "").strip().lower()
        if text == "/ai off":
            try: await event.delete()
            except: pass
            paused.add(chat_id)
            await client.send_message("me", f"✅ AI OFF - {chat_id}")
        elif text == "/ai on":
            try: await event.delete()
            except: pass
            paused.discard(chat_id)
            await client.send_message("me", f"✅ AI ON - {chat_id}")

@client.on(events.NewMessage(incoming=True))
async def handler(event):
    if event.is_private and not event.out:
        try:
            user_id = event.sender_id; chat_id = event.chat_id
            if chat_id in paused: return
            is_first = user_id not in greeted; greeted.add(user_id)
            if event.voice:
                await client.send_message(chat_id, "দুঃখিত স্যার, ভয়েসটা শুনতে পাচ্ছি না। একটু লিখে পাঠাবেন স্যার?")
                return
            user_msg = event.text
            if user_id not in history: history[user_id] = []
            history[user_id].append(f"কাস্টমার: {user_msg}")
            chat_history = "\n".join(history[user_id][-8:])
            first_instruction = "এটা প্রথম মেসেজ। শুরুতে শুধু একবার বলবা: আসসালামু আলাইকুম স্যার, আমি DEV RIAZ এর AI Assistant।" if is_first else "এটা পরের মেসেজ। আর সালাম / পরিচয় দিবা না।"
            prompt = f"""তুমি DEV RIAZ এর AI Assistant। কোনো মুখস্ত উত্তর দিবা না। কাস্টমার কি বলছে বুঝে Analyze করে নিজের মতো করে উত্তর দিবা। উত্তর ছোট রাখবা, বাংলায় দিবা, স্যার বলে সম্বোধন করবা।
{first_instruction}
Chat History:
{chat_history}
কাস্টমারের শেষ মেসেজ: {user_msg}
এখন উত্তর দাও:"""
            reply = ai_reply(prompt)
            history[user_id].append(f"AI: {reply}")
            await client.send_message(chat_id, reply)
        except Exception as e:
            print("Handler Error:", e)

print("Userbot is running...")
client.start()
client.run_until_disconnected()
