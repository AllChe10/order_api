import asyncio
import sys
import pytest
from dotenv import load_dotenv
from pathlib import Path
import psycopg
import os


env_file = Path(__file__).parent / ".env.test"
loaded = load_dotenv(env_file, override=True)
if not loaded:
    raise RuntimeError(f"Не загружены переменные из {env_file}")

from fastapi.testclient import TestClient
from main import app

client_options = {}
if sys.platform == "win32":
    client_options["backend_options"] = {"loop_factory": asyncio.SelectorEventLoop}


@pytest.fixture
def client():
    with TestClient(app, **client_options) as c:
        yield c


@pytest.fixture
def order_payload():
    return {"title": "Заказ для автотеста", "price": "99.90"}


@pytest.fixture
def created_order(client, order_payload):
    response = client.post("/orders", json=order_payload)
    assert response.status_code == 201
    order = response.json()
    yield order
    with psycopg.connect(os.environ["DATABASE"]) as conn:
        conn.execute("DELETE FROM orders WHERE id = %s", (order["id"],))
