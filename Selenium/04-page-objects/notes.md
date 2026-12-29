---
title: Page objects and components
priority: 1
jd: Selenium, Automation framework design, OOP and design patterns
---
## Keywords to say
one class per page or component · locators in one place · methods named after user actions · no assertions in the page · returns the next page · components by composition · wait inside the page · no `WebElement` to the outside · screenplay

## 30-second answer
A page object hides **how** a page works behind methods that say **what** a user does: `login(user)`, `add_to_cart("Pen")`. Locators and waits are in one place, so a changed button costs one line and not fifty tests. Parts that appear on several pages, such as header, table or product card, are **components**, which a page contains. Pages do not contain test assertions: the page gives information, the test decides whether it is right.

## Learn
### Base, component and two pages
{{code: pages.py#pages}}

### How a test reads
{{code: pages.py#use}}

### Rules I follow
1. A test never sees a locator, a wait or an element.
2. Methods have names from the business, not `click_button_3`.
3. An action that leads to another page returns that page.
4. A small base class with wait helpers, and **components** for everything shared.
5. Preparation by API, only the behaviour under test by UI.

## Interview questions
### Why the page object model?
Less repetition, readable tests, one place to change. Without it, each redesign breaks many tests in the same way.

### Should page objects contain assertions?
Not about the result of a test. A check that the page is really loaded, in the constructor or `open`, is fine: it gives a clear failure early. Everything else belongs in the test.

### What is Page Factory?
A helper in Java: `@FindBy` fields are filled by `PageFactory.initElements`, and elements are searched when they are used. Many teams avoid it now, because it hides when the search happens and offers nothing for waits. Plain `By` fields are clearer.

### What do you do with a page with 80 elements?
Split it into components by region: header, filter, table, dialog. The page only combines them. Nobody needs 80 elements in one test.

### Page object or screenplay pattern?
In **screenplay** an actor performs tasks and asks questions. It scales for large suites with many roles, with more classes and more to learn. For most teams, pages plus components plus a few flow functions are enough.

### How do you avoid duplicate flows such as "log in, add, pay"?
A flow function or fixture above the pages: `checkout_as(user, items)`. For preparation, the API does it, which is faster and more stable.

### How do you handle the same page on mobile and desktop?
Same interface, two implementations or two sets of locators, chosen by a factory from the configuration. The test stays the same.

### When is a page object too much?
For a script with three steps or for a component test. Start when a second test needs the same page.

## Traps
- Returning `WebElement`: the test gets stale elements and depends on the DOM.
- One huge `BasePage` that everything inherits from.
- `sleep` hidden in a page method: it now slows down every test.
- Methods with boolean flags: `login(user, True, False)`.

## Lead angle
When I review a framework, I open one test and read it aloud to a product person. If they understand it, the abstraction is right. If I see locators or waits, it is too low. If I see `do_everything()`, it is too high.
