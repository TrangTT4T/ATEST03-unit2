"""Root conftest: command-line options, the run settings, and the fixture modules of the framework.

    pytest                              # account standard-user
    pytest --account problem-user       # the logged-in tests as another demo account

Fixture modules (pytest_plugins below), one per concern, like utilities/pytest_fixture/ at work:
  utilities/pytest_fixture/data_fixtures.py    products, credentials, swag_accounts, shopper, accounts, ...
  utilities/pytest_fixture/login_fixtures.py   login_strategy, saved_login_state
  utilities/pytest_fixture/page_fixtures.py    shop, logged_in_shop, phone_shop, open_shop_as
  utilities/Reporting/report_hooks.py          Allure categories/environment/evidence, step

Here: run_config, base_url, browser_context_args, browser_factory and the timeouts of config/CONFIG.json.
"""
import pytest
from playwright.sync_api import expect

from playwright_wrapper.browser_factory import BrowserFactory
from playwright_wrapper.run_config import RunConfig
from utilities.enum.account import Account

pytest_plugins = [
    "utilities.pytest_fixture.data_fixtures",
    "utilities.pytest_fixture.login_fixtures",
    "utilities.pytest_fixture.page_fixtures",
    "utilities.Reporting.report_hooks",
]


def pytest_addoption(parser):
    """--account: the demo account of the logged-in tests."""
    parser.addoption("--account", default=Account.STANDARD.value, choices=[account.value for account in Account],
                     help="Swag Labs demo account for the logged-in tests (default: standard-user)")


def pytest_report_header(config):
    """Show the shop and the account at the top of the run."""
    base_url = config.getoption("base_url") or RunConfig().base_url
    return f"Shop: {base_url}; account for the logged-in tests: {config.getoption('--account')}"


@pytest.fixture(scope="session")
def run_config() -> RunConfig:
    """The settings of this run (config/CONFIG.json)."""
    return RunConfig()


@pytest.fixture(scope="session")
def base_url(pytestconfig, run_config) -> str:
    """The shop's address: --base-url when given, otherwise config/CONFIG.json's."""
    return pytestconfig.getoption("base_url") or run_config.base_url


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args, run_config):
    """Every test's context: the configured viewport and locale; own cookies, own cart (localStorage)."""
    return {**browser_context_args, **run_config.context_options}


@pytest.fixture(autouse=True)
def apply_timeouts(request, run_config):
    """The configured timeouts: expect() retries, and a browser test's actions and page loads."""
    expect.set_options(timeout=run_config.expect_timeout_ms)
    if "page" in request.fixturenames:
        context = request.getfixturevalue("page").context
        context.set_default_timeout(run_config.action_timeout_ms)
        context.set_default_navigation_timeout(run_config.navigation_timeout_ms)


@pytest.fixture
def browser_factory(browser, playwright, run_config, base_url):
    """Extra contexts for one test (another account, an emulated phone); closed after the test."""
    factory = BrowserFactory(browser, playwright, run_config, base_url)
    yield factory
    factory.close_all()
