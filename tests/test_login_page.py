import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pages.login_page import LoginPage  # noqa: E402


class FakeDriver:
    def __init__(self):
        self.actions = []

    def type(self, locator, text):
        self.actions.append(("type", locator, text))

    def click(self, locator):
        self.actions.append(("click", locator))

    def text_of(self, locator):
        return "Invalid credentials"


def test_login_flow_uses_page_object():
    driver = FakeDriver()
    page = LoginPage(driver)
    page.login_as("raj", "secret")
    assert driver.actions == [
        ("type", LoginPage.USERNAME, "raj"),
        ("type", LoginPage.PASSWORD, "secret"),
        ("click", LoginPage.SUBMIT),
    ]
    assert page.error_text() == "Invalid credentials"
