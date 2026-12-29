import sys
from pathlib import Path

import pytest
from selenium import webdriver

FOLDER = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FOLDER), str(FOLDER / "04-page-objects")]
import shop_site  # noqa: E402
from pages import ProductsPage  # noqa: E402


# @@ driver
def pytest_addoption(parser):
    parser.addoption("--ui-browser", default="chrome", choices=["chrome", "edge", "firefox"])
    parser.addoption("--with-window", action="store_true", help="show the browser window")
    parser.addoption("--grid-url", help="run on this grid, not on this computer")
    parser.addoption("--shop-url", help="test this address, not the built-in shop")


@pytest.fixture(scope="session")
def base_url(request):
    if given := request.config.getoption("--shop-url"):
        yield given
    else:
        address, stop = shop_site.start()
        yield address
        stop()


@pytest.fixture
def driver(request):
    get = request.config.getoption
    options = {"chrome": webdriver.ChromeOptions, "edge": webdriver.EdgeOptions,
               "firefox": webdriver.FirefoxOptions}[get("--ui-browser")]()
    if not get("--with-window"):
        options.add_argument("-headless" if get("--ui-browser") == "firefox" else "--headless=new")
    if get("--ui-browser") != "firefox":        # a warning about leaked passwords would swallow a click
        options.add_experimental_option("prefs", {"profile.password_manager_leak_detection": False})
    if grid := get("--grid-url"):
        driver = webdriver.Remote(grid, options=options)        # the only difference for a grid
    else:
        driver = {"chrome": webdriver.Chrome, "edge": webdriver.Edge,
                  "firefox": webdriver.Firefox}[get("--ui-browser")](options=options)
    driver.set_window_size(1280, 900)
    yield driver
    driver.quit()


@pytest.fixture
def products_page(driver, base_url):            # logged in without the form
    driver.get(base_url)
    driver.add_cookie({"name": "session", "value": "ok"})
    return ProductsPage.open(driver, base_url)


# @@ evidence
@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield
    driver = getattr(item, "funcargs", {}).get("driver")
    if report.failed and driver:                # runs before the fixture calls quit()
        folder = Path(item.config.rootpath) / "reports"
        folder.mkdir(exist_ok=True)
        name = "".join(c if c.isalnum() else "_" for c in item.name)
        driver.save_screenshot(str(folder / f"{name}.png"))
        (folder / f"{name}.html").write_text(driver.page_source, encoding="utf-8")
        report.sections.append(("browser", f"{driver.current_url}\nsaved: reports/{name}.png and .html"))
    return report
# @@ end
