import asyncio
import sys
import pytest
from dotenv import load_dotenv
from pathlib import Path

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
