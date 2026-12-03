import pytest

from config.settings import NO_SUBMIT_TIMEOUT_MS, OTP_TIMEOUT_MS

def _expected_message(expected):
    """'Throw an error (Invalid format)' -> 'Invalid format'. Success-type values -> ''."""
    expected = (expected or "").strip()

    if not expected or expected.upper() in ("SUCCESS", "VERIFY EMAIL") \
            or "verify email" in expected.lower():
        return ""

    if "(" in expected and expected.endswith(")"):
        return expected.split("(", 1)[1][:-1].strip()

    return expected


def assert_otp_screen(signup, data, submitted=True):
    """PASS only if the OTP screen appears. Otherwise FAIL immediately."""
    expected = data.get("EXPECTED RESULT", "")
    timeout = OTP_TIMEOUT_MS if submitted else NO_SUBMIT_TIMEOUT_MS

    result = signup.wait_for_result(_expected_message(expected), timeout)

    if result.otp_shown:
        return

    if result.error_text:
        reason = f"Website showed error: '{result.error_text}'"
    elif not submitted:
        reason = "Submit button was disabled and no error text was found"
    else:
        reason = (
            "Neither the OTP screen nor an error message appeared "
            f"within {timeout // 1000}s"
        )

    pytest.fail(
        f"OTP screen not shown. {reason}. (Sheet expected: {expected})",
        pytrace=False
    )