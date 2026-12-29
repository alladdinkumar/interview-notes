---
title: Selenium with Java and TestNG
priority: 1
jd: Java, TestNG / JUnit, Selenium
---
## Keywords to say
`@BeforeMethod`, `@AfterMethod(alwaysRun = true)` · `@DataProvider` · groups · `testng.xml` · `ThreadLocal<WebDriver>` · parallel methods · listener · `IRetryAnalyzer` · soft assert · Maven, Surefire · JUnit: `@ParameterizedTest`, extensions

## 30-second answer
In Java I use TestNG or JUnit as the runner and Maven or Gradle for the build. TestNG has annotations for set-up and cleanup at several levels, **data providers** for data-driven tests, **groups** for smoke and regression, and parallel runs built in. For parallel runs each thread needs its own driver, so I keep it in a **ThreadLocal**. Listeners add screenshots and reports. The ideas are the same as in pytest: a data provider is `parametrize`, a group is a marker, a listener is a hook.

## Learn
### A complete test class
{{code: ShopTest.java#test}}

### The suite
{{code: testng.xml}}

### TestNG, JUnit and pytest
| Aim | TestNG | JUnit 5 and 6 | pytest |
|---|---|---|---|
| Before each test | `@BeforeMethod` | `@BeforeEach` | fixture |
| Once per class | `@BeforeClass` | `@BeforeAll` | `scope="class"` |
| Once per run | `@BeforeSuite` | extension | `scope="session"` |
| Data | `@DataProvider` | `@ParameterizedTest` | `parametrize` |
| Selection | `groups` | `@Tag` | markers |
| Expected exception | `expectedExceptions` | `assertThrows` | `pytest.raises` |
| Extension | listeners | `Extension` | hooks, plugins |
| Order, dependency | `dependsOnMethods` | `@Order` | avoid it |

### Build
```bash
mvn test                                  # all
mvn test -Dgroups=smoke -Dshop.url=https://staging.example
```

## Interview questions
### In which order do the annotations run?
`@BeforeSuite`, `@BeforeTest`, `@BeforeClass`, `@BeforeMethod`, `@Test`, `@AfterMethod`, `@AfterClass`, `@AfterTest`, `@AfterSuite`. "Test" here is the `<test>` element in `testng.xml`, not a method.

### Why `alwaysRun = true` at `@AfterMethod`?
If the set-up fails or a group filter is active, the cleanup would otherwise be skipped, and browsers stay open.

### How do you run in parallel?
In `testng.xml`: `parallel="methods"` with `thread-count`. The driver in a `ThreadLocal`, page objects created per test, no static state. Call `DRIVER.remove()` at the end, because threads are reused.

### `@DataProvider` or `@Parameters`?
A data provider returns many rows, one test run per row, and can read from a file or API. `@Parameters` reads one value from the XML, such as the browser.

### Hard or soft assert?
A hard assert stops at the first failure. `SoftAssert` collects and reports at `assertAll()`. Useful for several fields of one screen. Forgetting `assertAll()` makes the test always green.

### How do you retry failed tests?
Implement `IRetryAnalyzer` with a limit, and attach it through a listener. Count the retries in the report, otherwise flaky tests become invisible.

### How do you take a screenshot when a test fails?
In a listener's `onTestFailure`, or in `@AfterMethod` with `ITestResult.getStatus()`, before `quit()`.

### What is `dependsOnMethods`, and would you use it?
A test runs only if another one passed. It creates chains: one failure skips ten tests. I use it for a check of the environment at most.

### Implicit wait, explicit wait, fluent wait in Java?
The same ideas: `new WebDriverWait(driver, Duration.ofSeconds(10)).until(...)`. `FluentWait` adds polling time and ignored exceptions.

### What does Maven do?
Dependencies, a standard structure, a life cycle: compile, test, package, verify, install. **Surefire** runs unit tests in the test phase, **Failsafe** integration tests in `verify`, so that cleanup happens even when tests fail.

### How would you compare REST Assured with requests?
REST Assured is the usual Java library for API tests: `given().auth()….when().get("/orders").then().statusCode(200).body("size()", is(3))`. Same idea as requests plus assertions in one chain.

### TestNG or JUnit?
JUnit is the standard for unit tests and in most new projects. TestNG is still common in UI suites because of groups, data providers and simple parallel settings. Take what the product team already uses.

## Traps
- `static WebDriver driver`: works alone, fails in parallel.
- `Assert.assertEquals(actual, expected)` in TestNG, but `assertEquals(expected, actual)` in JUnit. The order is **reversed**.
- `Thread.sleep` in page objects.
- A data provider with `parallel = true` has its own thread count.

## Lead angle
Teams often argue about Java or Python for tests. My rule: use the language of the product team if developers are to write and review tests. Choose Python if testers own the suite and speed of writing counts. Decide with a two-week trial of the same five tests, not by taste.
