import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Selenium"))
import shop_site  # noqa: E402
from shop_page import ShopPage  # noqa: E402


# @@ fixtures
@pytest.fixture(scope="session")
def base_url():                                 # the plugin uses it for page.goto("/...")
    address, stop = shop_site.start()
    yield address
    stop()


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    return {**browser_type_launch_args, "channel": "chrome"}


@pytest.fixture(scope="session")
def login_state(browser, base_url):             # once per worker, by API and not by the form
    context = browser.new_context(base_url=base_url)
    answer = context.request.post("/api/login", data={"email": "asha@example.com", "password": "secret"})
    assert answer.ok, answer.text()
    state = context.storage_state()
    context.close()
    return state


@pytest.fixture
def shop(new_context, login_state):             # a clean context for each test, already logged in
    page = new_context(storage_state=login_state, locale="en-IN").new_page()
    return ShopPage(page).open()
# @@ end
