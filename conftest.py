import pytest
import requests
from helpers import BASE_URL, register_new_courier_and_return_login_password


@pytest.fixture
def courier():
    """
    Создаёт курьера перед тестом и удаляет его после.
    Возвращает словарь с login, password, firstName, id.
    """
    # setup: создать курьера
    creds = register_new_courier_and_return_login_password()
    assert creds, "Не удалось создать курьера через helpers"
    login, password, first_name = creds

    # залогиниться и получить id для teardown
    resp = requests.post(f"{BASE_URL}/courier/login", json={"login": login, "password": password})
    assert resp.status_code == 200, f"Логин созданного курьера упал: {resp.status_code} {resp.text}"
    cid = resp.json().get("id")
    assert cid, f"В ответе на логин нет id: {resp.text}"

    data = {"login": login, "password": password, "firstName": first_name, "id": cid}
    yield data

    # teardown: удалить курьера
    requests.delete(f"{BASE_URL}/courier/{cid}")
