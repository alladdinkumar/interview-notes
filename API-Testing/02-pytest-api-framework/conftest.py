"""Fixtures: every test gets a signed-in client with its own user, so tests can run in parallel."""
import os
import uuid

import pytest

import shop_api
from client import ShopClient


# @@ fixtures
@pytest.fixture(scope="session")
def base_url():
    """A real environment when BASE_URL is set, otherwise a local copy on a free port."""
    if url := os.environ.get("BASE_URL"):
        yield url
        return
    server, url = shop_api.start()
    yield url
    server.shutdown()


@pytest.fixture
def new_client(base_url):
    return lambda: ShopClient(base_url).login(f"user-{uuid.uuid4().hex[:8]}")


@pytest.fixture
def shop(new_client):
    return new_client()
# @@ end
