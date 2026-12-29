"""Opens the practice shop (see the Selenium folder) in Chrome without a window, with Playwright."""
import sys
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Selenium"))
import shop_site  # noqa: E402


@contextmanager
def shop(path="/", logged_in=False):
    address, stop = shop_site.start()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")       # the installed Chrome, no download
        context = browser.new_context(base_url=address, viewport={"width": 1280, "height": 900})
        if logged_in:
            context.add_cookies([{"name": "session", "value": "ok", "url": address}])
        page = context.new_page()
        page.goto(path)
        try:
            yield page
        finally:
            browser.close()
            stop()


if __name__ == "__main__":
    with shop() as page:
        assert page.title() == "Log in"
