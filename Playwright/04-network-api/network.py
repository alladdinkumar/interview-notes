import sys
import time
from pathlib import Path

from playwright.sync_api import expect

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from practice import shop  # noqa: E402

with shop("/", logged_in=True) as page:
    products = page.get_by_role("listitem")

    # @@ route
    # 1. Our own answer: a very long name and an attack in the text
    page.route("**/api/products*", lambda route: route.fulfill(
        json=[{"id": 9, "name": "x" * 200, "price": 0}]))
    page.goto("/products")
    expect(products).to_have_count(1)

    # 2. The real answer, changed
    def twice_as_expensive(route):
        answer = route.fetch()
        route.fulfill(response=answer, json=[{**p, "price": p["price"] * 2} for p in answer.json()])

    page.route("**/api/products*", twice_as_expensive)          # the last registered route wins
    page.reload()
    expect(products.first).to_contain_text("₹500")

    # 3. No network at all: the page must not show an endless spinner
    page.unroute_all()
    page.route("**/api/products*", lambda route: route.abort("connectionfailed"))
    page.reload()
    spinner = page.get_by_text("Loading")
    expect(spinner).to_be_visible()
    # @@ end
    time.sleep(0.5)
    print("defect of the practice shop: endless spinner =", spinner.is_visible())
    page.unroute_all()

    # @@ response
    with page.expect_response("**/api/products*") as info:      # start waiting BEFORE the action
        page.reload()
    answer = info.value
    assert answer.status == 200 and len(answer.json()) == 4
    # @@ end

    # @@ api
    api = page.context.request                                  # same cookies as the page
    names = [p["name"] for p in api.get("/api/products").json()]
    expect(products.get_by_role("heading")).to_have_text(names)     # UI shows what the API says
    # @@ end
    anonymous = page.context.browser.new_context(base_url=page.url)
    assert anonymous.request.get("/api/products").status == 401
