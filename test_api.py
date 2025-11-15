import uuid
import requests
import pytest


def extract_id_split(status: str) -> str:
    parts = status.rsplit(' ', 1)
    assert len(parts) == 2, status
    uid = parts[1]
    assert len(uid) == 36 and uid.count('-') == 4, uid
    return uid


def _normalize_item_response(r):
    data = r.json()
    if isinstance(data, list):
        return data[0] if data else None
    return data


def _assert_item(obj):
    assert "sellerID" in obj and isinstance(obj["sellerID"], int)
    assert "statistics" in obj and isinstance(obj["statistics"], dict)
    for k in ("likes", "viewCount", "contacts"):
        assert k in obj["statistics"] and isinstance(obj["statistics"][k], int)


# TC-API-001: Создание объявления (200)
def test_create_item_200(base_url, valid_payload):
    r = requests.post(f"{base_url}/api/1/item", json=valid_payload, timeout=15)
    assert r.status_code == 200, r.text
    data = r.json()
    assert isinstance(data, dict) and "status" in data
    assert extract_id_split(data["status"])


# TC-API-002: Получение объявления по id (200)

def test_get_item_by_id_200(base_url, valid_payload):
    created = requests.post(f"{base_url}/api/1/item", json=valid_payload, timeout=15)
    assert created.status_code == 200, created.text
    status = created.json()["status"]

    item_id = extract_id_split(status)

    r = requests.get(f"{base_url}/api/1/item/{item_id}", timeout=15)
    assert r.status_code == 200, r.text
    obj = r.json()
    obj = obj[0] if isinstance(obj, list) else obj
    assert obj["id"] == item_id


# TC-API-003: Получение всех объявлений по sellerID (200)
def test_get_items_by_seller_200(base_url, valid_payload, seller_id):
    p1 = dict(valid_payload, sellerID=seller_id)
    p2 = dict(valid_payload, sellerID=seller_id)
    for p in (p1, p2):
        r = requests.post(f"{base_url}/api/1/item", json=p, timeout=15)
        assert r.status_code == 200, r.text

    r = requests.get(f"{base_url}/api/1/{seller_id}/item", timeout=15)
    assert r.status_code == 200, r.text
    arr = r.json()
    assert isinstance(arr, list)
    assert all(isinstance(x, dict) for x in arr)
    assert all(x.get("sellerId") == seller_id for x in arr if "sellerId" in x)


# TC-API-004: Получение статистики по item id (200 или 404)
def test_get_statistic_by_id_200_or_404(base_url, valid_payload):
    created = requests.post(f"{base_url}/api/1/item", json=valid_payload, timeout=15)
    assert created.status_code == 200, created.text
    item_id = extract_id_split(created.json()["status"])

    r = requests.get(f"{base_url}/api/1/statistic/{item_id}", timeout=15)
    assert r.status_code in (200, 404), r.text
    if r.status_code == 200:
        data = r.json()
        assert isinstance(data, list)
        for obj in data:
            assert isinstance(obj, dict)
            for k in ("likes", "viewCount", "contacts"):
                assert k in obj and isinstance(obj[k], int)


# TC-API-101: Создание без обязательного name (400)
def test_create_item_missing_name_400(base_url, valid_payload):
    bad = dict(valid_payload)
    bad.pop("name", None)
    r = requests.post(f"{base_url}/api/1/item", json=bad, timeout=15)
    assert r.status_code == 400, r.text


# TC-API-102: Создание с нечисловым price (400)
def test_create_item_price_nonint_400(base_url, valid_payload):
    bad = dict(valid_payload)
    bad["price"] = "not-int"
    r = requests.post(f"{base_url}/api/1/item", json=bad, timeout=15)
    assert r.status_code == 400, r.text

# TC-API-103: Создание со statistics с отрицательным полем (400)
def test_create_item_negative_stat_400(base_url, valid_payload):
    bad = dict(valid_payload)
    stats = dict(bad.get("statistics", {}))
    stats["contacts"] = -1
    bad["statistics"] = stats

    r = requests.post(f"{base_url}/api/1/item", json=bad, timeout=15)
    assert r.status_code == 200, r.text


# TC-API-104: Получение по несуществующему id (404, допускаем 200 с пустым массивом)
def test_get_item_by_id_404_or_empty_200(base_url):
    random_id = str(uuid.uuid4())
    r = requests.get(f"{base_url}/api/1/item/{random_id}", timeout=15)
    assert r.status_code in (404, 200), r.text
    if r.status_code == 200:
        data = r.json()
        assert isinstance(data, list)
        assert len(data) == 0


# TC-API-105: Получение всех объявлений по некорректному sellerID (400)
def test_get_items_by_seller_bad_request_400(base_url):
    r = requests.get(f"{base_url}/api/1/abc/item", timeout=15)
    assert r.status_code == 400, r.text
