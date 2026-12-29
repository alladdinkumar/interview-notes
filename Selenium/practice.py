"""Opens the practice shop in Chrome without a window. Used by the examples in this folder."""
import time
from contextlib import contextmanager

import shop_site
from selenium import webdriver


@contextmanager
def shop(page="/", logged_in=False):
    address, stop = shop_site.start()
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1280,900")
    options.enable_bidi = True                  # events from the browser, see topic 7
    options.unhandled_prompt_behavior = "ignore"        # otherwise BiDi closes dialogs by itself
    options.add_experimental_option("prefs", {"profile.password_manager_leak_detection": False})
    driver = webdriver.Chrome(options=options)
    try:
        driver.get(address)
        if logged_in:                           # skip the form: faster, and only the login test depends on it
            driver.add_cookie({"name": "session", "value": "ok"})
        driver.get(address + page)
        yield driver
    finally:
        driver.quit()                           # quit, not close: the driver process must end too
        stop()


if __name__ == "__main__":
    start = time.perf_counter()
    with shop() as driver:
        assert driver.title == "Log in"
    print(f"{time.perf_counter() - start:.1f} s for one browser")
