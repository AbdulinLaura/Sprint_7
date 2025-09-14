import allure
import pytest
import requests
from helpers import BASE_URL

@allure.feature("Заказ")
@allure.story("Создание заказа")
class TestOrdersCreate:
    @allure.title("Создание заказа с разными цветами возвращает track")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("colors", [
        ["BLACK"],
        ["GREY"],
        ["BLACK", "GREY"],
        None,
        []
    ])
    @pytest.fixture
    def test_create_order(self, colors):
        payload = {
            "firstName": "Ivan",
            "lastName": "Petrov",
            "address": "Москва, Тверская 1",
            "metroStation": 4,
            "phone": "+7 999 999 99 99",
            "rentTime": 5,
            "deliveryDate": "2025-09-20",
            "comment": "Автотест",
            "color": colors or []
        }
        resp = requests.post(f"{BASE_URL}/orders", json=payload)
        assert resp.status_code in (200, 201)
        assert resp.json().get("track") is not None
