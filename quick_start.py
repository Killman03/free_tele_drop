#!/usr/bin/env python3
# quick_start.py
# Быстрый запуск Telegram Content Cloner

import asyncio
import sys
from telegram_cloner import TelegramCloner
from config import validate_config

def print_banner():
    """Выводит баннер программы"""
    print("=" * 50)
    print("    TELEGRAM CONTENT CLONER")
    print("=" * 50)
    print()

def print_help():
    """Выводит справку по использованию"""
    print("Использование:")
    print("  python quick_start.py donor_id target_id [limit]")
    print()
    print("Параметры:")
    print("  donor_id   - ID донорского канала")
    print("  target_id  - ID целевого канала")
    print("  limit      - количество сообщений (по умолчанию 200)")
    print()
    print("Примеры:")
    print("  python quick_start.py -1001234567890 -1001234567891")
    print("  python quick_start.py -1001234567890 -1001234567891 50")
    print()

async def quick_clone(donor_id: int, target_id: int, limit: int = 200):
    """Быстрое клонирование контента"""
    try:
        print_banner()
        
        # Проверяем конфигурацию
        validate_config()
        print("✅ Конфигурация валидна")
        
        print(f"📥 Донорский канал: {donor_id}")
        print(f"📤 Целевой канал: {target_id}")
        print(f"📊 Лимит сообщений: {limit}")
        print()
        
        cloner = TelegramCloner()
        await cloner.clone_content(donor_id, target_id, limit)
        
        print("✅ Клонирование завершено!")
        
    except ValueError as e:
        print(f"❌ Ошибка конфигурации: {e}")
        print("Проверьте файл .env и убедитесь, что все параметры заполнены")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def main():
    """Главная функция"""
    if len(sys.argv) < 3:
        print_help()
        return
    
    try:
        donor_id = int(sys.argv[1])
        target_id = int(sys.argv[2])
        limit = int(sys.argv[3]) if len(sys.argv) > 3 else 200
        
        asyncio.run(quick_clone(donor_id, target_id, limit))
        
    except ValueError as e:
        print(f"❌ Ошибка в параметрах: {e}")
        print_help()

if __name__ == "__main__":
    main()

