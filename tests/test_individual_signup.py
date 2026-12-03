
import os
import pytest

from dotenv import load_dotenv
from playwright.sync_api import Page, expect

from pages.signup_page import SignupPage
from testdata.csv_reader import read_csv_data

load_dotenv()

SIGNUP_URL = os.getenv("SIGNUP_URL")
CSV_URL = os.getenv("INDIVIDUAL_CSV_URL")


@pytest.mark.parametrize(
    "data",
    read_csv_data(CSV_URL),
    ids=lambda data: data["TEST CASE"]
)
def test_individual_signup(page: Page, data, capture_test_screenshot):

    signup = SignupPage(page)

    # Open signup page
    signup.open(SIGNUP_URL)

    # Select Individual
    signup.select_account_type("Individual")

    # Select Creator category
    category = data.get("CATEGORY") or "Creator"
    signup.select_category(category)

    # Fill individual details
    signup.fill_individual_form(data)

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
        if "(" in expected and expected.endswith(")"):
            expected_message = expected.split("(", 1)[1][:-1].strip()
        else:
            expected_message = expected

        error_message = page.get_by_text(expected_message, exact=False)
        expect(error_message).to_be_visible(timeout=10000)
        page.wait_for_timeout(1000)
        actual_error = error_message.first.inner_text().strip()
        capture_test_screenshot(page)
        pytest.fail(f"Website displayed error message: {actual_error}")
