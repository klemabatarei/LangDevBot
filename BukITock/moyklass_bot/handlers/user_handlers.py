from aiogram import Dispatcher, types
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters import Text

from keyboards.main_menu import get_main_menu
from keyboards.user_kb import get_user_menu, get_user_actions_kb
from states.user_states import UserRegistration, UserSearch
from moyklass_api import moyklass_api


async def cmd_users(message: types.Message):
    """Обработчик раздела учеников"""
    await message.answer("👥 Раздел управления учениками", reply_markup=get_user_menu())


async def cmd_new_user(message: types.Message):
    """Начало регистрации нового ученика"""
    await UserRegistration.waiting_for_name.set()
    await message.answer("👤 Регистрация нового ученика\n\nВведите ФИО ученика:")


async def process_user_name(message: types.Message, state: FSMContext):
    """Обработка имени ученика"""
    async with state.proxy() as data:
        data['name'] = message.text

    await UserRegistration.next()
    await message.answer("📞 Введите номер телефона ученика:\nФормат: +79991234567")


async def process_user_phone(message: types.Message, state: FSMContext):
    """Обработка телефона ученика"""
    phone = message.text.strip()
    if not phone.startswith('+'):
        await message.answer("❌ Номер должен начинаться с '+'")
        return

    async with state.proxy() as data:
        data['phone'] = phone

    await UserRegistration.next()
    await message.answer("📧 Введите email ученика (или /skip если нет email):")


async def process_user_email(message: types.Message, state: FSMContext):
    """Обработка email ученика"""
    if message.text != '/skip':
        async with state.proxy() as data:
            data['email'] = message.text

    await UserRegistration.next()
    async with state.proxy() as data:
        confirm_text = f"""
        ✅ Проверьте данные:

        ФИО: {data['name']}
        Телефон: {data.get('phone', 'Не указан')}
        Email: {data.get('email', 'Не указан')}

        Всё верно? (да/нет)
        """
    await message.answer(confirm_text)


async def process_user_confirm(message: types.Message, state: FSMContext):
    """Подтверждение и создание пользователя"""
    if message.text.lower() not in ['да', 'yes', 'ok', 'подтверждаю']:
        await state.finish()
        await message.answer("❌ Регистрация отменена", reply_markup=get_user_menu())
        return

    try:
        async with state.proxy() as data:
            user_data = {
                'name': data['name'],
                'phone': data.get('phone'),
                'email': data.get('email'),
                'comment': 'Зарегистрирован через Telegram бота'
            }

            # Создание пользователя в МойКласс
            result = await moyklass_api.create_user(user_data)

            await message.answer(
                f"✅ Ученик успешно зарегистрирован!\n"
                f"ID: {result['id']}\n"
                f"Имя: {result['name']}\n"
                f"Телефон: {result.get('phone', 'Не указан')}",
                reply_markup=get_user_menu()
            )

    except Exception as e:
        await message.answer(f"❌ Ошибка при регистрации: {str(e)}", reply_markup=get_user_menu())
    finally:
        await state.finish()


async def cmd_find_user(message: types.Message):
    """Поиск ученика"""
    await UserSearch.waiting_for_search_query.set()
    await message.answer("🔍 Поиск ученика\n\nВведите имя, фамилию или телефон для поиска:")


async def process_search_user(message: types.Message, state: FSMContext):
    """Обработка поискового запроса"""
    search_query = message.text.strip()

    try:
        # Поиск пользователей в МойКласс
        result = await moyklass_api.search_users({
            'search': search_query,
            'limit': 10
        })

        if not result or 'users' not in result or not result['users']:
            await message.answer("❌ Ученики не найдены", reply_markup=get_user_menu())
            return

        response = "🔍 Результаты поиска:\n\n"
        for user in result['users'][:5]:  # Ограничиваем 5 результатами
            response += (
                f"👤 {user.get('name', 'Не указано')}\n"
                f"📞 {user.get('phone', 'Не указан')}\n"
                f"📧 {user.get('email', 'Не указан')}\n"
                f"ID: {user['id']}\n"
                f"{'-' * 20}\n"
            )

        await message.answer(response, reply_markup=get_user_menu())

    except Exception as e:
        await message.answer(f"❌ Ошибка поиска: {str(e)}", reply_markup=get_user_menu())
    finally:
        await state.finish()


async def cmd_users_list(message: types.Message):
    """Список всех учеников"""
    try:
        users = await moyklass_api.get_users({'limit': 20})

        if not users or 'users' not in users or not users['users']:
            await message.answer("❌ Ученики не найдены", reply_markup=get_user_menu())
            return

        response = "📋 Список учеников:\n\n"
        for user in users['users']:
            response += f"👤 {user.get('name', 'Не указано')} (ID: {user['id']})\n"

        await message.answer(response, reply_markup=get_user_menu())

    except Exception as e:
        await message.answer(f"❌ Ошибка получения списка: {str(e)}", reply_markup=get_user_menu())


async def back_to_main_menu(message: types.Message):
    """Возврат в главное меню"""
    await message.answer("⬅️ Возврат в главное меню", reply_markup=get_main_menu())


def register_user_handlers(dp: Dispatcher):
    """Регистрация обработчиков пользователей"""
    dp.register_message_handler(cmd_users, Text(equals='👥 Ученики'))
    dp.register_message_handler(cmd_new_user, Text(equals='➕ Новый ученик'), state=None)
    dp.register_message_handler(cmd_find_user, Text(equals='🔍 Найти ученика'), state=None)
    dp.register_message_handler(cmd_users_list, Text(equals='📋 Список учеников'))
    dp.register_message_handler(back_to_main_menu, Text(equals='⬅️ Назад'))

    dp.register_message_handler(process_user_name, state=UserRegistration.waiting_for_name)
    dp.register_message_handler(process_user_phone, state=UserRegistration.waiting_for_phone)
    dp.register_message_handler(process_user_email, state=UserRegistration.waiting_for_email)
    dp.register_message_handler(process_user_confirm, state=UserRegistration.waiting_for_confirm)

    dp.register_message_handler(process_search_user, state=UserSearch.waiting_for_search_query)