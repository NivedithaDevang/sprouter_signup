import os
import pytest

from dotenv import load_dotenv
from playwright.sync_api import Page, expect

from pages.signup_page import SignupPage
from testdata.csv_reader import read_csv_data

load_dotenv()

SIGNUP_URL = os.getenv("SIGNUP_URL")
CSV_URL = os.getenv("BUSINESS_CSV_URL")


@pytest.mark.parametrize(
    "data",
    read_csv_data(CSV_URL),
    ids=lambda data: data["TEST CASE"]
)
def test_business_signup(page: Page, data, capture_test_screenshot):

    signup = SignupPage(page)

    # Open signup page
    signup.open(SIGNUP_URL)

    # Select Business
    signup.select_account_type("Business")

    # Select business category
    category = data.get("CATEGORY") or "Hospitality"
    signup.select_category(category)

    # Fill business details
    signup.fill_business_form(data)

    # Submit
    signup.submit()

    # Validate expected result
    expected = data["EXPECTED RESULT"]

    if expected.upper() in ("SUCCESS", "VERIFY EMAIL") or \
            "verify email" in expected.lower():
        expect(
            page.get_by_role(
                "heading",
                name="Please Verify your Email ID",
                exact=True
            )
        ).to_be_visible(timeout=2000)

    else:
        # Extract text inside parentheses if formatted like "Throw an error (Invalid format)"
        if "(" in expected and expected.endswith(")"):
            expected_msg = expected.split("(", 1)[1][:-1].strip()
        else:
            expected_msg = expected

        expect(
            page.get_by_text(expected_msg, exact=False)
        ).to_be_visible(timeout=1000)
        capture_test_screenshot(page)