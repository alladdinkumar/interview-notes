import sys
import tempfile
from pathlib import Path

from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from practice import shop  # noqa: E402

with shop("/playground") as driver, tempfile.TemporaryDirectory() as folder:
    wait = WebDriverWait(driver, 10)

    # @@ frames
    wait.until(EC.frame_to_be_available_and_switch_to_it((By.CSS_SELECTOR, "iframe[title=payment]")))
    pay = driver.find_element(By.TAG_NAME, "button")
    pay.click()
    assert pay.text == "Paid"
    driver.switch_to.default_content()                      # do not forget the way back

    host = driver.find_element(By.TAG_NAME, "user-card")
    follow = host.shadow_root.find_element(By.CSS_SELECTOR, "button")   # CSS only, no XPath
    follow.click()
    assert follow.text == "Following"

    # @@ windows
    driver.find_element(By.ID, "ask").click()
    dialog = wait.until(EC.alert_is_present())
    assert dialog.text == "Delete the order?"
    dialog.dismiss()                                        # accept() would delete
    assert driver.find_element(By.ID, "answer").text == "kept"

    first = driver.current_window_handle
    driver.find_element(By.LINK_TEXT, "Open login").click()
    wait.until(EC.number_of_windows_to_be(2))
    driver.switch_to.window(next(w for w in driver.window_handles if w != first))
    wait.until(EC.title_is("Log in"))
    driver.close()
    driver.switch_to.window(first)                          # the driver does not go back by itself

    # @@ inputs
    report = Path(folder) / "report.txt"
    report.write_text("ok", encoding="utf-8")
    driver.find_element(By.CSS_SELECTOR, "input[type=file]").send_keys(str(report))     # no dialog
    assert driver.find_element(By.ID, "file").text == "report.txt"

    Select(driver.find_element(By.TAG_NAME, "select")).select_by_visible_text("Pune")

    ActionChains(driver).move_to_element(driver.find_element(By.CSS_SELECTOR, ".menu span")).perform()
    wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Orders"))).click()

    source, target = driver.find_element(By.ID, "from"), driver.find_element(By.ID, "to")
    ActionChains(driver).drag_and_drop(source, target).perform()
    wait.until(EC.text_to_be_present_in_element((By.ID, "to"), "Dropped"))
    # @@ end
    assert driver.current_url.endswith("#orders") and wait.until(EC.element_to_be_clickable((By.ID, "late"))).text == "Ready"

    # @@ bidi
    messages, errors = [], []
    driver.script.add_console_message_handler(messages.append)          # needs options.enable_bidi = True
    driver.script.add_javascript_error_handler(errors.append)
    driver.execute_script("console.log('saved'); setTimeout(() => { throw new Error('boom') }, 0)")
    wait.until(lambda d: messages and errors)
    assert messages[0].text == "saved" and "boom" in errors[0].text
    # @@ end
