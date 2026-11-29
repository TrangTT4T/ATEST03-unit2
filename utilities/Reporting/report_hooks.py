"""Reporting hooks and the `step` fixture (loaded by the root conftest.py through pytest_plugins).

Day 6 reporting / Day 8 failure analysis:

* every run starts with an empty Allure folder, then gets allure/categories.json (failures sorted into
  product defects, test or environment problems, known defects, set-up) and environment.properties
  (environment, base URL, browsers, account, versions);
* a failed browser test gets a full-page screenshot and its page address (test body), its Playwright
  trace and its video (written by pytest-playwright when the context closes, attached at teardown);
* `step`: numbered test steps -> Allure step + trace group (utilities/Reporting/steps.py).
"""
import platform
import shutil
from importlib.metadata import version
from pathlib import Path

import allure
import pytest

from playwright_wrapper.env_config import EnvConfig
from utilities.Reporting.steps import Steps

ROOT = Path(__file__).resolve().parents[2]
ALLURE_RESULTS = ROOT / "reports" / "allure-results"


def pytest_configure(config):
    """Start every run with an empty Allure folder plus its categories and environment.

    Done here on the controller, not with --clean-alluredir: under pytest -n every xdist worker
    would clean the folder, and a late worker could delete what an early one already wrote.
    """
    if not hasattr(config, "workerinput"):
        shutil.rmtree(ALLURE_RESULTS, ignore_errors=True)
        ALLURE_RESULTS.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "allure" / "categories.json", ALLURE_RESULTS / "categories.json")
        env = EnvConfig(config.getoption("--env"))
        environment = {
            "Environment": env.name,
            "Base.URL": config.getoption("base_url") or env.base_url,
            "Browsers": ", ".join(config.getoption("browser") or ["chromium"]),
            "Account": config.getoption("--account"),
            "Python": platform.python_version(),
            "Playwright": version("playwright"),
        }
        lines = [f"{key}={value}" for key, value in environment.items()]
        (ALLURE_RESULTS / "environment.properties").write_text("\n".join(lines) + "\n", encoding="utf-8")


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    """Attach the evidence of a failed browser test to Allure (screenshot, address, trace, video)."""
    report = yield
    page = item.funcargs.get("page")
    if report.when == "call":
        item.call_failed = report.failed
        if report.failed and page is not None and not page.is_closed():
            allure.attach(page.screenshot(full_page=True), name="Page at the failure",
                          attachment_type=allure.attachment_type.PNG)
            allure.attach(page.url, name="Address at the failure", attachment_type=allure.attachment_type.TEXT)
    elif report.when == "teardown" and getattr(item, "call_failed", False) and "output_path" in item.funcargs:
        output_path = Path(item.funcargs["output_path"])
        for trace in output_path.glob("*.zip"):
            allure.attach.file(str(trace), name="Playwright trace (open: playwright show-trace)", extension="zip")
        for video in output_path.glob("*.webm"):
            allure.attach.file(str(video), name="Video", attachment_type=allure.attachment_type.WEBM)
    return report


@pytest.fixture
def step(request) -> Steps:
    """``with step(step_number, "Add 1 item to the cart"):`` - Step 1, Step 2 ... in Allure and the trace."""
    page = request.getfixturevalue("page") if "page" in request.fixturenames else None
    return Steps(page)
