import sys

import pytest
from selenium.webdriver.common.by import By


# @@ tests
@pytest.mark.smoke
def test_login_and_buy(driver, base_url):
    from pages import LoginPage

    products = LoginPage.open(driver, base_url).login("asha@example.com", "secret")
    products.add_to_cart("Pen")
    assert products.cart_count() == 1


@pytest.mark.parametrize("email, password", [
    pytest.param("asha@example.com", "wrong", id="wrong password"),
    pytest.param("nobody@example.com", "secret", id="unknown user"),
])
def test_login_refused(driver, base_url, email, password):
    from pages import LoginPage

    message = LoginPage.open(driver, base_url).login_expecting_error(email, password)
    assert message == "Wrong email or password"         # the same text: do not reveal which one


def test_search(products_page):
    names = [card.name for card in products_page.search("n").cards()]
    assert names == ["Pen", "Notebook"]


def test_products_need_a_login(driver, base_url):
    driver.get(base_url + "/products")
    assert driver.find_element(By.TAG_NAME, "h1").text == "Log in"
# @@ end


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider", "-W", "ignore::pytest.PytestUnknownMarkWarning", *sys.argv[1:]]))
