import re
from dataclasses import dataclass

from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError

from config.settings import (
    ERROR_READ_TIMEOUT_MS,
    ERROR_SELECTORS,
    OTP_HEADING,
    OTP_TIMEOUT_MS,
)


@dataclass
class SignupResult:
    otp_shown: bool
    error_text: str = ""

class SignupPage:

    def __init__(self, page: Page):
        self.page = page

    def open(self, url):
        self.page.goto(url)

    def select_account_type(self, account_type):
        self.page.get_by_text(account_type, exact=True).click()

    def select_category(self, category):
        matches = self.page.get_by_text(
            category,
            exact=True
        )

        for index in range(matches.count()):
            match = matches.nth(index)
            if match.is_visible():
                match.click()
                return

        raise RuntimeError(f"Category '{category}' is not visible")

    def fill_individual_form(self, data):
        self.page.locator("#firstname:visible").fill(data["FIRST NAME"])
        self.page.locator("#lastname:visible").fill(data["LAST NAME"])
        self.page.locator("#username:visible").fill(data["USERNAME"])
        self.page.locator("#email:visible").fill(data["EMAIL ADDRESS"])
        self.page.locator("#password:visible").fill(data["PASSWORD"])
        self.page.locator("#password_confirmation:visible").fill(
            data["CONFIRM PASSWORD"]
        )

    def fill_business_form(self, data):
        self.page.locator("#first_name:visible").fill(data["BUSINESS NAME"])
        self.page.locator("#username:visible").fill(data["USERNAME"])
        self.page.locator("#email:visible").fill(data["EMAIL ADDRESS"])
        self.page.locator("#password:visible").fill(data["PASSWORD"])
        self.page.locator("#password_confirmation:visible").fill(
            data["CONFIRM PASSWORD"]
        )

    def submit(self):
        self.page.locator("#termscondition").check()
        submit_button = self.page.locator("#submitBtn")

        if not submit_button.is_enabled():
            return False

        submit_button.click(no_wait_after=True)
        return True

    def _otp_heading(self):
        return self.page.get_by_role("heading", name=OTP_HEADING, exact=True)

    def _error_locator(self, expected_text=""):
        css = ", ".join(f"{s}:visible" for s in ERROR_SELECTORS)
        errors = self.page.locator(css).filter(has_text=re.compile(r"\S"))

        # Also treat the message from the sheet as an error if it shows up
        if expected_text:
            errors = errors.or_(
                self.page.get_by_text(expected_text, exact=False)
            )
        return errors

    def wait_for_result(self, expected_text="", timeout=OTP_TIMEOUT_MS):
        """Returns as soon as the OTP screen OR an error message is visible."""
        otp = self._otp_heading()
        errors = self._error_locator(expected_text)

        try:
            otp.or_(errors).first.wait_for(state="visible", timeout=timeout)
        except PlaywrightTimeoutError:
            return SignupResult(otp_shown=False)

        if otp.is_visible():
            return SignupResult(otp_shown=True)

        try:
            text = errors.first.inner_text(timeout=ERROR_READ_TIMEOUT_MS).strip()
        except PlaywrightTimeoutError:
            text = ""
        return SignupResult(otp_shown=False, error_text=text)