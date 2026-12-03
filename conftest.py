import logging
import re
from pathlib import Path

import pytest
import pytest_html


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    launch_args = dict(browser_type_launch_args)
    launch_args["args"] = [
        *launch_args.get("args", []),
        "--start-maximized",
    ]
    return launch_args


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    context_args = dict(browser_context_args)
    context_args["no_viewport"] = True
    return context_args


def _save_screenshot(page, screenshot_dir, name):
    safe_name = re.sub(r"[^a-zA-Z0-9_-]", "_", name)
    screenshot_path = screenshot_dir / f"{safe_name}.png"
    page.screenshot(path=str(screenshot_path), full_page=True)
    return screenshot_path


@pytest.fixture
def capture_test_screenshot(request):
    def capture(page):
        return _save_screenshot(
            page,
            request.config.screenshot_dir,
            request.node.name
        )

    return capture


def _get_suite_prefix(config):
    """Detect whether individual, business, or all tests are being run."""
    args_str = " ".join(str(arg).lower() for arg in config.args)
    has_individual = "individual" in args_str
    has_business = "business" in args_str

    if has_individual and not has_business:
        return "individual"
    elif has_business and not has_individual:
        return "business"
    return "all"


def _get_next_report_name(suite_prefix: str) -> str:
    """Return the next sequential report name, e.g., individual_test_1, individual_test_2."""
    reports_root = Path("reports")
    reports_root.mkdir(parents=True, exist_ok=True)

    pattern = re.compile(rf"^{re.escape(suite_prefix)}_test_(\d+)$")
    existing_numbers = []

    for entry in reports_root.iterdir():
        if entry.is_dir():
            match = pattern.match(entry.name)
            if match:
                existing_numbers.append(int(match.group(1)))

    next_num = max(existing_numbers, default=0) + 1
    return f"{suite_prefix}_test_{next_num}"


def pytest_configure(config):
    suite_prefix = _get_suite_prefix(config)
    report_name = _get_next_report_name(suite_prefix)

    report_dir = Path("reports") / report_name

    html_dir = report_dir / "html"
    screenshot_dir = report_dir / "screenshots"
    log_dir = report_dir / "logs"

    html_dir.mkdir(parents=True, exist_ok=True)
    screenshot_dir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)

    config.screenshot_dir = screenshot_dir

    # Configure HTML report (e.g., reports/individual_test_1/html/individual_test_1.html)
    config.option.htmlpath = str(html_dir / f"{report_name}.html")
    config.option.self_contained_html = True

    # Configure logs
    logging.basicConfig(
        filename=log_dir / "execution.log",
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        force=True
    )


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):

    outcome = yield
    report = outcome.get_result()

    if report.when != "call":
        return

    if report.passed:
        logging.info("%s - PASSED", item.name)

    elif report.failed:

        logging.error("%s - FAILED", item.name)

        page = item.funcargs.get("page")

        if page:

            try:

                screenshot_path = _save_screenshot(
                    page,
                    item.config.screenshot_dir,
                    item.name
                )

                logging.info(
                    "Screenshot saved: %s",
                    screenshot_path
                )

                extras = getattr(report, "extras", [])

                extras.append(
                    pytest_html.extras.image(
                        str(screenshot_path),
                        name=f"{item.name} failure"
                    )
                )

                report.extras = extras

            except Exception:

                logging.exception(
                    "Screenshot capture failed for %s",
                    item.name
                )

    elif report.skipped:
        logging.warning("%s - SKIPPED", item.name)


def pytest_sessionfinish(session, exitstatus):

    logging.info(
        "Execution completed. Exit status: %s",
        exitstatus
    )