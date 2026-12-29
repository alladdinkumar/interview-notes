import socket
import subprocess
import sys
import time
from pathlib import Path

import requests
from selenium.webdriver.common.selenium_manager import SeleniumManager

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import shop_site  # noqa: E402

with socket.socket() as s:                      # a free port for the driver
    s.bind(("127.0.0.1", 0))
    PORT = s.getsockname()[1]
DRIVER = f"http://127.0.0.1:{PORT}"


# @@ wire
def call(method, path, **body):
    answer = requests.request(method, DRIVER + path, json=body if method == "POST" else None, timeout=60)
    value = answer.json()["value"]
    if answer.status_code >= 400:
        raise RuntimeError(value["error"])      # for example "no such element"
    return value


def title_of(url):
    chrome = {"browserName": "chrome", "goog:chromeOptions": {"args": ["--headless=new"]}}
    session = call("POST", "/session", capabilities={"alwaysMatch": chrome})    # starts a browser
    base = f"/session/{session['sessionId']}"
    try:
        call("POST", base + "/url", url=url)                                    # driver.get
        found = call("POST", base + "/element", using="css selector", value="h1")   # find_element
        element = next(iter(found.values()))                                    # only an ID
        try:
            call("POST", base + "/element", using="css selector", value="#missing")
        except RuntimeError as e:
            print("error from the driver:", e)
        return call("GET", f"{base}/element/{element}/text")                    # element.text
    finally:
        call("DELETE", base)                                                    # driver.quit
# @@ end


if __name__ == "__main__":
    paths = SeleniumManager().binary_paths(["--browser", "chrome"])
    process = subprocess.Popen([paths["driver_path"], f"--port={PORT}"], stdout=subprocess.DEVNULL)
    address, stop = shop_site.start()
    try:
        for _ in range(100):
            try:
                if call("GET", "/status")["ready"]:
                    break
            except requests.ConnectionError:
                time.sleep(0.1)
        assert title_of(address) == "Log in"
    finally:
        process.terminate()
        process.wait(10)
        stop()
