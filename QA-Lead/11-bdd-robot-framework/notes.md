---
title: BDD, Cucumber and Robot Framework
priority: 3
jd: BDD / Cucumber, Robot Framework
---
## Keywords to say
Given When Then · living documentation · three amigos · step definition · scenario outline · declarative steps · keyword-driven · custom library · tags · hooks

## 30-second answer
**BDD** is a way of agreeing on behaviour through examples before coding. Cucumber, behave and pytest-bdd then run those examples. Its value is the **conversation** between product, development and QA. If only QA reads the feature files, it is an extra layer with a cost and no benefit. **Robot Framework** is a keyword-driven tool in Python, good when non-programmers write tests or when testing devices and systems, not only web pages.

## Learn
### A good scenario and a bad one
```gherkin
# Good: says what matters, survives a redesign
Scenario: Gift card and coupon are both applied
  Given a member with a gift card worth 500
  And a cart worth 2000
  When they pay with the gift card and coupon "SAVE10"
  Then they are charged 1300

# Bad: a script of clicks that breaks with every UI change
Scenario: Test checkout
  When I click "#cart" And I type "SAVE10" in "#coupon" And I click "#apply"
```

### Parts of Gherkin
| Part | Use |
|---|---|
| Feature, Scenario | What is described, one example of it |
| Background | Steps shared by all scenarios, keep it short |
| Scenario Outline + Examples | Same behaviour, several data rows |
| Tags | Select what runs, such as `@smoke` |
| Hooks | Set-up and clean-up in code, hidden from readers |

### Robot Framework
```robotframework
*** Settings ***
Library           RequestsLibrary
Suite Setup       Create Session    shop    ${BASE_URL}

*** Test Cases ***
Order Is Created
    [Tags]    smoke
    ${body}=        Create Dictionary    sku=BOOK-1    quantity=${2}
    ${response}=    POST On Session    shop    /orders    json=${body}    expected_status=201
    Should Be Equal As Integers    ${response.json()}[quantity]    2
```
Custom keywords in Python are plain methods:
```python
class DeviceLibrary:
    def reboot_and_wait(self, host, timeout=120):
        """Available in Robot as:  Reboot And Wait    10.0.0.5    timeout=60"""
```

### Choosing
| | pytest | BDD tool | Robot Framework |
|---|---|---|---|
| Best when | Engineers write the tests | Product really reads and shapes examples | Mixed skills, system and device testing |
| Strength | Power, speed, debugging | Shared language | Reports, keywords, many libraries |
| Weakness | Less readable outside engineering | Extra layer to maintain | Complex logic is awkward |

## Interview questions
### What is BDD, and when would you not use it?
Agreeing on behaviour through concrete examples, written in a shared language. I would not use it when product does not take part, for low-level technical tests, or for performance tests. Then plain pytest with clear names gives the same coverage at less cost.

### BDD versus TDD?
TDD is a developer practice at unit level: write a failing test, make it pass, clean up. BDD works at feature level and starts with a conversation about behaviour. They fit together: a BDD example fails, and TDD builds the pieces that make it pass.

### How do you keep step definitions from becoming a mess?
Write steps in business language, keep them thin so they call the same page objects and clients as other tests, organise them by domain, and search before adding a new one. Review feature files like code. Never put locators in a scenario.

### Scenario Outline or data tables?
An outline runs the scenario once for each row, good for rules with several inputs. A data table passes a list to **one** step, such as the items in a cart.

### Why use Robot Framework when we have pytest?
If system or hardware engineers who do not program every day must write tests, its keywords and reports help. Heavy logic belongs in Python libraries beneath it. For a team of developers I would pick pytest.

### How do you run Robot tests in parallel?
With `pabot`, which runs suites in separate processes. The same rule applies as everywhere: no shared data. Shared resources need locks, or a value set for each process.

### How would you migrate 1,000 Cucumber scenarios nobody reads?
Ask first whether anyone wants them. If not, keep the page objects and clients, and write new tests in plain code. Convert the valuable scenarios as they need changes, and delete duplicates. Outlines usually turn into a single parametrised test each.

## Traps
- "We do BDD because we use Cucumber." The tool is not the practice.
- Scenarios with fifteen steps and several When/Then pairs.
- Hiding assertions in Given steps.
- Logic such as loops and conditions in Robot test cases. Move it to Python.

## Lead angle
Judge it by one question: when did product last change a scenario? If the answer is never, propose dropping the layer, keep the example workshop, and save the maintenance time.
