import requests
import json


def test_moyklass_api():
    api_key = "01FCX6fFOF5UWCwhd9z4ivBWLsQL1dH5yRb4tZIbXTicpPf0Q002"
    url = "https://api.moyklass.com/v1/company/auth/accessToken"

    headers = {
        "Content-Type": "application/json"
    }

    data = {
        "apiKey": api_key
    }

    try:
        response = requests.post(url, headers=headers, json=data, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")

        if response.status_code == 200:
            result = response.json()
            if 'accessToken' in result:
                print("✅ Токен успешно получен!")
                return True
            else:
                print("❌ Токен не найден в ответе")
                return False
        else:
            print(f"❌ Ошибка API: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ Ошибка при запросе: {str(e)}")
        return False


if __name__ == "__main__":
    test_moyklass_api()