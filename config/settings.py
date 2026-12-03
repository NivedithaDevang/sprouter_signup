import os

from dotenv import load_dotenv

load_dotenv()


def _required(name):
    value = os.getenv(name)
    if not value:
        raise ValueError(f"{name} is missing in .env")
    return value


def _int(name, default):
    try:
        return int(os.getenv(name, default))
    except ValueError:
        return default


SIGNUP_URL = _required("SIGNUP_URL")
INDIVIDUAL_CSV_URL = os.getenv("INDIVIDUAL_CSV_URL")
BUSINESS_CSV_URL = os.getenv("BUSINESS_CSV_URL")

# Max wait ONLY when neither the OTP screen nor an error appears.
# If an error shows up earlier, the test stops immediately.
OTP_TIMEOUT_MS = _int("OTP_TIMEOUT_MS", 20_000)
# Used when the submit button is disabled and nothing was submitted
NO_SUBMIT_TIMEOUT_MS = _int("NO_SUBMIT_TIMEOUT_MS", 1_500)
# Time allowed to read the error text once it is visible
ERROR_READ_TIMEOUT_MS = _int("ERROR_READ_TIMEOUT_MS", 2_000)

OTP_HEADING = "Please Verify your Email ID"

DEFAULT_CATEGORY = {
    "individual": "Creator",
    "business": "Hospitality",
}

ERROR_SELECTORS = [
    "[role='alert']",
    ".invalid-feedback",
    ".text-danger",
    ".error",
    ".error-message",
    ".alert-danger",
    ".toast-error",
]

REPORTS_DIR = "reports"