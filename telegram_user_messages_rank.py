import asyncio
from telethon import TelegramClient
from collections import defaultdict
import csv
from dotenv import load_dotenv
import os
from telethon.tl.types import User

# ------------------------
# CARICAMENTO VARIABILI .ENV
# ------------------------
load_dotenv()

API_ID = int(os.getenv("api_id", "1234"))
API_HASH = os.getenv("api_hash", "XXXX")

# 📌 Chat: username, link or ID
CHAT_ID = os.getenv("chat_id", "XXXX")

async def main():
    client = TelegramClient("sessione_messaggi", API_ID, API_HASH)

    user_message_count = defaultdict(int)
    user_cache = {}

    await client.start()

    # 🔎 Recupero info gruppo
    entity = await client.get_entity(CHAT_ID)
    nome_gruppo = entity.title

    print(f"📌 Gruppo: {nome_gruppo}")
    print("📥 Scansione messaggi in corso...")

    # 📥 Scansione messaggi
    async for message in client.iter_messages(entity):
        if not message.sender_id:
            continue  # messaggi di sistema

        user_message_count[message.sender_id] += 1

        if message.sender_id not in user_cache:
            sender = await message.get_sender()
            if isinstance(sender, User):
                user_cache[message.sender_id] = {
                    "username": sender.username,
                    "first_name": sender.first_name,
                    "last_name": sender.last_name
                }

    await client.disconnect()

    # 📊 Ordinamento
    sorted_users = sorted(
        user_message_count.items(),
        key=lambda x: x[1],
        reverse=True
    )

    print("\n📊 Messaggi per utente:\n")

    for user_id, count in sorted_users:
        user = user_cache.get(user_id, {})
        name = (
            user.get("username")
            or f"{user.get('first_name', '')} {user.get('last_name', '')}".strip()
            or f"ID:{user_id}"
        )
        print(f"{name:30} → {count}")

    print(f"\n✅ Utenti totali: {len(sorted_users)}")
    print(f"✅ Messaggi totali: {sum(user_message_count.values())}")

    # 📝 Scrittura CSV
    safe_group_name = nome_gruppo.replace(" ", "_").replace("/", "_")
    csv_name = f"messaggi_per_utente_{safe_group_name}.csv"

    with open(csv_name, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["user_id", "username", "nome", "messaggi"])

        for user_id, count in sorted_users:
            user = user_cache.get(user_id, {})
            nome = f"{user.get('first_name', '')} {user.get('last_name', '')}".strip()
            writer.writerow([
                user_id,
                user.get("username"),
                nome,
                count
            ])

    print(f"📁 File CSV creato: {csv_name}")

# ▶️ Avvio async
asyncio.run(main())
