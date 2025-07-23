import os
import asyncio
from telethon.sync import TelegramClient
from config import api_id, api_hash, phone_number, channel_username

DOWNLOAD_FOLDER = 'downloads'
ID_TRACKER_FILE = 'downloaded_ids.txt'

os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

client = TelegramClient('session_name', api_id, api_hash)

# Load already downloaded message IDs
def load_downloaded_ids():
    if not os.path.exists(ID_TRACKER_FILE):
        return set()
    with open(ID_TRACKER_FILE, 'r') as f:
        return set(int(line.strip()) for line in f if line.strip().isdigit())

# Save a new message ID to tracker file
def save_downloaded_id(message_id):
    with open(ID_TRACKER_FILE, 'a') as f:
        f.write(f"{message_id}\n")

async def main():
    await client.start(phone=phone_number)
    print("✅ Logged in successfully!")

    try:
        entity = await client.get_entity(channel_username)
    except Exception as e:
        print(f"❌ Failed to get entity '{channel_username}': {e}")
        return

    downloaded_ids = load_downloaded_ids()
    print(f"📄 {len(downloaded_ids)} files already downloaded. Resuming...")

    count = 0
    async for message in client.iter_messages(entity, reverse=True):  # oldest to newest
        try:
            if not message.file or message.file.ext != '.pdf':
                continue

            if message.id in downloaded_ids:
                continue

            filename = message.file.name or f"{message.id}.pdf"
            save_path = os.path.join(DOWNLOAD_FOLDER, filename)

            if os.path.exists(save_path):
                print(f"⚠️ File exists, marking as downloaded: {filename}")
                save_downloaded_id(message.id)
                continue

            print(f"⬇️ Downloading: {filename}")
            await message.download_media(file=save_path)

            save_downloaded_id(message.id)
            count += 1
            await asyncio.sleep(1)  # Avoid Telegram flood limit

        except Exception as e:
            print(f"❌ Error at message ID {message.id}: {e}")
            continue

    print(f"✅ Downloaded {count} new PDF files.")

with client:
    client.loop.run_until_complete(main())
