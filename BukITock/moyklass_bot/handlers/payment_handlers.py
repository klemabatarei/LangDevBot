from aiogram import Dispatcher, types
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters import Text

from keyboards.main_menu import get_main_menu
from keyboards.payment_kb import get_payment_menu, get_payment_types_kb, get_payment_confirmation_kb
from states.payment_states import PaymentCreation
from moyklass_api import moyklass_api


async def cmd_payments(message: types.Message):
    """Обработчик раздела финансов"""
    await message.answer("💰 Раздел управления финансами", reply_markup=get_payment_menu())


async def cmd_create_payment(message: types.Message):
    """Создание нового платежа"""
    await PaymentCreation.waiting_for_user_id.set()
    await message.answer("💳 Создание платежа\n\nВведите ID ученика:")


async def process_payment_user_id(message: types.Message, state: FSMContext):
    """Обработка ID ученика для платежа"""
    try:
        user_id = int(message.text)
        # Проверяем существование пользователя
        user_info = await moyklass_api.get_user_info(user_id)

        async with state.proxy() as data:
            data['user_id'] = user_id
            data['user_name'] = user_info.get('name', 'Неизвестно')

        await PaymentCreation.next()
        await message.answer(f"👤 Ученик: {user_info.get('name', 'Неизвестно')}\nВведите сумму платежа:")

    except Exception as e:
        await message.answer(f"❌ Ошибка: {str(e)}\nПопробуйте еще раз:")


async def process_payment_amount(message: types.Message, state: FSMContext):
    """Обработка суммы платежа"""
    try:
        amount = float(message.text)
        if amount <= 0:
            await message.answer("❌ Сумма должна быть больше 0\nПопробуйте еще раз:")
            return

        async with state.proxy() as data:
            data['amount'] = amount

        await PaymentCreation.next()
        await message.answer("Выберите тип платежа:", reply_markup=types.ReplyKeyboardMarkup(
            keyboard=[
                [types.KeyboardButton("💵 Наличные")],
                [types.KeyboardButton("💳 Карта")],
                [types.KeyboardButton("📱 Онлайн")],
                [types.KeyboardButton("❌ Отмена")]
            ],
            resize_keyboard=True
        ))

    except ValueError:
        await message.answer("❌ Введите корректную сумму (число):")


async def process_payment_type(message: types.Message, state: FSMContext):
    """Обработка типа платежа"""
    if message.text == "❌ Отмена":
        await state.finish()
        await message.answer("❌ Создание платежа отменено", reply_markup=get_payment_menu())
        return

    # Используем клавиатуру из payment_kb
    payment_types = {
        "💵 Наличные": 1,
        "💳 Карта": 2,
        "📱 Онлайн": 3
    }

    if message.text not in payment_types:
        await message.answer("❌ Выберите тип из предложенных вариантов:", reply_markup=get_payment_types_kb())
        return

    async with state.proxy() as data:
        data['payment_type'] = payment_types[message.text]
        data['payment_type_name'] = message.text

        confirm_text = f"""
        ✅ Подтвердите платеж:

        Ученик: {data['user_name']}
        Сумма: {data['amount']} руб.
        Тип: {data['payment_type_name']}

        Подтверждаете? (да/нет)
        """

    await PaymentCreation.next()
    await message.answer(confirm_text, reply_markup=types.ReplyKeyboardRemove())


async def process_payment_confirm(message: types.Message, state: FSMContext):
    """Подтверждение и создание платежа"""
    if message.text.lower() not in ['да', 'yes', 'ok', 'подтверждаю']:
        await state.finish()
        await message.answer("❌ Создание платежа отменено", reply_markup=get_payment_menu())
        return

    try:
        async with state.proxy() as data:
            payment_data = {
                'userId': data['user_id'],
                'date': datetime.now().strftime('%Y-%m-%d'),
                'summa': data['amount'],
                'optype': 'income',
                'paymentTypeId': data['payment_type']
            }

            # Создание платежа в МойКласс
            result = await moyklass_api.create_payment(payment_data)

            await message.answer(
                f"✅ Платеж успешно создан!\n"
                f"ID: {result['id']}\n"
                f"Сумма: {result['summa']} руб.\n"
                f"Ученик: {data['user_name']}",
                reply_markup=get_payment_menu()
            )

    except Exception as e:
        await message.answer(f"❌ Ошибка при создании платежа: {str(e)}", reply_markup=get_payment_menu())
    finally:
        await state.finish()


async def cmd_payment_history(message: types.Message):
    """История платежей"""
    try:
        payments = await moyklass_api.get_payments({'limit': 10})

        if not payments or 'payments' not in payments or not payments['payments']:
            await message.answer("❌ Платежи не найдены", reply_markup=get_payment_menu())
            return

        response = "📋 История платежей:\n\n"
        for payment in payments['payments']:
            response += (
                f"💰 {payment['summa']} руб.\n"
                f"👤 ID ученика: {payment.get('userId', 'Неизвестно')}\n"
                f"📅 Дата: {payment.get('date', 'Неизвестно')}\n"
                f"{'-' * 20}\n"
            )

        await message.answer(response, reply_markup=get_payment_menu())

    except Exception as e:
        await message.answer(f"❌ Ошибка получения истории: {str(e)}", reply_markup=get_payment_menu())


async def back_to_main_menu(message: types.Message):
    """Возврат в главное меню"""
    await message.answer("⬅️ Возврат в главное меню", reply_markup=get_main_menu())


def register_payment_handlers(dp: Dispatcher):
    """Регистрация обработчиков платежей"""
    dp.register_message_handler(cmd_payments, Text(equals='💰 Финансы'))
    dp.register_message_handler(cmd_create_payment, Text(equals='💳 Создать платеж'), state=None)
    dp.register_message_handler(cmd_payment_history, Text(equals='📋 История платежей'))
    dp.register_message_handler(back_to_main_menu, Text(equals='⬅️ Назад'))

    dp.register_message_handler(process_payment_user_id, state=PaymentCreation.waiting_for_user_id)
    dp.register_message_handler(process_payment_amount, state=PaymentCreation.waiting_for_amount)
    dp.register_message_handler(process_payment_type, state=PaymentCreation.waiting_for_type)
    dp.register_message_handler(process_payment_confirm, state=PaymentCreation.waiting_for_confirm)