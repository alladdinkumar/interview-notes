---
title: Locators
priority: 1
jd: Selenium
---
## Keywords to say
stable, unique, meaningful · test ID first · CSS for most · XPath for text and for going up · relative, never absolute · `normalize-space()` · `following-sibling`, `ancestor` · locate inside a parent · relative locators · agree on test IDs with developers

## 30-second answer
A good locator is **unique, stable and says what it means**. My order: a `data-testid` agreed with the developers, then an `id` or `name` that is not generated, then a short CSS selector, and XPath when I need the **text** or have to go **up** in the tree. I never use absolute XPath or positions such as the third `div`. For lists I first find the card with the right name, and then search **inside** it.

## Learn
### The same element in five ways
{{code: locators.py#ways}}

### CSS and XPath side by side
| Wanted | CSS | XPath |
|---|---|---|
| Attribute | `input[name='email']` | `//input[@name='email']` |
| Starts with | `[id^='order-']` | `//*[starts-with(@id,'order-')]` |
| Contains | `[class*='error']` | `//*[contains(@class,'error')]` |
| Child, descendant | `ul > li`, `ul li` | `//ul/li`, `//ul//li` |
| Next neighbour | `h3 + span` | `//h3/following-sibling::span[1]` |
| By text | not possible | `//button[normalize-space()='Log in']` |
| Parent | `li:has(h3)` | `//h3/..`, `//h3/ancestor::li` |
| Not | `button:not([disabled])` | `//button[not(@disabled)]` |
| Second | `li:nth-of-type(2)` | `(//li)[2]` |

### Inside a card
{{code: locators.py#card}}

### Relative locators
{{code: locators.py#relative}}

They use the position on the screen. Practical for demos, but they depend on the window size.

## Interview questions
### Which locators does Selenium have?
ID, name, class name, tag name, link text, partial link text, CSS selector and XPath, plus relative locators since version 4. Internally most become CSS.

### CSS or XPath?
Speed is nearly the same today. CSS is shorter and known to front-end developers. XPath can go **up**, search by **text** and express conditions. So CSS by default, XPath when CSS cannot do it.

### Absolute or relative XPath?
`/html/body/div[2]/form/input[1]` breaks at each layout change. `//form//input[@name='email']` starts anywhere and describes the element.

### How do you handle an element whose ID changes at each load?
Use the part that stays, `starts-with(@id,'order-')`, another attribute, the label, or a stable parent. Best: ask for a `data-testid`. It is a five-minute change for a developer and saves hours.

### What is the difference between `/` and `//`?
`/` goes to direct children, `//` to all descendants. Trap: inside an element `//button` searches the **entire document**. You need `.//button`.

### `find_element` or `find_elements`?
The first returns one element or raises `NoSuchElementException`. The second returns a list, which may be empty. To check that something is absent, wait for invisibility rather than count at once.

### What does `(//li)[2]` mean compared with `//li[2]`?
`(//li)[2]` is the second `li` of the document. `//li[2]` is every `li` that is second within its parent, which can be many.

### How do you find a cell in a table by row and column name?
`//tr[td[1][normalize-space()='Pen']]/td[3]`. For more than one table, write a small table component that reads the header and returns dictionaries.

### How do you locate SVG elements?
They have their own namespace, so XPath needs `//*[local-name()='svg']`. CSS works normally: `svg path`.

### How do you check a locator before using it?
In the browser console: `$$('css')` or `$x('xpath')`. Look at the number of hits: it must be one.

### Two elements match. What happens?
Selenium silently takes the **first** one. That is a source of wrong tests. Playwright would raise an error here. In a page object you can check the number yourself.

## Traps
- `By.CLASS_NAME, "btn primary"`: two classes are not allowed. CSS: `.btn.primary`.
- Generated classes, such as `css-1x2y3z`, change with each build.
- `contains(@class,'active')` also matches `inactive`.
- Visible text as a locator in an application with several languages.

## Lead angle
Make test IDs part of the **definition of done** for new screens. As a lead I once turned "the tests are flaky" into a list: 40% of failures came from locators bound to layout. Use such a number from your own project if you have one, because it convinces product owners.
