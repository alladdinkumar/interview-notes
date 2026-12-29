import sys
from pathlib import Path

from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.relative_locator import locate_with
from selenium.webdriver.support.ui import WebDriverWait

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from practice import shop  # noqa: E402

with shop() as driver:
    # @@ ways
    ways = [
        (By.NAME, "email"),
        (By.CSS_SELECTOR, "input[type='email']"),
        (By.CSS_SELECTOR, "form label:first-of-type input"),
        (By.XPATH, "//label[contains(normalize-space(),'Email')]//input"),      # by its label
        (By.XPATH, "//button[normalize-space()='Log in']/ancestor::form//input[@name='email']"),
    ]
    # @@ end
    found = {driver.find_element(*way).id for way in ways}
    assert len(found) == 1, "all five must give the same element"

    # @@ relative
    email = driver.find_element(By.NAME, "email")
    password = driver.find_element(locate_with(By.TAG_NAME, "input").below(email))
    # @@ end
    assert password.get_attribute("name") == "password"

with shop("/products", logged_in=True) as driver:
    WebDriverWait(driver, 10).until(lambda d: d.find_elements(By.CSS_SELECTOR, ".product"))

    # @@ card
    def card(name):
        return driver.find_element(By.XPATH, f"//li[contains(@class,'product')][h3[normalize-space()='{name}']]")

    pen = card("Pen")
    price = pen.find_element(By.CSS_SELECTOR, ".price").text        # searches only inside the card
    button = pen.find_element(By.XPATH, ".//button")                # the dot matters
    # @@ end
    assert price == "₹40" and button.text == "Add to cart"
    first = pen.find_element(By.XPATH, "//button")                  # without the dot: the first of the page
    assert first.id != button.id
    try:
        card("Note")                                                # exact name, so "Notebook" does not match
        raise SystemExit("must not be found")
    except NoSuchElementException:
        pass
