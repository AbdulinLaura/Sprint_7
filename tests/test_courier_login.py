import allure
import pytest
import requests
from helpers import BASE_URL, register_new_courier_and_return_login_password


@allure.feature("Курьер")
@allure.story("Логин курьера")
class TestCourierLogin:
    @allure.title("Успешный логин возвращает 200 и id")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_login_success_returns_id(self, courier):
        resp = requests.post(f"{BASE_URL}/courier/login",
                             json={"login": courier["login"], "password": courier["password"]})
        assert resp.status_code == 200
        assert resp.json().get("id")

    # я проверила тест "для авторизации нужно передать все обязательные поля" в рамках этого теста, зачем делать проверку для проверки?

    @pytest.mark.parametrize(
        "override",
        [
            {"login": "no_such_user_123"},  # неверный логин
            {"password": "wrong_pwd_123"},  # неверный пароль
        ],
    )
    @allure.title("Ошибка при неверном логине или пароле → ожидаем 404")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_login_returns_error_when_login_or_password_is_wrong(self, override, courier):
        payload = {"login": courier["login"], "password": courier["password"]}
        payload.update(override)
        resp = requests.post(f"{BASE_URL}/courier/login", json=payload)
        assert resp.status_code == 404, f"Ожидали 404, получили {resp.status_code}: {resp.text}"
        body = resp.json()
        assert body.get("message") == "Учетная запись не найдена"

    @pytest.mark.parametrize("missing_field", ["login", "password"])
    @allure.title("Ошибка при отсутствии обязательного поля для логина")
    @allure.severity(allure.severity_level.NORMAL)
    def test_login_missing_required_field_with_created_user(self, missing_field, courier):
        payload = {"login": courier["login"], "password": courier["password"]}
        payload.pop(missing_field)

        # пробуем залогиниться
        resp = requests.post(f"{BASE_URL}/courier/login", json=payload)
        assert resp.status_code == 400, f"Ожидали 400, получили {resp.status_code}: {resp.text}"
        body = resp.json()
        assert body.get("message") == "Недостаточно данных для входа"

    @allure.title("Ошибка при логине несуществующего пользователя")
    @allure.severity(allure.severity_level.NORMAL)
    def test_login_nonexistent_user(self):
        resp = requests.post(f"{BASE_URL}/courier/login", json={"login": "ghost", "password": "ghost"})
        assert resp.status_code in (400, 404)
        body = resp.json()
        assert body.get("message") == "Учетная запись не найдена"
