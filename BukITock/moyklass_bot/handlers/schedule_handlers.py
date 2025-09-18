from aiogram import Dispatcher, types
from aiogram.dispatcher.filters import Text

from keyboards.main_menu import get_main_menu
from keyboards.schedule_kb import get_schedule_menu
from moyklass_api import moyklass_api


async def cmd_schedule(message: types.Message):
    """Обработчик раздела расписания"""
    await message.answer("📅 Раздел управления расписанием", reply_markup=get_schedule_menu())


async def cmd_today_schedule(message: types.Message):
    """Расписание на сегодня"""
    try:
        today = datetime.now().strftime('%Y-%m-%d')
        lessons = await moyklass_api.get_lessons({
            'date': [today, today],
            'limit': 20
        })

        if not lessons or 'lessons' not in lessons or not lessons['lessons']:
            await message.answer("📅 На сегодня занятий нет", reply_markup=get_schedule_menu())
            return

        response = "📅 Расписание на сегодня:\n\n"
        for lesson in lessons['lessons']:
            response += (
                f"🎯 {lesson.get('className', 'Неизвестно')}\n"
                f"🕒 {lesson.get('beginTime', 'Неизвестно')} - {lesson.get('endTime', 'Неизвестно')}\n"
                f"👨‍🏫 Преподаватель: {lesson.get('teacherName', 'Неизвестно')}\n"
                f"🏫 Аудитория: {lesson.get('roomName', 'Неизвестно')}\n"
                f"{'-' * 20}\n"
            )

        await message.answer(response, reply_markup=get_schedule_menu())

    except Exception as e:
        await message.answer(f"❌ Ошибка получения расписания: {str(e)}", reply_markup=get_schedule_menu())


async def cmd_week_schedule(message: types.Message):
    """Расписание на неделю"""
    try:
        from datetime import datetime, timedelta
        today = datetime.now()
        week_later = today + timedelta(days=7)

        lessons = await moyklass_api.get_lessons({
            'date': [today.strftime('%Y-%m-%d'), week_later.strftime('%Y-%m-%d')],
            'limit': 50
        })

        if not lessons or 'lessons' not in lessons or not lessons['lessons']:
            await message.answer("📅 На неделю занятий нет", reply_markup=get_schedule_menu())
            return

        # Группируем занятия по дням
        lessons_by_date = {}
        for lesson in lessons['lessons']:
            date = lesson.get('date', 'Неизвестно')
            if date not in lessons_by_date:
                lessons_by_date[date] = []
            lessons_by_date[date].append(lesson)

        response = "📅 Расписание на неделю:\n\n"
        for date, day_lessons in sorted(lessons_by_date.items()):
            response += f"📆 {date}:\n"
            for lesson in day_lessons:
                response += (
                    f"   🎯 {lesson.get('className', 'Неизвестно')}\n"
                    f"   🕒 {lesson.get('beginTime', 'Неизвестно')} - {lesson.get('endTime', 'Неизвестно')}\n"
                )
            response += f"{'-' * 20}\n"

        # Разбиваем сообщение на части, если оно слишком длинное
        if len(response) > 4000:
            parts = [response[i:i + 4000] for i in range(0, len(response), 4000)]
            for part in parts:
                await message.answer(part, reply_markup=get_schedule_menu())
        else:
            await message.answer(response, reply_markup=get_schedule_menu())

    except Exception as e:
        await message.answer(f"❌ Ошибка получения расписания: {str(e)}", reply_markup=get_schedule_menu())


async def back_to_main_menu(message: types.Message):
    """Возврат в главное меню"""
    await message.answer("⬅️ Возврат в главное меню", reply_markup=get_main_menu())


def register_schedule_handlers(dp: Dispatcher):
    """Регистрация обработчиков расписания"""
    dp.register_message_handler(cmd_schedule, Text(equals='📅 Расписание'))
    dp.register_message_handler(cmd_today_schedule, Text(equals='📅 Сегодня'))
    dp.register_message_handler(cmd_week_schedule, Text(equals='📅 Неделя'))
    dp.register_message_handler(back_to_main_menu, Text(equals='⬅️ Назад'))