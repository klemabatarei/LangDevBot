from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton


def get_schedule_menu():
    """Меню управления расписанием"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)

    keyboard.add(KeyboardButton('📅 Сегодня'))
    keyboard.add(KeyboardButton('📅 Неделя'))
    keyboard.add(KeyboardButton('📅 Месяц'))
    keyboard.add(KeyboardButton('➕ Запись на занятие'))
    keyboard.add(KeyboardButton('⬅️ Назад'))

    return keyboard


def get_schedule_navigation():
    """Навигация по расписанию"""
    keyboard = InlineKeyboardMarkup()

    keyboard.add(
        InlineKeyboardButton('⬅️ Предыдущий день', callback_data='schedule_prev_day'),
        InlineKeyboardButton('Следующий день ➡️', callback_data='schedule_next_day')
    )
    keyboard.add(
        InlineKeyboardButton('📅 Предыдущая неделя', callback_data='schedule_prev_week'),
        InlineKeyboardButton('Следующая неделя 📅', callback_data='schedule_next_week')
    )

    return keyboard


def get_lesson_actions_kb(lesson_id):
    """Клавиатура действий с занятием"""
    keyboard = InlineKeyboardMarkup()

    keyboard.add(InlineKeyboardButton('👥 Записать ученика', callback_data=f'lesson_enroll_{lesson_id}'))
    keyboard.add(InlineKeyboardButton('📝 Отметить посещения', callback_data=f'lesson_attendance_{lesson_id}'))
    keyboard.add(InlineKeyboardButton('📊 Статистика занятия', callback_data=f'lesson_stats_{lesson_id}'))

    return keyboard


def get_classes_list_kb(classes):
    """Клавиатура списка групп для записи"""
    keyboard = InlineKeyboardMarkup()

    for class_info in classes[:10]:  # Ограничиваем 10 группами
        keyboard.add(InlineKeyboardButton(
            f"🎯 {class_info.get('name', 'Без названия')}",
            callback_data=f"class_{class_info['id']}"
        ))

    keyboard.add(
        InlineKeyboardButton('⬅️ Предыдущие', callback_data='classes_prev'),
        InlineKeyboardButton('Следующие ➡️', callback_data='classes_next')
    )

    return keyboard