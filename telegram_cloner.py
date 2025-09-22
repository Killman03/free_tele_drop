import asyncio
import logging
import os
import uuid
from typing import List, AsyncGenerator, Optional
from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.errors import FloodWait, ChatAdminRequired, UserNotParticipant
import time
from config import (
    TELEGRAM_API_ID, TELEGRAM_API_HASH, TELEGRAM_PHONE,
    DEFAULT_MESSAGE_LIMIT, DELAY_BETWEEN_MESSAGES, MAX_RETRIES,
    LOG_LEVEL, LOG_FILE, TEMP_FILES_DIR, validate_config
)

# Настройка логирования
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TelegramCloner:
    def __init__(self, session_name: str = 'cloner_session'):
        self.client = Client(
            name=session_name,
            api_id=TELEGRAM_API_ID,
            api_hash=TELEGRAM_API_HASH,
            phone_number=TELEGRAM_PHONE
        )
        self.is_running = False

    async def reversed_messages(self, messages: AsyncGenerator) -> List[Message]:
        """Получает сообщения и возвращает их в обратном порядке"""
        try:
            reverse_message = [message async for message in messages]
            logger.info(f"Получено {len(reverse_message)} сообщений")
            return reverse_message[::-1]
        except Exception as e:
            logger.error(f"Ошибка при получении сообщений: {e}")
            return []

    async def download_media(self, message: Message) -> Optional[str]:
        """Скачивает медиа файл на диск D"""
        try:
            if message.video or message.photo or message.document or message.audio or message.voice:
                # Создаем папку для временных файлов если её нет
                os.makedirs(TEMP_FILES_DIR, exist_ok=True)
                
                # Определяем расширение файла
                file_extension = self._get_file_extension(message)
                
                # Генерируем уникальное имя файла
                unique_filename = f"{uuid.uuid4()}{file_extension}"
                file_path = os.path.join(TEMP_FILES_DIR, unique_filename)
                
                # Скачиваем файл на диск
                await message.download(file_path)
                logger.info(f"Файл скачан на диск: {file_path}")
                return file_path
        except Exception as e:
            logger.error(f"Ошибка при скачивании медиа: {e}")
        return None
    
    def _get_file_extension(self, message: Message) -> str:
        """Определяет расширение файла на основе типа медиа"""
        if message.video:
            return ".mp4"
        elif message.photo:
            return ".jpg"
        elif message.document:
            # Пытаемся получить расширение из имени файла
            if message.document.file_name:
                return os.path.splitext(message.document.file_name)[1] or ".bin"
            return ".bin"
        elif message.audio:
            return ".mp3"
        elif message.voice:
            return ".ogg"
        elif message.animation:
            return ".gif"
        else:
            return ".bin"
    
    def cleanup_temp_file(self, file_path: str):
        """Удаляет временный файл с диска"""
        try:
            if file_path and os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Временный файл удален: {file_path}")
        except Exception as e:
            logger.error(f"Ошибка при удалении временного файла {file_path}: {e}")
    
    def cleanup_all_temp_files(self):
        """Удаляет все временные файлы из папки"""
        try:
            if os.path.exists(TEMP_FILES_DIR):
                for filename in os.listdir(TEMP_FILES_DIR):
                    file_path = os.path.join(TEMP_FILES_DIR, filename)
                    if os.path.isfile(file_path):
                        os.remove(file_path)
                        logger.info(f"Временный файл удален: {file_path}")
                logger.info("Все временные файлы очищены")
        except Exception as e:
            logger.error(f"Ошибка при очистке временных файлов: {e}")

    async def send_message_with_retry(self, chat_id: int, message: Message, max_retries: int = MAX_RETRIES):
        """Отправляет сообщение с повторными попытками при ошибках"""
        for attempt in range(max_retries):
            try:
                if message.video:
                    file_path = await self.download_media(message)
                    if file_path:
                        try:
                            await self.client.send_video(
                                chat_id=chat_id,
                                video=file_path,
                                caption=message.caption.html if message.caption else None,
                                parse_mode='html'
                            )
                            logger.info("Видео отправлено успешно")
                        finally:
                            # Удаляем временный файл после отправки
                            self.cleanup_temp_file(file_path)

                elif message.photo:
                    file_path = await self.download_media(message)
                    if file_path:
                        try:
                            await self.client.send_photo(
                                chat_id=chat_id,
                                photo=file_path,
                                caption=message.caption.html if message.caption else None,
                                parse_mode='html'
                            )
                            logger.info("Фото отправлено успешно")
                        finally:
                            # Удаляем временный файл после отправки
                            self.cleanup_temp_file(file_path)

                elif message.document:
                    file_path = await self.download_media(message)
                    if file_path:
                        try:
                            await self.client.send_document(
                                chat_id=chat_id,
                                document=file_path,
                                caption=message.caption.html if message.caption else None,
                                parse_mode='html'
                            )
                            logger.info("Документ отправлен успешно")
                        finally:
                            # Удаляем временный файл после отправки
                            self.cleanup_temp_file(file_path)

                elif message.audio:
                    file_path = await self.download_media(message)
                    if file_path:
                        try:
                            await self.client.send_audio(
                                chat_id=chat_id,
                                audio=file_path,
                                caption=message.caption.html if message.caption else None,
                                parse_mode='html'
                            )
                            logger.info("Аудио отправлено успешно")
                        finally:
                            # Удаляем временный файл после отправки
                            self.cleanup_temp_file(file_path)

                elif message.voice:
                    file_path = await self.download_media(message)
                    if file_path:
                        try:
                            await self.client.send_voice(
                                chat_id=chat_id,
                                voice=file_path,
                                caption=message.caption.html if message.caption else None,
                                parse_mode='html'
                            )
                            logger.info("Голосовое сообщение отправлено успешно")
                        finally:
                            # Удаляем временный файл после отправки
                            self.cleanup_temp_file(file_path)

                elif message.text:
                    await self.client.send_message(
                        chat_id=chat_id,
                        text=message.text.html if hasattr(message.text, 'html') else str(message.text),
                        parse_mode='html'
                    )
                    logger.info("Текстовое сообщение отправлено успешно")

                elif message.sticker:
                    await self.client.send_sticker(
                        chat_id=chat_id,
                        sticker=message.sticker.file_id
                    )
                    logger.info("Стикер отправлен успешно")

                elif message.animation:
                    file_path = await self.download_media(message)
                    if file_path:
                        try:
                            await self.client.send_animation(
                                chat_id=chat_id,
                                animation=file_path,
                                caption=message.caption.html if message.caption else None,
                                parse_mode='html'
                            )
                            logger.info("GIF отправлен успешно")
                        finally:
                            # Удаляем временный файл после отправки
                            self.cleanup_temp_file(file_path)

                # Успешная отправка
                return

            except FloodWait as e:
                wait_time = e.value
                logger.warning(f"FloodWait: ожидание {wait_time} секунд")
                await asyncio.sleep(wait_time)
                continue

            except Exception as e:
                logger.error(f"Попытка {attempt + 1} неудачна: {e}")
                if attempt < max_retries - 1:
                    await asyncio.sleep(2 ** attempt)  # Экспоненциальная задержка
                else:
                    logger.error(f"Не удалось отправить сообщение после {max_retries} попыток")

    async def clone_content(self, donor_channel_id: int, my_channel_id: int, limit: int = DEFAULT_MESSAGE_LIMIT):
        """Основная функция клонирования контента"""
        try:
            await self.client.start()
            logger.info("Клиент запущен успешно")

            # Проверяем доступ к каналам
            try:
                donor_chat = await self.client.get_chat(donor_channel_id)
                logger.info(f"✅ Донорский канал: {donor_chat.title} (ID: {donor_chat.id})")
            except Exception as e:
                logger.error(f"❌ Ошибка доступа к донорскому каналу {donor_channel_id}: {e}")
                print(f"❌ Не удается получить доступ к донорскому каналу {donor_channel_id}")
                print("Проверьте:")
                print("1. Правильность ID канала")
                print("2. Доступ к каналу (вы должны быть участником)")
                print("3. Для приватных каналов - добавьте бота как администратора")
                return

            try:
                my_chat = await self.client.get_chat(my_channel_id)
                logger.info(f"✅ Целевой канал: {my_chat.title} (ID: {my_chat.id})")
            except Exception as e:
                logger.error(f"❌ Ошибка доступа к целевому каналу {my_channel_id}: {e}")
                print(f"❌ Не удается получить доступ к целевому каналу {my_channel_id}")
                print("Проверьте:")
                print("1. Правильность ID канала")
                print("2. Доступ к каналу (вы должны быть участником)")
                print("3. Для приватных каналов - добавьте бота как администратора")
                return

            # Получаем сообщения
            messages: AsyncGenerator[Message, None] = self.client.get_chat_history(
                chat_id=donor_channel_id,
                limit=limit
            )

            reversed_messages: List[Message] = await self.reversed_messages(messages=messages)
            
            if not reversed_messages:
                logger.warning("Сообщения не найдены")
                return

            logger.info(f"Начинаем клонирование {len(reversed_messages)} сообщений")

            # Клонируем сообщения
            for i, message in enumerate(reversed_messages, 1):
                if not self.is_running:
                    logger.info("Клонирование остановлено пользователем")
                    break

                logger.info(f"Обрабатываем сообщение {i}/{len(reversed_messages)}")
                
                try:
                    await self.send_message_with_retry(my_channel_id, message)
                    
                    # Небольшая задержка между сообщениями
                    await asyncio.sleep(DELAY_BETWEEN_MESSAGES)
                    
                except Exception as e:
                    logger.error(f"Ошибка при обработке сообщения {i}: {e}")
                    continue

            logger.info("Клонирование завершено")

        except Exception as e:
            logger.error(f"Критическая ошибка: {e}")
        finally:
            # Очищаем все временные файлы перед завершением
            self.cleanup_all_temp_files()
            await self.client.stop()

    async def start_monitoring(self, donor_channel_id: int, my_channel_id: int):
        """Запускает мониторинг новых сообщений"""
        self.is_running = True
        
        @self.client.on_message(filters.chat(donor_channel_id))
        async def handle_new_message(client, message):
            if self.is_running:
                logger.info("Получено новое сообщение, клонируем...")
                await self.send_message_with_retry(my_channel_id, message)

        await self.client.start()
        logger.info("Мониторинг запущен. Нажмите Ctrl+C для остановки")
        
        try:
            await asyncio.Event().wait()  # Ждем бесконечно
        except KeyboardInterrupt:
            logger.info("Мониторинг остановлен")
            self.is_running = False
        finally:
            # Очищаем все временные файлы перед завершением
            self.cleanup_all_temp_files()
            await self.client.stop()

    def stop(self):
        """Останавливает клонирование"""
        self.is_running = False

async def main():
    """Главная функция"""
    try:
        # Проверяем конфигурацию
        validate_config()
        logger.info("Конфигурация валидна")
    except ValueError as e:
        logger.error(f"Ошибка конфигурации: {e}")
        print(f"Ошибка конфигурации: {e}")
        print("Проверьте файл .env и убедитесь, что все параметры заполнены")
        return
    
    print("=== Telegram Content Cloner ===")
    print("1. Клонировать существующие сообщения")
    print("2. Мониторить новые сообщения")
    
    choice = input("Выберите режим (1/2): ").strip()
    
    donor_id = int(input("Введите ID донорского канала: "))
    target_id = int(input("Введите ID целевого канала: "))
    
    cloner = TelegramCloner()
    
    if choice == "1":
        limit = int(input(f"Количество сообщений для клонирования (по умолчанию {DEFAULT_MESSAGE_LIMIT}): ") or str(DEFAULT_MESSAGE_LIMIT))
        await cloner.clone_content(donor_id, target_id, limit)
    elif choice == "2":
        await cloner.start_monitoring(donor_id, target_id)
    else:
        print("Неверный выбор")

if __name__ == "__main__":
    asyncio.run(main())
