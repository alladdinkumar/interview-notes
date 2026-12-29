import re
import sys
from pathlib import Path

from playwright.sync_api import Error, expect

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from practice import shop  # noqa: E402

with shop() as page:
    # @@ locators
    page.get_by_label("Email").fill("asha@example.com")
    page.get_by_label("Password").fill("secret")
    page.get_by_role("button", name="Log in").click()           # waits until it can be clicked

    product = page.get_by_role("listitem")                      # nothing is searched yet
    pen = product.filter(has=page.get_by_role("heading", name="Pen"))
    pen.get_by_role("button", name="Add to cart").click()       # waits for the slow list

    # @@ assertions
    expect(page.get_by_test_id("cart-count")).to_have_text("1")         # repeats until true
    expect(product).to_have_count(4)
    expect(page).to_have_url(re.compile(r"/products$"))
    expect(pen.locator(".price")).to_have_text("₹40")

    page.get_by_role("searchbox").fill("n")                     # the list is drawn again
    expect(product.get_by_role("heading")).to_have_text(["Pen", "Notebook"])    # no stale element
    # @@ end

    try:
        product.get_by_role("button", name="Add to cart").click(timeout=2000)
        raise SystemExit("two buttons match, so this must fail")
    except Error as e:
        assert "strict mode violation" in str(e)

    page.goto("/playground")
    page.locator("#late").click()                               # disabled at first: click waits
    page.frame_locator("iframe[title=payment]").get_by_role("button", name="Pay").click()
    expect(page.frame_locator("iframe[title=payment]").get_by_role("button")).to_have_text("Paid")
    page.get_by_role("button", name="Follow").click()           # inside the shadow DOM
    expect(page.get_by_role("button", name="Following")).to_be_visible()
    page.on("dialog", lambda d: d.accept())                     # listen BEFORE the click
    page.get_by_role("button", name="Delete").click()
    expect(page.locator("#answer")).to_have_text("deleted")
    page.get_by_label("City").select_option("Pune")
    page.locator("#from").drag_to(page.locator("#to"))
    expect(page.locator("#to")).to_have_text("Dropped")
    with page.context.expect_page() as new:
        page.get_by_role("link", name="Open login").click()
    expect(new.value).to_have_title("Log in")
