
from playwright.sync_api import Page


class SignupPage:

    def __init__(self, page: Page):
        self.page = page

    def open(self, url):
        self.page.goto(url)

    def select_account_type(self, account_type):

        self.page.get_by_role(
            "button",
            name=account_type,
            exact=True
        ).click()

    def select_category(self, category):

        self.page.get_by_text(
            category,
            exact=True
        ).click()

    def fill_individual_form(self, data):

        self.page.locator("#firstname:visible").fill(
            data["FIRST NAME"]
        )

        self.page.locator("#lastname:visible").fill(
            data["LAST NAME"]
        )

        self.page.locator("#username:visible").fill(
            data["USERNAME"]
        )

        self.page.locator("#email:visible").fill(
            data["EMAIL ADDRESS"]
        )

        self.page.locator("#password:visible").fill(data["PASSWORD"])

        self.page.locator(
            "#password_confirmation:visible"
        ).fill(data["CONFIRM PASSWORD"])

    def fill_business_form(self, data):

        self.page.locator("#first_name:visible").fill(
            data["BUSINESS NAME"]
        )

        self.page.locator("#username:visible").fill(
            data["USERNAME"]
        )

        self.page.locator("#email:visible").fill(
            data["EMAIL ADDRESS"]
        )

        self.page.locator("#password:visible").fill(data["PASSWORD"])

        self.page.locator(
            "#password_confirmation:visible"
        ).fill(data["CONFIRM PASSWORD"])

    def submit(self):

        self.page.locator("#termscondition").check()
        submit_button = self.page.locator("#submitBtn")

        if not submit_button.is_enabled():
            return False

        submit_button.click(no_wait_after=True)
        return True