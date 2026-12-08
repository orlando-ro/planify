from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from tests.pages.base_page import BasePage


class AuthPage(BasePage):
    USERNAME_INPUT = (By.ID, "username")
    PASSWORD_INPUT = (By.ID, "password")
    SUBMIT_BTN = (By.CSS_SELECTOR, "form.auth-form button[type='submit']")
    ERROR_ALERT = (By.CSS_SELECTOR, ".alert-error")
    HEADING = (By.CSS_SELECTOR, ".auth-card h1")

    def open_login(self):
        self.open("/login")
        self.find_visible(self.USERNAME_INPUT)

    def open_register(self):
        self.open("/register")
        self.find_visible(self.USERNAME_INPUT)

    def submit_credentials(self, username: str, password: str):
        self.type_text(self.USERNAME_INPUT, username)
        self.type_text(self.PASSWORD_INPUT, password)
        self.click(self.SUBMIT_BTN)

    def register(self, username: str, password: str):
        self.submit_credentials(username, password)

    def login(self, username: str, password: str):
        self.submit_credentials(username, password)

    def get_error_message(self) -> str:
        return self.find_visible(self.ERROR_ALERT).text.strip()

    def wait_until_on_login(self) -> bool:
        return self.wait.until(EC.url_contains("/login"))

    def is_on_login(self) -> bool:
        return "/login" in self.driver.current_url

    def is_on_register(self) -> bool:
        return "/register" in self.driver.current_url
