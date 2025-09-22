from config import TELEGRAM_API_ID as API_ID, TELEGRAM_API_HASH as API_HASH
from typing import List, AsyncGenerator, Optional
from pyrogram.types import Message
from pyrogram import Client, idle
from pyrogram.handlers import MessageHandler
import asyncio

async def reversed_messages(messages: AsyncGenerator):
    reverse_message = [message async for message in messages]
    return reverse_message[::-1]

async def clone_content(donor_channel_id: int, my_channel_id: int):
    client = Client(name='my_session', api_id=API_ID, api_hash=API_HASH, sleep_threshold=120, workers=2 )
    await client.start()

    messages: AsyncGenerator[Message, None] = client.get_chat_history(chat_id=donor_channel_id,
        limit=500)

    reversed_message: List[Message] = await reversed_messages(messages=messages)

    for message in reversed_message:
        if message.video:
            video = await message.download(in_memory=True)
            await client.send_video(chat_id=my_channel_id, video=video, caption=message.caption.html)
        elif message.photo:
            photo = await message.download()
            await client.send_photo(chat_id=my_channel_id, photo=photo, caption=message.caption.html)


if __name__ == '__main__':
    asyncio.run(clone_content(donor_channel_id=-1002203538847, my_channel_id=-1002926694940))