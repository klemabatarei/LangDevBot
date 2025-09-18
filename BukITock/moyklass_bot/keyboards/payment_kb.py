from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton


def get_payment_menu():
    """Меню управления финансами"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)

    keyboard.add(KeyboardButton('💳 Создать платеж'))
    keyboard.add(KeyboardButton('📋 История платежей'))
    keyboard.add(KeyboardButton('💰 Баланс ученика'))
    keyboard.add(KeyboardButton('⬅️ Назад'))

    return keyboard


def get_payment_types_kb():
    """Клавиатура выбора типа платежа"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)

    keyboard.add(KeyboardButton('💵 Наличные'))
    keyboard.add(KeyboardButton('💳 Карта'))
    keyboard.add(KeyboardButton('📱 Онлайн'))
    keyboard.add(KeyboardButton('❌ Отмена'))

    return keyboard


def get_payment_confirmation_kb():
    """Клавиатура подтверждения платежа"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)

    keyboard.add(KeyboardButton('✅ Подтвердить'))
    keyboard.add(KeyboardButton('❌ Отменить'))

    return keyboard


def get_payment_history_navigation():
    """Навигация по истории платежей"""
    keyboard = InlineKeyboardMarkup()

    keyboard.add(
        InlineKeyboardButton('⬅️ Предыдущие', callback_data='payments_prev'),
        InlineKeyboardButton('Следующие ➡️', callback_data='payments_next')
    )
    keyboard.add(InlineKeyboardButton('📊 Экспорт в CSV', callback_data='payments_export'))

    return keyboard