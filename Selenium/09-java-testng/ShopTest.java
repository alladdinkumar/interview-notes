import java.nio.file.*;
import java.time.Duration;
import java.util.Map;
import org.openqa.selenium.*;
import org.openqa.selenium.chrome.*;
import org.openqa.selenium.support.ui.*;
import org.testng.*;
import org.testng.annotations.*;
import static org.openqa.selenium.support.ui.ExpectedConditions.*;

// @@ test
public class ShopTest {
    private static final String URL = System.getProperty("shop.url", "http://127.0.0.1:8000");
    private static final ThreadLocal<WebDriver> DRIVER = new ThreadLocal<>();      // one per thread

    static class LoginPage {
        private static final By EMAIL = By.name("email"), PASSWORD = By.name("password");
        private static final By SUBMIT = By.cssSelector("button[type=submit]"), ERROR = By.cssSelector("[role=alert]");
        private final WebDriver driver;
        private final WebDriverWait wait;

        LoginPage(WebDriver driver) {
            this.driver = driver;
            this.wait = new WebDriverWait(driver, Duration.ofSeconds(10));
            driver.get(URL);
        }
        void login(String email, String password) {
            wait.until(visibilityOfElementLocated(EMAIL)).sendKeys(email);
            driver.findElement(PASSWORD).sendKeys(password);
            driver.findElement(SUBMIT).click();
        }
        String error() { return wait.until(visibilityOfElementLocated(ERROR)).getText(); }
        int products() { return wait.until(numberOfElementsToBeMoreThan(By.cssSelector(".product"), 0)).size(); }
    }

    @BeforeMethod(alwaysRun = true)
    public void start() {
        ChromeOptions options = new ChromeOptions().addArguments("--headless=new")
                .setExperimentalOption("prefs", Map.of("profile.password_manager_leak_detection", false));
        DRIVER.set(new ChromeDriver(options));
    }

    @AfterMethod(alwaysRun = true)                          // also after a failed set-up
    public void stop(ITestResult result) throws java.io.IOException {
        WebDriver driver = DRIVER.get();
        if (driver == null) return;
        try {
            if (result.getStatus() == ITestResult.FAILURE) {
                byte[] picture = ((TakesScreenshot) driver).getScreenshotAs(OutputType.BYTES);
                Files.write(Files.createDirectories(Path.of("reports")).resolve(result.getName() + ".png"), picture);
            }
        } finally {
            driver.quit();
            DRIVER.remove();                                // the thread is used again
        }
    }

    @Test(groups = "smoke")
    public void validLogin() {
        LoginPage page = new LoginPage(DRIVER.get());
        page.login("asha@example.com", "secret");
        Assert.assertEquals(page.products(), 4);            // TestNG: actual first, then expected
    }

    @DataProvider
    public Object[][] wrongLogins() {
        return new Object[][] {{"asha@example.com", "wrong"}, {"nobody@example.com", "secret"}};
    }

    @Test(dataProvider = "wrongLogins")
    public void refusedLogin(String email, String password) {
        LoginPage page = new LoginPage(DRIVER.get());
        page.login(email, password);
        Assert.assertEquals(page.error(), "Wrong email or password");
    }
}
// @@ end
