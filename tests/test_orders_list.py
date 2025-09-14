import allure
import requests
from helpers import BASE_URL

@allure.feature("Заказ")
@allure.story("Список заказов")
class TestOrdersList:
    @allure.title("Возвращается массив orders[] и код 200")
    @allure.severity(allure.severity_level.NORMAL)
    def test_orders_list(self):
        resp = requests.get(f"{BASE_URL}/orders")
        assert resp.status_code == 200
        body = resp.json()
        assert "orders" in body
        assert isinstance(body["orders"], list)