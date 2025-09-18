import logging
import os
from aiogram import Bot, Dispatcher, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.contrib.middlewares.logging import LoggingMiddleware

from config import config
from moyklass_api import moyklass_api
from keyboards.main_menu import get_main_menu

# Импортируем обработчики
from handlers.user_handlers import register_user_handlers
from handlers.payment_handlers import register_payment_handlers
from handlers.schedule_handlers import register_schedule_handlers
from handlers.admin_handlers import register_admin_handlers

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Инициализация бота и диспетчера
bot = Bot(token=config.BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)
dp.middleware.setup(LoggingMiddleware())

# Регистрация обработчиков
register_user_handlers(dp)
register_payment_handlers(dp)
register_schedule_handlers(dp)
register_admin_handlers(dp)


@dp.message_handler(commands=['start'])
async def cmd_start(message: types.Message):
    """Обработчик команды /start"""
    welcome_text = """
    🏫 Добро пожаловать в бот МойКласс!

    Доступные команды:
    /start - Главное меню
    /help - Помощь

    Используйте кнопки ниже для навигации:
    """

    await message.answer(welcome_text, reply_markup=get_main_menu())


@dp.message_handler(commands=['help'])
async def cmd_help(message: types.Message):
    """Обработчик команды /help"""
    help_text = """
    📋 Помощь по использованию бота:

    • 👥 Ученики - управление учениками
    • 💰 Финансы - работа с платежами
    • 📅 Расписание - управление занятиями
    • 📊 Отчеты - просмотр статистики
    • ⚙️ Настройки - настройки бота

    Для администраторов:
    • /admin - панель администратора
    """

    await message.answer(help_text)


@dp.message_handler(commands=['admin'])
async def cmd_admin(message: types.Message):
    """Обработчик команды /admin"""
    if message.from_user.id not in config.ADMIN_IDS:
        await message.answer("❌ У вас нет прав доступа к админ-панели")
        return

    from keyboards.main_menu import get_admin_menu
    await message.answer("👨‍💻 Панель администратора", reply_markup=get_admin_menu())


async def on_startup(dp):
    """Действия при запуске бота"""
    logger.info("Бот запущен")
    await moyklass_api.create_session()
    # Предварительное получение токена
    try:
        await moyklass_api.get_token()
        logger.info("Токен API МойКласс получен успешно")
    except Exception as e:
        logger.error(f"Ошибка получения токена API: {e}")


async def on_shutdown(dp):
    """Действия при остановке бота"""
    logger.info("Бот остановлен")
    await moyklass_api.close_session()
    await dp.storage.close()
    await dp.storage.wait_closed()


if __name__ == '__main__':
    from aiogram import executor

    executor.start_polling(
        dp,
        skip_updates=True,
        on_startup=on_startup,
        on_shutdown=on_shutdown
    )