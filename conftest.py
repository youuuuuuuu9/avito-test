import os
import random
import time
import uuid
import pytest

BASE_URL = os.getenv("HOST", "https://qa-internship.avito.com")


def gen_seller_id():
    return random.randint(111_111, 999_999)


def gen_name(prefix="test-item"):
    return f"{prefix}-{int(time.time() * 1000)}-{uuid.uuid4().hex[:6]}"


@pytest.fixture(scope="session")
def base_url():
    return BASE_URL


@pytest.fixture()
def seller_id():
    return gen_seller_id()


@pytest.fixture()
def gen_stats():
    return {"likes": random.randint(1, 100_000),
            "viewCount": random.randint(1, 100_000),
            "contacts": random.randint(1, 100_000)}


@pytest.fixture()
def valid_payload(seller_id, gen_stats):
    # Важно: как в Postman — sellerID, без блока statistics
    return {
        "sellerID": seller_id,
        "name": gen_name(),
        "price": random.randint(1, 100_000),
        "statistics": gen_stats
    }
