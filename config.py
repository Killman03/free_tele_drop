# config.py
# Файл конфигурации для Telegram Cloner
# ВАЖНО: Не добавляйте этот файл в git! Добавьте его в .gitignore

import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

# Telegram API данные
# Получите их на https://my.telegram.org/apps
TELEGRAM_API_ID = os.getenv('TELEGRAM_API_ID')
TELEGRAM_API_HASH = os.getenv('TELEGRAM_API_HASH')
TELEGRAM_PHONE = os.getenv('TELEGRAM_PHONE')

# Настройки клонирования
DEFAULT_MESSAGE_LIMIT = 200
DELAY_BETWEEN_MESSAGES = 1  # секунды
MAX_RETRIES = 3

# Настройки для временных файлов
TEMP_FILES_DIR = r"D:\telegram_cloner_temp"  # Папка для временных файлов

# Настройки логирования
LOG_LEVEL = 'INFO'
LOG_FILE = 'telegram_cloner.log'

# Проверка обязательных параметров
def validate_config():
    """Проверяет наличие обязательных конфигурационных параметров"""
    required_params = {
        'TELEGRAM_API_ID': TELEGRAM_API_ID,
        'TELEGRAM_API_HASH': TELEGRAM_API_HASH,
        'TELEGRAM_PHONE': TELEGRAM_PHONE
    }
    
    missing_params = [param for param, value in required_params.items() if not value]
    
    if missing_params:
        raise ValueError(f"Отсутствуют обязательные параметры: {', '.join(missing_params)}")
    
    return True

if __name__ == "__main__":
    try:
        validate_config()
        print("Конфигурация валидна!")
    except ValueError as e:
        print(f"Ошибка конфигурации: {e}")

