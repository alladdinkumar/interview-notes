---
title: Playwright, Selenium or Cypress
priority: 1
jd: Playwright, Selenium, Cypress, Test strategy / planning
---
## Keywords to say
no best tool, only best fit · architecture explains the differences · languages, browsers, tabs, network, speed · Cypress runs inside the browser · Selenium: standard, widest support · migration step by step · total cost: writing, running, analysing, training

## 30-second answer
All three can test a web shop well. **Selenium** is the W3C standard with the most languages, real browsers and the largest ecosystem, but I must build waiting and reports myself. **Playwright** has auto-waiting, network control, contexts and traces built in, and supports TypeScript, Python, Java and .NET. **Cypress** runs inside the browser and is very pleasant for front-end developers, in JavaScript only and with limits for several tabs. For a new project I would normally propose Playwright. For a large stable Selenium suite I would improve it first and migrate only what hurts.

## Learn
### Comparison
| | Selenium | Playwright | Cypress |
|---|---|---|---|
| Works | outside, HTTP per command, BiDi | outside, one connection | inside the browser |
| Languages | Java, Python, C#, JS, Ruby … | TS/JS, Python, Java, .NET | JS/TS |
| Browsers | all real ones, also Safari | Chromium, Firefox, WebKit builds | Chromium family, Firefox, WebKit experimental |
| Waiting | by hand | automatic | automatic, commands are repeated |
| Tabs and origins | yes, with switching | yes, simple | limited, `cy.origin` |
| Network control | BiDi, still growing | complete | complete |
| Parallel | Grid | workers, shards, free | through a paid service or own splitting |
| Mobile apps | sister project Appium | no, only imitation in the browser | no |
| Analysis | own screenshots | trace viewer | time travel in the runner |

### The same check in Cypress
```js
cy.intercept('GET', '/api/products').as('products');
cy.visit('/products');
cy.wait('@products');
cy.contains('li', 'Pen').contains('button', 'Add to cart').click();
cy.get('[data-testid=cart-count]').should('have.text', '1');
```
These commands are put in a **queue** and run later. `const x = cy.get(...)` therefore does not hold an element.

## Interview questions
### Which one would you choose for our project?
Ask first: which languages does the team speak, which browsers must be supported, are there mobile apps, how large is the present suite, what hurts today? Then recommend one with a reason and say what would change your mind.

### When is Selenium still the better choice?
Real Safari, old browsers, languages such as Ruby, an existing large suite and grid, a company standard, or shared knowledge with Appium.

### How do you migrate 2,000 Selenium tests?
Not one by one. 1. Delete what lower levels cover or nobody trusts. 2. Set up the new tool with one journey in the pipeline. 3. New tests only in the new tool. 4. Migrate by product area, starting with the most flaky. 5. Run both for a while, compare, then switch the old one off. Report the number of remaining old tests each month.

### Can AI do the migration?
It helps a lot with repetitive page objects, if there are clear examples and rules. Risk: tests that pass but no longer check anything. So break the application on purpose and see whether the migrated tests fail.

### Why does Cypress have a limit with several tabs?
It runs in the same browser loop as the application, inside one tab. Usual solution: remove `target="_blank"` and test the address, or test the second page by itself.

### Is Playwright faster than Selenium?
Usually, because of one connection, cheap contexts and simple parallel runs. But most time in a suite is the application and the set-up. So measure with your own tests, not with a blog.

### What about Robot Framework?
A keyword layer above other tools, such as SeleniumLibrary or Browser (Playwright). Good when testers do not program much and in embedded and telecom teams. Large suites need the same discipline as code.

## Traps
- Speaking badly of a tool that the company uses.
- A decision by popularity.
- Promising "no more flaky tests" by changing the tool.

## Lead angle
Write the decision on one page: context, options, criteria with weights, trial results, decision, consequences, date for review. In the interview, tell of such a decision from your work, including what turned out wrong.
