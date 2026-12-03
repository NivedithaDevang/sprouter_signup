import pytest
from playwright.sync_api import Page

from config.settings import DEFAULT_CATEGORY, INDIVIDUAL_CSV_URL, SIGNUP_URL
from pages.signup_page import SignupPage
from testdata.csv_reader import read_csv_data
from utils.assertions import assert_otp_screen


@pytest.mark.parametrize(
    "data",
    read_csv_data(INDIVIDUAL_CSV_URL),
    ids=lambda data: data["TEST CASE"]
)
@pytest.mark.individual
def test_individual_signup(page: Page, data):

    signup = SignupPage(page)

    signup.open(SIGNUP_URL)
    signup.select_account_type("Individual")
    signup.select_category(data.get("CATEGORY") or DEFAULT_CATEGORY["individual"])
    signup.fill_individual_form(data)

    submitted = signup.submit()

    assert_otp_screen(signup, data, submitted)