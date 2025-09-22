#!/usr/bin/env python3
# channel_checker.py
# Утилита для проверки доступа к каналам Telegram

import asyncio
import sys
from pyrogram import Client
from pyrogram.errors import PeerIdInvalid, ChatAdminRequired, UserNotParticipant
from config import TELEGRAM_API_ID, TELEGRAM_API_HASH, TELEGRAM_PHONE, validate_config

class ChannelChecker:
    def __init__(self):
        self.client = Client(
            name='channel_checker',
            api_id=TELEGRAM_API_ID,
            api_hash=TELEGRAM_API_HASH,
            phone_number=TELEGRAM_PHONE
        )

    async def check_channel(self, channel_id: int):
        """Проверяет доступ к каналу и выводит информацию"""
        try:
            chat = await self.client.get_chat(channel_id)
            
            print(f"✅ Канал найден: {chat.title}")
            print(f"   ID: {chat.id}")
            print(f"   Тип: {chat.type}")
            print(f"   Username: @{chat.username}" if chat.username else "   Username: не установлен")
            print(f"   Участников: {chat.members_count}" if hasattr(chat, 'members_count') else "   Участников: неизвестно")
            
            # Проверяем права доступа
            try:
                me = await self.client.get_me()
                member = await self.client.get_chat_member(channel_id, me.id)
                print(f"   Ваш статус: {member.status}")
                
                if member.status in ['administrator', 'creator']:
                    print("   ✅ У вас есть права администратора")
                elif member.status == 'member':
                    print("   ✅ Вы участник канала")
                else:
                    print("   ⚠️ Ограниченный доступ")
                    
            except Exception as e:
                print(f"   ❌ Не удается проверить статус участника: {e}")
            
            return True
            
        except PeerIdInvalid:
            print(f"❌ Неверный ID канала: {channel_id}")
            print("   Проверьте правильность ID")
            return False
            
        except ChatAdminRequired:
            print(f"❌ Требуются права администратора для канала: {channel_id}")
            return False
            
        except UserNotParticipant:
            print(f"❌ Вы не участник канала: {channel_id}")
            print("   Вступите в канал или добавьте бота как администратора")
            return False
            
        except Exception as e:
            print(f"❌ Ошибка при проверке канала {channel_id}: {e}")
            return False

    async def check_channels(self, channel_ids: list):
        """Проверяет доступ к нескольким каналам"""
        await self.client.start()
        
        print("🔍 Проверка доступа к каналам...")
        print("=" * 50)
        
        for channel_id in channel_ids:
            print(f"\n📋 Проверка канала: {channel_id}")
            await self.check_channel(channel_id)
            print("-" * 30)
        
        await self.client.stop()

    async def get_channel_info(self, channel_id: int):
        """Получает подробную информацию о канале"""
        try:
            chat = await self.client.get_chat(channel_id)
            
            print(f"\n📊 Подробная информация о канале:")
            print(f"   Название: {chat.title}")
            print(f"   ID: {chat.id}")
            print(f"   Тип: {chat.type}")
            print(f"   Username: @{chat.username}" if chat.username else "   Username: не установлен")
            print(f"   Описание: {chat.description}" if chat.description else "   Описание: не установлено")
            
            if hasattr(chat, 'members_count'):
                print(f"   Участников: {chat.members_count}")
            
            if hasattr(chat, 'invite_link'):
                print(f"   Ссылка-приглашение: {chat.invite_link}")
            
            return chat
            
        except Exception as e:
            print(f"❌ Ошибка при получении информации: {e}")
            return None

def print_help():
    """Выводит справку"""
    print("🔍 Channel Checker - Проверка доступа к каналам Telegram")
    print("=" * 60)
    print()
    print("Использование:")
    print("  python channel_checker.py <channel_id1> [channel_id2] ...")
    print()
    print("Примеры:")
    print("  python channel_checker.py -1001234567890")
    print("  python channel_checker.py -1001234567890 -1001234567891")
    print()
    print("Как получить ID канала:")
    print("  1. Через @userinfobot - перешлите сообщение из канала")
    print("  2. Через @raw_data_bot - перешлите сообщение")
    print("  3. В URL канала: https://t.me/c/1234567890/1")
    print("  4. ID каналов обычно начинаются с -100")

async def main():
    """Главная функция"""
    if len(sys.argv) < 2:
        print_help()
        return
    
    try:
        # Проверяем конфигурацию
        validate_config()
        print("✅ Конфигурация валидна")
        
        # Парсим ID каналов
        channel_ids = []
        for arg in sys.argv[1:]:
            try:
                channel_id = int(arg)
                channel_ids.append(channel_id)
            except ValueError:
                print(f"❌ Неверный формат ID: {arg}")
                return
        
        if not channel_ids:
            print("❌ Не указаны ID каналов")
            return
        
        # Проверяем каналы
        checker = ChannelChecker()
        await checker.check_channels(channel_ids)
        
    except ValueError as e:
        print(f"❌ Ошибка конфигурации: {e}")
        print("Проверьте файл .env и убедитесь, что все параметры заполнены")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    asyncio.run(main())

