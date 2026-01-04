"""
Главный файл бота — точка входа.
Запускает бота и инициализирует все компоненты.

Для запуска:
    1. Установите зависимости: pip install -r requirements.txt
    2. Укажите токен бота в файле .env
    3. Запустите: python main.py
"""

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from config import BOT_TOKEN
from database import init_db
from handlers import router


# Настраиваем логирование
# Это поможет видеть ошибки и отладочную информацию в консоли
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


async def main():
    """
    Главная асинхронная функция.
    Инициализирует бота и запускает polling.
    """
    # Проверяем, указан ли токен
    if not BOT_TOKEN:
        logger.error("❌ Токен бота не указан! Создайте файл .env и добавьте BOT_TOKEN")
        return
    
    # Инициализируем базу данных
    # Создаёт таблицу tasks, если её ещё нет
    await init_db()
    logger.info("✅ База данных инициализирована")
    
    # Создаём экземпляр бота
    # default — настройки по умолчанию для всех сообщений
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    
    # Создаём диспетчер — он управляет обработкой обновлений
    dp = Dispatcher()
    
    # Подключаем роутер с обработчиками команд
    dp.include_router(router)
    
    # Запускаем бота
    logger.info("🚀 Бот запущен!")
    
    try:
        # start_polling — бот постоянно опрашивает Telegram на наличие обновлений
        # skip_updates=True — пропускаем сообщения, пришедшие пока бот был выключен
        await dp.start_polling(bot, skip_updates=True)
    finally:
        # Закрываем сессию бота при выходе
        await bot.session.close()


if __name__ == "__main__":
    # Запускаем асинхронную функцию main()
    # asyncio.run() — стандартный способ запуска async-функций
    asyncio.run(main())
