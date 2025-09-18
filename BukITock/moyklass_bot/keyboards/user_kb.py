from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton


def get_user_menu():
    """Меню управления учениками"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)

    keyboard.add(KeyboardButton('➕ Новый ученик'))
    keyboard.add(KeyboardButton('🔍 Найти ученика'))
    keyboard.add(KeyboardButton('📋 Список учеников'))
    keyboard.add(KeyboardButton('📊 Статистика учеников'))
    keyboard.add(KeyboardButton('⬅️ Назад'))

    return keyboard


def get_user_actions_kb(user_id):
    """Клавиатура действий с учеником"""
    keyboard = InlineKeyboardMarkup()

    keyboard.add(InlineKeyboardButton('💳 Баланс', callback_data=f'balance_{user_id}'))
    keyboard.add(InlineKeyboardButton('📝 Редактировать', callback_data=f'edit_{user_id}'))
    keyboard.add(InlineKeyboardButton('❌ Удалить', callback_data=f'delete_{user_id}'))
    keyboard.add(InlineKeyboardButton('📊 История платежей', callback_data=f'payments_{user_id}'))
    keyboard.add(InlineKeyboardButton('📅 Записать на занятие', callback_data=f'enroll_{user_id}'))

    return keyboard


def get_users_list_navigation():
    """Навигация по списку учеников"""
    keyboard = InlineKeyboardMarkup()

    keyboard.add(
        InlineKeyboardButton('⬅️ Предыдущие', callback_data='users_prev'),
        InlineKeyboardButton('Следующие ➡️', callback_data='users_next')
    )
    keyboard.add(InlineKeyboardButton('📊 Экспорт в CSV', callback_data='users_export'))

    return keyboard


def get_user_edit_options():
    """Опции редактирования пользователя"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)

    keyboard.add(KeyboardButton('✏️ Имя'))
    keyboard.add(KeyboardButton('📞 Телефон'))
    keyboard.add(KeyboardButton('📧 Email'))
    keyboard.add(KeyboardButton('💼 Статус'))
    keyboard.add(KeyboardButton('❌ Отмена'))

    return keyboard