import asyncio
import os
from telethon import TelegramClient, errors

# --- DATOS FIJOS DEL USUARIO ---
API_ID = 36145372
API_HASH = "6ad4c372ef79e1a5d3559d2c46895e69"
PHONE_NUMBER = "+34695485842"

# Variables de entorno (configúralas en Railway)
SOURCE_CHAT_ID = os.getenv("SOURCE_CHAT_ID")      # Ej: -1001234567890
DESTINATION_CHAT_ID = os.getenv("DESTINATION_CHAT_ID")  # Ej: -1009876543210
KEYWORDS = os.getenv("KEYWORDS", "")             # Ej: buy,sell,pips

class TelegramForwarder:
    def __init__(self, api_id, api_hash, phone_number):
        self.client = TelegramClient('session_' + phone_number, api_id, api_hash)

    async def ensure_authorized(self):
        await self.client.connect()
        if not await self.client.is_user_authorized():
            await self.client.send_code_request(PHONE_NUMBER)
            # Railway no permite input, así que debes generar la sesión localmente la primera vez
            raise Exception("Primera ejecución: genera session localmente con TelegramForwarder.py y sube el archivo .session a Railway")

    async def forward_messages(self, source_chat_id, dest_chat_id, keywords):
        await self.ensure_authorized()
        last_message = await self.client.get_messages(source_chat_id, limit=1)
        last_id = last_message[0].id if last_message else 0
        print("Bot iniciado y reenviando mensajes 24/7...")
        while True:
            new_messages = await self.client.get_messages(
                source_chat_id,
                min_id=last_id,
                limit=None
            )
            for msg in reversed(new_messages):
                if keywords:
                    if msg.text and any(k.strip().lower() in msg.text.lower() for k in keywords.split(",")):
                        await self.client.send_message(dest_chat_id, msg.text)
                        print(f"Mensaje reenviado: {msg.text}")
                else:
                    await self.client.send_message(dest_chat_id, msg.text)
                    print(f"Mensaje reenviado: {msg.text}")
                last_id = max(last_id, msg.id)
            await asyncio.sleep(5)

async def main():
    if not SOURCE_CHAT_ID or not DESTINATION_CHAT_ID:
        raise Exception("Configura SOURCE_CHAT_ID y DESTINATION_CHAT_ID como variables de entorno en Railway")

    forwarder = TelegramForwarder(API_ID, API_HASH, PHONE_NUMBER)
    await forwarder.forward_messages(int(SOURCE_CHAT_ID), int(DESTINATION_CHAT_ID), KEYWORDS)

if __name__ == "__main__":
    asyncio.run(main())
