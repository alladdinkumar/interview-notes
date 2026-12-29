import sys
from pathlib import Path

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


# @@ pages
class Page:
    path = "/"
    ready = (By.TAG_NAME, "h1")                 # what must be visible before we go on

    def __init__(self, driver, timeout=10):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)
        self.wait.until(EC.visibility_of_element_located(self.ready), f"{type(self).__name__} did not load")

    @classmethod
    def open(cls, driver, base_url):
        driver.get(base_url + cls.path)
        return cls(driver)

    def visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator), f"not visible: {locator}")


class LoginPage(Page):
    ready = (By.CSS_SELECTOR, "form button")
    EMAIL, PASSWORD = (By.NAME, "email"), (By.NAME, "password")
    SUBMIT, ERROR = (By.CSS_SELECTOR, "button[type=submit]"), (By.CSS_SELECTOR, "[role=alert]")

    def _submit(self, email, password):
        for locator, text in ((self.EMAIL, email), (self.PASSWORD, password)):
            field = self.visible(locator)
            field.clear()
            field.send_keys(text)
        self.driver.find_element(*self.SUBMIT).click()

    def login(self, email, password):
        self._submit(email, password)
        return ProductsPage(self.driver)        # the next page, already loaded

    def login_expecting_error(self, email, password):
        self._submit(email, password)
        return self.visible(self.ERROR).text


class ProductCard:                              # a component: part of a page
    def __init__(self, root):
        self.root = root

    @property
    def name(self):
        return self.root.find_element(By.TAG_NAME, "h3").text

    @property
    def price(self):
        return int(self.root.find_element(By.CSS_SELECTOR, ".price").text.removeprefix("₹"))

    def add_to_cart(self):
        self.root.find_element(By.TAG_NAME, "button").click()


class ProductsPage(Page):
    path = "/products"
    ready = (By.CSS_SELECTOR, ".product")
    CART = (By.CSS_SELECTOR, "[data-testid='cart-count']")

    def cards(self):
        return [ProductCard(e) for e in self.driver.find_elements(*self.ready)]

    def add_to_cart(self, name):
        before = self.cart_count()
        next(c for c in self.cards() if c.name == name).add_to_cart()
        self.wait.until(lambda d: self.cart_count() == before + 1, "the cart did not change")
        return self

    def search(self, text):
        old = self.driver.find_element(*self.ready)
        self.driver.find_element(By.NAME, "q").send_keys(text)
        self.wait.until(EC.staleness_of(old))   # the list was drawn again
        return self

    def cart_count(self):
        return int(self.driver.find_element(*self.CART).text)
# @@ end


if __name__ == "__main__":
    from practice import shop

    with shop() as driver:
        # @@ use
        products = LoginPage(driver).login("asha@example.com", "secret")
        products.add_to_cart("Pen").add_to_cart("Book")
        assert products.cart_count() == 2
        assert [c.price for c in products.search("note").cards()] == [90]
        # @@ end
