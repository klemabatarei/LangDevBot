import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()

def get_admin_ids():
    """Функция для безопасного получения списка ID администраторов"""
    admin_ids_str = os.getenv('ADMIN_IDS', '')
    if not admin_ids_str:
        return []
    try:
        return list(map(int, admin_ids_str.split(',')))
    except ValueError:
        return []

@dataclass
class Config:
    BOT_TOKEN: str = os.getenv('BOT_TOKEN')  # Имя переменной, а не значение
    MOYKLASS_API_KEY: str = os.getenv('MOYKLASS_API_KEY')  # Имя переменной, а не значение
    ADMIN_IDS: list = field(default_factory=get_admin_ids)

config = Config()