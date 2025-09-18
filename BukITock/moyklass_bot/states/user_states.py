from aiogram.dispatcher.filters.state import State, StatesGroup

class UserRegistration(StatesGroup):
    waiting_for_name = State()
    waiting_for_phone = State()
    waiting_for_email = State()
    waiting_for_confirm = State()

class UserSearch(StatesGroup):
    waiting_for_search_query = State()

class UserEdit(StatesGroup):
    waiting_for_user_id = State()
    waiting_for_field = State()
    waiting_for_value = State()