import sys
import time
from pathlib import Path

from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from practice import shop  # noqa: E402

PRODUCT = (By.CSS_SELECTOR, ".product")
COUNT = (By.CSS_SELECTOR, "[data-testid='cart-count']")


# @@ custom
class number_of:
    """True when exactly n elements match. Finds them again at each attempt, so nothing gets stale."""

    def __init__(self, locator, n):
        self.locator, self.n = locator, n

    def __call__(self, driver):
        found = driver.find_elements(*self.locator)
        return found if len(found) == self.n else False


# @@ end
with shop("/products", logged_in=True) as driver:
    # @@ explicit
    wait = WebDriverWait(driver, timeout=10)                    # polls every 0.5 s
    wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, ".spinner")))
    button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-id='2'] button")))
    button.click()
    wait.until(EC.text_to_be_present_in_element(COUNT, "1"),    # the result a user sees
               message="the cart did not change")               # shown in the failure
    # @@ end

    # @@ stale
    old = driver.find_element(*PRODUCT)
    driver.find_element(By.NAME, "q").send_keys("note")         # the list is drawn again after 200 ms
    wait.until(EC.staleness_of(old))                            # a stale element can also be a signal
    try:
        old.click()
    except StaleElementReferenceException:
        old = driver.find_element(*PRODUCT)                     # find it again
    # @@ end
    assert old.find_element(By.TAG_NAME, "h3").text == "Notebook"
    driver.find_element(By.NAME, "q").clear()
    driver.find_element(By.NAME, "q").send_keys("n")
    names = [p.find_element(By.TAG_NAME, "h3").text for p in wait.until(number_of(PRODUCT, 2))]
    assert names == ["Pen", "Notebook"]

    start = time.perf_counter()
    try:
        WebDriverWait(driver, 1).until(number_of(PRODUCT, 99), "99 products expected")
        raise SystemExit("must time out")
    except TimeoutException as e:
        assert "99 products expected" in str(e) and time.perf_counter() - start < 5
