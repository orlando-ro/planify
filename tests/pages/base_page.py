from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


class BasePage:
    def __init__(self, driver, base_url: str, timeout: int = 10):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(
            driver,
            timeout,
            ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
        )

    def open(self, path: str = "/"):
        self.driver.get(f"{self.base_url}{path}")

    def find_visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_present(self, locator):
        return self.wait.until(EC.presence_of_element_located(locator))

    def click(self, locator):
        element = self.wait.until(EC.element_to_be_clickable(locator))
        element.click()
        return element

    def type_text(self, locator, value: str, clear: bool = True):
        element = self.find_visible(locator)
        if clear:
            element.clear()
        if value:
            element.send_keys(value)
        return element

    def select_by_value(self, locator, value: str):
        element = self.find_visible(locator)
        Select(element).select_by_value(value)
        return element
