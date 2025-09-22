#!/usr/bin/env python3
# get_channel_id.py
# Утилита для получения ID каналов Telegram

import asyncio
import sys
from pyrogram import Client
from pyrogram.errors import PeerIdInvalid
from config import TELEGRAM_API_ID, TELEGRAM_API_HASH, TELEGRAM_PHONE, validate_config

class ChannelIDGetter:
    def __init__(self):
        self.client = Client(
            name='channel_id_getter',
            api_id=TELEGRAM_API_ID,
            api_hash=TELEGRAM_API_HASH,
            phone_number=TELEGRAM_PHONE
        )

    async def get_channel_id_by_username(self, username: str):
        """Получает ID канала по username"""
        try:
            # Убираем @ если есть
            if username.startswith('@'):
                username = username[1:]
            
            chat = await self.client.get_chat(username)
            
            print(f"✅ Канал найден:")
            print(f"   Название: {chat.title}")
            print(f"   Username: @{chat.username}")
            print(f"   ID: {chat.id}")
            print(f"   Тип: {chat.type}")
            
            return chat.id
            
        except PeerIdInvalid:
            print(f"❌ Канал @{username} не найден")
            return None
        except Exception as e:
            print(f"❌ Ошибка при поиске канала @{username}: {e}")
            return None

    async def get_channel_id_by_link(self, link: str):
        """Получает ID канала по ссылке"""
        try:
            # Извлекаем username из ссылки
            if 't.me/' in link:
                username = link.split('t.me/')[-1].split('/')[0]
                if username.startswith('c/'):
                    # Это прямая ссылка с ID
                    channel_id = int(username.split('c/')[1])
                    print(f"✅ ID канала из ссылки: {channel_id}")
                    return channel_id
                else:
                    # Это username
                    return await self.get_channel_id_by_username(username)
            else:
                print("❌ Неверный формат ссылки")
                return None
                
        except Exception as e:
            print(f"❌ Ошибка при обработке ссылки: {e}")
            return None

    async def list_my_chats(self):
        """Показывает список доступных чатов"""
        try:
            print("📋 Ваши чаты и каналы:")
            print("=" * 50)
            
            async for dialog in self.client.get_dialogs():
                if dialog.chat.type in ['channel', 'supergroup']:
                    print(f"📢 {dialog.chat.title}")
                    print(f"   ID: {dialog.chat.id}")
                    print(f"   Username: @{dialog.chat.username}" if dialog.chat.username else "   Username: не установлен")
                    print(f"   Тип: {dialog.chat.type}")
                    print("-" * 30)
                    
        except Exception as e:
            print(f"❌ Ошибка при получении списка чатов: {e}")

def print_help():
    """Выводит справку"""
    print("🆔 Channel ID Getter - Получение ID каналов Telegram")
    print("=" * 60)
    print()
    print("Использование:")
    print("  python get_channel_id.py <username_or_link>")
    print("  python get_channel_id.py --list")
    print()
    print("Примеры:")
    print("  python get_channel_id.py @channel_name")
    print("  python get_channel_id.py https://t.me/channel_name")
    print("  python get_channel_id.py https://t.me/c/1234567890/1")
    print("  python get_channel_id.py --list")
    print()
    print("Способы получения ID:")
    print("  1. По username: @channel_name")
    print("  2. По ссылке: https://t.me/channel_name")
    print("  3. По прямой ссылке: https://t.me/c/1234567890/1")
    print("  4. Список ваших чатов: --list")

async def main():
    """Главная функция"""
    if len(sys.argv) < 2:
        print_help()
        return
    
    try:
        # Проверяем конфигурацию
        validate_config()
        print("✅ Конфигурация валидна")
        
        getter = ChannelIDGetter()
        await getter.client.start()
        
        if sys.argv[1] == '--list':
            # Показываем список чатов
            await getter.list_my_chats()
        else:
            # Получаем ID канала
            input_str = sys.argv[1]
            
            if input_str.startswith('http'):
                # Это ссылка
                channel_id = await getter.get_channel_id_by_link(input_str)
            else:
                # Это username
                channel_id = await getter.get_channel_id_by_username(input_str)
            
            if channel_id:
                print(f"\n🎯 Используйте этот ID: {channel_id}")
        
        await getter.client.stop()
        
    except ValueError as e:
        print(f"❌ Ошибка конфигурации: {e}")
        print("Проверьте файл .env и убедитесь, что все параметры заполнены")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    asyncio.run(main())
