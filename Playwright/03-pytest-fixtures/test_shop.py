import sys

import pytest
from playwright.sync_api import Page, expect


# @@ tests
def test_buy_two(shop):
    shop.add("Pen").add("Book")
    expect(shop.cart_count).to_have_text("2")


def test_search(shop):
    shop.search_field.fill("note")
    expect(shop.products).to_have_count(1)
    expect(shop.product("Notebook").locator(".price")).to_have_text("₹90")


@pytest.mark.parametrize("email, password", [("asha@example.com", "wrong"), ("nobody@example.com", "secret")])
def test_login_refused(page: Page, email, password):            # page: not logged in
    page.goto("/")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_role("alert")).to_have_text("Wrong email or password")
# @@ end


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider", *sys.argv[1:]]))
