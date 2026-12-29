---
title: Mobile testing with Appium
priority: 2
jd: Appium / mobile, Selenium
---
## Keywords to say
WebDriver protocol for apps · server plus drivers · UiAutomator2, XCUITest · native, web, hybrid · accessibility ID first · contexts: `NATIVE_APP`, `WEBVIEW` · emulator, simulator, real device · device farm · interruptions, network, battery · `adb logcat`

## 30-second answer
Appium brings the WebDriver idea to mobile apps. The test speaks the same protocol to the **Appium server**, and the server uses a **driver** for the platform: UiAutomator2 for Android, XCUITest for iOS. So most of what I know from Selenium stays: explicit waits, page objects, parallel sessions. The differences: I locate by **accessibility ID**, gestures replace the mouse, hybrid apps need a switch between native and web **context**, and the app has a life outside my test: calls, rotation, weak network. Emulators are for each merge, and real devices for the release.

## Learn
{{diagram: appium}}

### A session (Python)
This example needs an Appium server and an emulator, so it was **not run** here.

```python
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

options = UiAutomator2Options()
options.device_name = "emulator-5554"
options.app = "/builds/shop-debug.apk"
options.no_reset = False                 # a clean app for each session

driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
try:
    wait = WebDriverWait(driver, 15)
    wait.until(EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "login"))).click()
finally:
    driver.quit()
```

### Locators, best first
| Locator | Note |
|---|---|
| Accessibility ID | Same name on both platforms, and helps blind users too |
| Android resource ID, iOS name | Stable |
| UiSelector, iOS predicate or class chain | Fast, but for one platform only |
| XPath | Slow, because the whole screen is turned into XML. Last choice |

### What only mobile tests must cover
Installation and update with old data, permissions, rotation, background and return, incoming call, push messages, deep links, weak and lost network, flight mode, low memory, battery, screen sizes, dark mode, font size, system languages, OS versions.

### Useful adb commands
| Command | Does |
|---|---|
| `adb devices` | list devices |
| `adb install -r app.apk` | install, keep data |
| `adb logcat -b crash` | crashes only |
| `adb shell dumpsys meminfo <package>` | memory |
| `adb shell am force-stop <package>` | stop the app |
| `adb shell svc wifi disable` | network off |

## Interview questions
### Native, web and hybrid app?
Native: written for the platform. Web: runs in the browser. Hybrid: a native shell with web pages inside (WebView). For hybrid, switch with `driver.switch_to.context("WEBVIEW_…")`, use web locators, and switch back.

### How does Appium work inside?
Client → HTTP → Appium server → platform driver → UiAutomator2 server on the Android device, or WebDriverAgent on iOS → the app. Since Appium 2, drivers and plugins are installed separately: `appium driver install uiautomator2`.

### Appium or Espresso and XCUITest?
Espresso and XCUITest run inside or next to the app, are faster and more stable, and are written by developers in the app's language. Appium covers both platforms with one suite in any language. A good mix: many native tests by developers, few journeys with Appium.

### Emulator or real device?
Emulators: cheap, fast, parallel, good for functions. Real devices: performance, camera, sensors, manufacturer changes, real network. Choose devices from usage data: the ten most used cover most users.

### An app crashes from time to time on some devices. How do you find the cause?
Collect facts from the crash service: device, OS, version, memory, last steps. Look for a pattern. Get the stack trace with symbols and `logcat`. Reproduce with the same model on a farm, with low memory, rotation, switching the network and quick repeated taps (`adb shell monkey`). Then add a test for the cause.

### How do you test on a weak network?
Emulator settings or a proxy with delay and loss. Check: message to the user, retry, no double order, state after the connection returns, offline mode.

### How do you run mobile tests in parallel?
One Appium session per device, each with its own `systemPort` (Android) or `wdaLocalPort` (iOS). Or a device farm that hides this. Data per test must be separate, as always.

### How do you test push messages?
Send them through the backend's test API, open the notification area, check text and that the tap opens the right screen. Separate test for "permission refused".

### What do you check in performance for mobile?
Cold and warm start time, frames that are not drawn in time, memory over time, battery, size of the app, and data volume.

### Why are Appium tests slow, and what helps?
Each command goes through several layers, and XPath reads the entire screen. Use accessibility IDs, start with a deep link on the right screen, prepare by API, reuse the installed app when the test allows it.

## Traps
- Testing only on the newest phone in the office.
- Fixed `sleep` for animations. Switch them off in the developer options.
- Sharing one device between two jobs.

## Lead angle
If mobile is only a part of the role, show the plan rather than details of the tool: a pyramid for mobile, a device list from usage data, a farm for releases, crash-free sessions as the main metric, and staged roll-out with a stop rule.
