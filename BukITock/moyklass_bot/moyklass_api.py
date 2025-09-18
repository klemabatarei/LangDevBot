import aiohttp
import asyncio
import json
from typing import Optional, Dict, Any, List
from config import config


class MoyklassAPI:
    def __init__(self):
        self.api_key = config.MOYKLASS_API_KEY
        self.base_url = "https://api.moyklass.com/v1/company"
        self.token = None
        self.session = None

    async def create_session(self):
        """Создание aiohttp сессии"""
        if not self.session:
            self.session = aiohttp.ClientSession()

    async def close_session(self):
        """Закрытие сессии"""
        if self.session:
            await self.session.close()
            self.session = None

    async def get_token(self, retry_count=3):
        """Получение токена доступа с повторными попытками"""
        if self.token:
            return self.token

        await self.create_session()
        url = f"{self.base_url}/auth/getToken"
        data = {"apiKey": self.api_key}

        for attempt in range(retry_count):
            try:
                async with self.session.post(url, json=data, timeout=10) as response:
                    if response.status != 200:
                        raise Exception(f"HTTP ошибка: {response.status}")

                    result = await response.json()

                    if 'accessToken' in result:
                        self.token = result['accessToken']
                        return self.token
                    else:
                        error_msg = result.get('error', 'Неизвестная ошибка API')
                        raise Exception(f"API ошибка: {error_msg}")

            except asyncio.TimeoutError:
                if attempt < retry_count - 1:
                    await asyncio.sleep(2 ** attempt)
                    continue
                raise Exception("Таймаут при подключении к API МойКласс")

            except Exception as e:
                if attempt < retry_count - 1:
                    await asyncio.sleep(2 ** attempt)
                    continue
                raise

        raise Exception("Не удалось получить токен после нескольких попыток")

    async def make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Базовый метод для выполнения запросов"""
        if not self.token:
            await self.get_token()

        await self.create_session()

        url = f"{self.base_url}/{endpoint}"
        headers = {
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json'
        }

        try:
            async with self.session.request(method, url, headers=headers, **kwargs) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"API ошибка {response.status}: {error_text}")

                return await response.json()
        except Exception as e:
            raise Exception(f"Ошибка запроса: {str(e)}")

    # 🔐 Аутентификация
    async def refresh_token(self) -> str:
        """Обновление токена доступа"""
        return await self.make_request('POST', 'auth/refreshToken')

    async def revoke_token(self) -> None:
        """Отзыв токена доступа"""
        await self.make_request('POST', 'auth/revokeToken')

    # 👥 Пользователи
    async def create_user(self, user_data: Dict) -> Dict:
        """Создание нового пользователя"""
        return await self.make_request('POST', 'users', json=user_data)

    async def search_users(self, search_params: Dict) -> Dict:
        """Поиск пользователей"""
        return await self.make_request('GET', 'users', params=search_params)

    async def get_user_info(self, user_id: int) -> Dict:
        """Получение информации о пользователе"""
        return await self.make_request('GET', f'users/{user_id}')

    async def get_user_balance(self, user_id: int) -> Dict:
        """Получение баланса пользователя"""
        return await self.make_request('GET', f'users/{user_id}/balance')

    async def update_user(self, user_id: int, user_data: Dict) -> Dict:
        """Обновление информации о пользователе"""
        return await self.make_request('POST', f'users/{user_id}', json=user_data)

    async def delete_user(self, user_id: int) -> None:
        """Удаление пользователя"""
        await self.make_request('DELETE', f'users/{user_id}')

    # 💰 Платежи
    async def get_payments(self, params: Dict = None) -> Dict:
        """Получение списка платежей"""
        return await self.make_request('GET', 'payments', params=params)

    async def create_payment(self, payment_data: Dict) -> Dict:
        """Создание платежа"""
        return await self.make_request('POST', 'payments', json=payment_data)

    async def get_payment_info(self, payment_id: int) -> Dict:
        """Получение информации о платеже"""
        return await self.make_request('GET', f'payments/{payment_id}')

    # 📅 Занятия и расписание
    async def get_lessons(self, params: Dict = None) -> Dict:
        """Получение списка занятий"""
        return await self.make_request('GET', 'lessons', params=params)

    async def get_lesson_info(self, lesson_id: int) -> Dict:
        """Получение информации о занятии"""
        return await self.make_request('GET', f'lessons/{lesson_id}')

    async def get_lesson_records(self, params: Dict = None) -> Dict:
        """Получение записей на занятия"""
        return await self.make_request('GET', 'lessonRecords', params=params)

    async def create_lesson_record(self, record_data: Dict) -> Dict:
        """Создание записи на занятие"""
        return await self.make_request('POST', 'lessonRecords', json=record_data)

    async def delete_lesson_record(self, record_id: int) -> None:
        """Удаление записи на занятие"""
        await self.make_request('DELETE', f'lessonRecords/{record_id}')

    # 📊 Группы и курсы
    async def get_classes(self) -> Dict:
        """Получение списка групп"""
        return await self.make_request('GET', 'classes')

    async def get_class_info(self, class_id: int) -> Dict:
        """Получение информации о группе"""
        return await self.make_request('GET', f'classes/{class_id}')

    # 📝 Заявки
    async def get_joins(self, params: Dict = None) -> Dict:
        """Получение списка заявок"""
        return await self.make_request('GET', 'joins', params=params)

    async def create_join(self, join_data: Dict) -> Dict:
        """Создание заявки"""
        return await self.make_request('POST', 'joins', json=join_data)

    async def update_join_status(self, join_id: int, status_data: Dict) -> None:
        """Обновление статуса заявки"""
        await self.make_request('POST', f'joins/{join_id}/status', json=status_data)

    # 🔔 Уведомления
    async def get_user_comments(self, params: Dict = None) -> Dict:
        """Получение комментариев пользователей"""
        return await self.make_request('GET', 'userComments', params=params)

    async def create_user_comment(self, comment_data: Dict) -> Dict:
        """Создание комментария"""
        return await self.make_request('POST', 'userComments', json=comment_data)

    # 📈 Отчеты
    async def get_user_subscriptions(self, params: Dict = None) -> Dict:
        """Получение абонементов пользователей"""
        return await self.make_request('GET', 'userSubscriptions', params=params)

    async def get_client_statuses(self) -> Dict:
        """Получение статусов клиентов"""
        return await self.make_request('GET', 'clientStatuses')

    async def get_join_statuses(self) -> Dict:
        """Получение статусов заявок"""
        return await self.make_request('GET', 'joinStatuses')


# Глобальный экземпляр API
moyklass_api = MoyklassAPI()