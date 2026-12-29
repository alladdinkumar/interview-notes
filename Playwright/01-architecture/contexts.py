import sys
from pathlib import Path

from playwright.sync_api import expect

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from practice import shop  # noqa: E402

with shop() as page:
    browser, address = page.context.browser, page.url
    # @@ contexts
    buyer = browser.new_context(base_url=address, locale="en-IN", timezone_id="Asia/Kolkata")
    guest = browser.new_context(base_url=address, viewport={"width": 390, "height": 844})   # phone size

    buyer.request.post("/api/login", data={"email": "asha@example.com", "password": "secret"})
    buyer_page, guest_page = buyer.new_page(), guest.new_page()     # shares the cookies of its context
    buyer_page.goto("/products")
    guest_page.goto("/products")

    expect(buyer_page.get_by_role("heading", name="Products", exact=True)).to_be_visible()
    expect(guest_page.get_by_role("heading", name="Log in")).to_be_visible()    # sent to the login
    # @@ end
    assert buyer_page.evaluate("Intl.DateTimeFormat().resolvedOptions().timeZone") in ("Asia/Kolkata", "Asia/Calcutta")
    assert guest_page.evaluate("innerWidth") == 390
