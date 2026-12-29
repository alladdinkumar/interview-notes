---
title: Accessibility testing
priority: 3
jd: Accessibility, Test case design, Shift-left / shift-right
---
## Keywords to say
WCAG 2.2, levels A, AA, AAA · perceivable, operable, understandable, robust · keyboard only · visible focus, order of focus · name, role, value · alternative text · contrast 4.5 to 1 · screen reader: NVDA, JAWS, VoiceOver, TalkBack · axe-core · semantic HTML before ARIA · tools find only a part · European Accessibility Act

## 30-second answer
Accessible means that people with a disability can use the product, too: without a mouse, with a screen reader, with large text, without hearing. The standard is **WCAG**, currently 2.2, and the usual goal is **level AA**. I work in three layers. **Automatic** with axe-core in the pipeline, which finds missing labels and poor contrast, but only about a third to a half of all problems. **By hand** with the keyboard and a screen reader for the most important journeys. And **with real users** if possible. In the EU it has been law for many products since June 2025, so it belongs in the definition of done and not at the end.

## Learn
### What the tool can check: two rules built by hand
{{code: a11y_check.py#contrast}}

{{code: a11y_check.py#labels}}

### In a Playwright test (needs a browser and the package `axe-playwright-python`, not run here)
```python
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import expect

def test_login_page_has_no_accessibility_errors(page):
    page.goto("/login")
    result = Axe().run(page)
    assert result.violations_count == 0, result.generate_report()

def test_login_works_with_the_keyboard_only(page):
    page.goto("/login")
    page.keyboard.press("Tab")
    expect(page.get_by_label("E-mail")).to_be_focused()
    page.keyboard.type("asha@example.com")
    page.keyboard.press("Tab")
    page.keyboard.type("secret")
    page.keyboard.press("Enter")
    expect(page.get_by_role("heading", name="Welcome")).to_be_visible()
```

### By hand in 15 minutes
1. Put the mouse away. Reach everything with Tab, Shift+Tab, Enter, Space, arrows, Esc?
2. Always see where the focus is? No trap in the dialog? After closing, back to the button?
3. Zoom to 200 and 400 per cent: nothing cut off, no scrolling in two directions?
4. Screen reader: does every field say its name, role and state? Are errors read aloud?
5. Is information given only by colour? Moving content: can it be stopped?

### New in WCAG 2.2 (level A and AA)
| Criterion | In short |
|---|---|
| Focus not obscured | a fixed header must not cover the focused element |
| Dragging movements | dragging also possible with simple clicks |
| Target size | at least 24 × 24 CSS pixels, or enough distance |
| Consistent help | help always in the same place |
| Redundant entry | do not ask for the same information twice |
| Accessible authentication | no memory test or puzzle, pasting a password must be allowed |

## Interview questions
### What is WCAG, and what do the levels mean?
Guidelines of the W3C with testable criteria. A: minimum. AA: usual goal and basis of most laws. AAA: highest, rarely required for a complete site.

### What are the four principles?
Perceivable, operable, understandable, robust.

### How much do automatic tools find?
Depending on the study, about 30 to 57 per cent. A tool sees that `alt` exists, but not whether the text is right. "0 errors" does not mean accessible.

### What do you test first with little time?
The main journey (login, search, payment) with the keyboard only, then axe on each of its pages, then a screen reader on forms and error messages.

### What is ARIA, and when do you use it?
Attributes that give assistive technology a role, name and state. First rule: do not use it if there is a suitable HTML element. A real `<button>` has keyboard and role built in, a `<div role="button">` has not.

### What contrast is needed?
4.5 to 1 for normal text, 3 to 1 for large text (from 24 px, or bold from about 18.7 px) and for controls and graphics.

### When is `alt=""` right?
For decoration, so that the screen reader skips it. A missing attribute is an error: then many read the file name aloud.

### Does a test with a screen reader replace the keyboard test?
No. Screen readers have their own keys and can trigger things that do not work with the keyboard alone.

### How does accessibility relate to stable test automation?
Directly: `get_by_role` and `get_by_label` use the same information as a screen reader. If your test cannot find the button by its role, neither can a blind person.

### How do you bring it into a team that never did it?
Measure the start, block only **new** errors in the pipeline, repair the main journeys first, fix shared components once for all, short training, one responsible person per team.

### What does the law require?
EU: the European Accessibility Act has applied to many products and services since 28 June 2025, for example online shops, banking, e-books. The technical standard is EN 301 549, which builds on WCAG. For details ask the legal department, not the tester.

### How do you rate the severity of such an error?
By effect: prevents completing a task (no keyboard access to "Pay") = critical. Makes it harder = medium. Same scale as other defects, otherwise they remain lying around.

### How do you test on mobile?
VoiceOver on iOS, TalkBack on Android, large system font, both orientations, target size. Automatic: Accessibility Scanner, Espresso checks, Xcode audit.

## Traps
- "We install a plug-in (overlay) and are finished."
- Testing only at the end of the project.
- Removing the focus outline because it looks untidy.

## Lead angle
Put it as quality and risk, not as charity: legal risk, larger market, more stable tests. And a figure you can follow up: number of open errors per main journey, new ones per release.
