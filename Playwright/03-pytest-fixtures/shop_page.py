from playwright.sync_api import Page, expect


# @@ page
class ShopPage:
    def __init__(self, page: Page):
        self.page = page
        self.products = page.get_by_role("listitem")            # only descriptions
        self.search_field = page.get_by_role("searchbox", name="Search")
        self.cart_count = page.get_by_test_id("cart-count")

    def open(self):
        self.page.goto("/products")
        expect(self.products.first).to_be_visible()
        return self

    def product(self, name):
        return self.products.filter(has=self.page.get_by_role("heading", name=name, exact=True))

    def add(self, name):
        self.product(name).get_by_role("button", name="Add to cart").click()
        return self
# @@ end
