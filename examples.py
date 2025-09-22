# examples.py
# Примеры использования Telegram Content Cloner

import asyncio
from telegram_cloner import TelegramCloner

async def example_basic_clone():
    """Базовый пример клонирования"""
    cloner = TelegramCloner()
    
    # ID каналов (замените на реальные)
    donor_channel_id = -1001234567890  # ID донорского канала
    target_channel_id = -1001234567891  # ID целевого канала
    
    # Клонируем последние 50 сообщений
    await cloner.clone_content(donor_channel_id, target_channel_id, limit=50)

async def example_monitoring():
    """Пример мониторинга новых сообщений"""
    cloner = TelegramCloner()
    
    donor_channel_id = -1001234567890
    target_channel_id = -1001234567891
    
    # Запускаем мониторинг
    await cloner.start_monitoring(donor_channel_id, target_channel_id)

async def example_custom_session():
    """Пример с кастомным именем сессии"""
    cloner = TelegramCloner(session_name='my_custom_session')
    
    donor_channel_id = -1001234567890
    target_channel_id = -1001234567891
    
    await cloner.clone_content(donor_channel_id, target_channel_id)

def example_get_channel_id():
    """Пример получения ID канала"""
    print("Способы получения ID канала:")
    print("1. Через веб-версию: https://t.me/channel_name")
    print("2. Через @userinfobot - перешлите сообщение")
    print("3. Через @raw_data_bot - перешлите сообщение")
    print("4. ID обычно начинается с -100 для каналов")

if __name__ == "__main__":
    print("Примеры использования Telegram Content Cloner")
    print("1. Базовое клонирование")
    print("2. Мониторинг")
    print("3. Кастомная сессия")
    print("4. Получение ID канала")
    
    choice = input("Выберите пример (1-4): ").strip()
    
    if choice == "1":
        asyncio.run(example_basic_clone())
    elif choice == "2":
        asyncio.run(example_monitoring())
    elif choice == "3":
        asyncio.run(example_custom_session())
    elif choice == "4":
        example_get_channel_id()
    else:
        print("Неверный выбор")

