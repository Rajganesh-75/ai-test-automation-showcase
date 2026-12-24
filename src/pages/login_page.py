"""Page Object pattern sample.

Locators live in one place; tests describe user behaviour, not DOM details.
The driver is injected, so this pattern works with Selenium, Playwright,
or an Android UI Automator wrapper without changing the tests' intent.
"""

from __future__ import annotations


class LoginPage:
    USERNAME = ("id", "username")
    PASSWORD = ("id", "password")
    SUBMIT = ("id", "login-button")
    ERROR = ("css", ".error-banner")

    def __init__(self, driver) -> None:
        self.driver = driver

    def login_as(self, username: str, password: str) -> None:
        self.driver.type(self.USERNAME, username)
        self.driver.type(self.PASSWORD, password)
        self.driver.click(self.SUBMIT)

    def error_text(self) -> str:
        return self.driver.text_of(self.ERROR)
