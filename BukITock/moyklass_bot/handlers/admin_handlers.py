from aiogram import Dispatcher, types
from aiogram.dispatcher.filters import Text

# Правильные импорты для вашей структуры
from config import config
from keyboards.main_menu import get_main_menu, get_admin_menu
from moyklass_api import moyklass_api


async def cmd_admin_stats(message: types.Message):
    """Статистика для администратора"""
    if message.from_user.id not in config.ADMIN_IDS:
        await message.answer("❌ У вас нет прав доступа")
        return

    try:
        # Получаем различные данные для статистики
        users = await moyklass_api.get_users({'limit': 1})
        payments = await moyklass_api.get_payments({'limit': 1})
        lessons = await moyklass_api.get_lessons({'limit': 1})

        users_count = users.get('stats', {}).get('totalItems', 0) if users else 0
        payments_count = payments.get('stats', {}).get('totalItems', 0) if payments else 0
        lessons_count = lessons.get('stats', {}).get('totalItems', 0) if lessons else 0

        response = (
            f"📊 Статистика системы:\n\n"
            f"👥 Учеников: {users_count}\n"
            f"💰 Платежей: {payments_count}\n"
            f"📅 Занятий: {lessons_count}\n\n"
            f"🆔 Ваш ID: {message.from_user.id}"
        )

        await message.answer(response, reply_markup=get_admin_menu())

    except Exception as e:
        await message.answer(f"❌ Ошибка получения статистики: {str(e)}", reply_markup=get_admin_menu())


async def cmd_all_users(message: types.Message):
    """Все ученики для администратора"""
    if message.from_user.id not in config.ADMIN_IDS:
        await message.answer("❌ У вас нет прав доступа")
        return

    try:
        users = await moyklass_api.get_users({'limit': 50})

        if not users or 'users' not in users or not users['users']:
            await message.answer("❌ Ученики не найдены", reply_markup=get_admin_menu())
            return

        response = "📋 Все ученики:\n\n"
        for user in users['users']:
            response += f"👤 {user.get('name', 'Не указано')} (ID: {user['id']})\n"

        await message.answer(response, reply_markup=get_admin_menu())

    except Exception as e:
        await message.answer(f"❌ Ошибка получения списка: {str(e)}", reply_markup=get_admin_menu())


async def cmd_all_payments(message: types.Message):
    """Все платежи для администратора"""
    if message.from_user.id not in config.ADMIN_IDS:
        await message.answer("❌ У вас нет прав доступа")
        return

    try:
        payments = await moyklass_api.get_payments({'limit': 20})

        if not payments or 'payments' not in payments or not payments['payments']:
            await message.answer("❌ Платежи не найдены", reply_markup=get_admin_menu())
            return

        total_amount = sum(payment.get('summa', 0) for payment in payments['payments'])

        response = f"💰 Все платежи (общая сумма: {total_amount} руб.):\n\n"
        for payment in payments['payments']:
            response += (
                f"💵 {payment['summa']} руб.\n"
                f"👤 ID ученика: {payment.get('userId', 'Неизвестно')}\n"
                f"📅 Дата: {payment.get('date', 'Неизвестно')}\n"
                f"{'-' * 20}\n"
            )

        await message.answer(response, reply_markup=get_admin_menu())

    except Exception as e:
        await message.answer(f"❌ Ошибка получения платежей: {str(e)}", reply_markup=get_admin_menu())


async def back_to_main_menu(message: types.Message):
    """Возврат в главное меню"""
    await message.answer("⬅️ Возврат в главное меню", reply_markup=get_main_menu())


def register_admin_handlers(dp: Dispatcher):
    """Регистрация обработчиков администратора"""
    dp.register_message_handler(cmd_admin_stats, Text(equals='📊 Статистика'))
    dp.register_message_handler(cmd_all_users, Text(equals='👥 Все ученики'))
    dp.register_message_handler(cmd_all_payments, Text(equals='💰 Все платежи'))
    dp.register_message_handler(back_to_main_menu, Text(equals='⬅️ Главное меню'))