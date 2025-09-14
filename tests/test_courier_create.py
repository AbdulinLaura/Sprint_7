import pytest
import requests
from helpers import BASE_URL, register_new_courier_and_return_login_password, generate_random_string
import allure


@allure.feature("Курьер")
@allure.story("Создание курьера")
class TestCourierCreate:

    @allure.title("Успешное создание курьера → 201 и ok=true")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_courier_success(self):
        payload = {
            "login": generate_random_string(10),
            "password": generate_random_string(10),
            "firstName": generate_random_string(10)
        }
        resp = requests.post(f"{BASE_URL}/courier", data=payload)
        assert resp.status_code == 201
        assert resp.json().get(
            "ok") is True  # я уже проверяю тест успешный запрос возвращает {"ok":true} в рамках этого тест

    @allure.title("Повторное создание с тем же логином → ошибка 409")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_same_courier_twice_fails(self, courier):
        login, password, first_name = register_new_courier_and_return_login_password()
        assert login and password and first_name

        # повторное создание теми же данными
        resp = requests.post(f"{BASE_URL}/courier",
                             data={"login": login, "password": password, "firstName": first_name})
        assert resp.status_code == 409
        assert "message" in resp.json()

    @allure.title("Создание курьера только с обязательными полями → 201 и ok=true")
    @allure.severity(allure.severity_level.NORMAL)
    def test_create_courier_with_required_fields(self):
        payload = {
            "login": generate_random_string(10),
            "password": generate_random_string(10)
        }
        resp = requests.post(f"{BASE_URL}/courier", data=payload)
        assert resp.status_code == 201
        assert resp.json().get("ok") is True

    @pytest.mark.parametrize(
        "payload",
        [
            pytest.param({"login": "l"}),
            pytest.param({"password": "p"}),
        ],
    )
    @allure.title("Ошибка при отсутствии обязательного поля (payload={payload})")
    @allure.severity(allure.severity_level.NORMAL)
    def test_create_courier_missing_required_fields(self, payload):
        resp = requests.post(f"{BASE_URL}/courier", data=payload)
        assert resp.status_code in (400, 422)
        body = resp.json()
        assert body.get("message") == "Недостаточно данных для создания учетной записи"

    @allure.title("Создание с уже существующим логином → 409 и сообщение об ошибке")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_courier_with_existing_login_returns_error(self, courier):
        resp = requests.post(
            f"{BASE_URL}/courier",
            data={"login": courier["login"], "password": "another_pwd", "firstName": "AnotherName"}
        )

        # Ожидаем ошибку (обычно 409, но некоторые стенды могут отдавать 400)
        assert resp.status_code == 409, f"Ожидали 409, получили {resp.status_code}: {resp.text}"

        body = resp.json()
        assert body.get("message") == "Этот логин уже используется. Попробуйте другой."
