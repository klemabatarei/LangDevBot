from aiogram.dispatcher.filters.state import State, StatesGroup

class PaymentCreation(StatesGroup):
    waiting_for_user_id = State()
    waiting_for_amount = State()
    waiting_for_type = State()
    waiting_for_confirm = State()