from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton


def get_main_menu():
    """Главное меню бота"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)

    keyboard.add(KeyboardButton('👥 Ученики'))
    keyboard.add(KeyboardButton('💰 Финансы'))
    keyboard.add(KeyboardButton('📅 Расписание'))
    keyboard.add(KeyboardButton('📊 Отчеты'))
    keyboard.add(KeyboardButton('⚙️ Настройки'))

    return keyboard


def get_admin_menu():
    """Меню администратора"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)

    keyboard.add(KeyboardButton('📊 Статистика'))
    keyboard.add(KeyboardButton('👥 Все ученики'))
    keyboard.add(KeyboardButton('💰 Все платежи'))
    keyboard.add(KeyboardButton('📅 Все занятия'))
    keyboard.add(KeyboardButton('🔔 Уведомления'))
    keyboard.add(KeyboardButton('⬅️ Главное меню'))

    return keyboard


def get_reports_menu():
    """Меню отчетов"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)

    keyboard.add(KeyboardButton('📈 Финансовый отчет'))
    keyboard.add(KeyboardButton('🎓 Отчет по ученикам'))
    keyboard.add(KeyboardButton('📅 Отчет по занятиям'))
    keyboard.add(KeyboardButton('👨‍🏫 Отчет по преподавателям'))
    keyboard.add(KeyboardButton('⬅️ Назад'))

    return keyboard


def get_settings_menu():
    """Меню настроек"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)

    keyboard.add(KeyboardButton('🔐 API настройки'))
    keyboard.add(KeyboardButton('🔔 Настройка уведомлений'))
    keyboard.add(KeyboardButton('👥 Права доступа'))
    keyboard.add(KeyboardButton('⬅️ Назад'))

    return keyboard