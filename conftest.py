"""Root conftest: command-line options, the environment, and the fixture modules of the framework.

    pytest                              # environment "production", account standard-user
    pytest --env <name>                 # another environment of config/ENV_CONFIG.json, once added
    pytest --account problem-user       # the logged-in tests as another demo account

Fixture modules (pytest_plugins below), one per concern, like utilities/pytest_fixture/ at work:
  utilities/pytest_fixture/data_fixtures.py    products, credentials, swag_accounts, shopper, accounts, ...
  utilities/pytest_fixture/login_fixtures.py   login_strategy, saved_login_state
  utilities/pytest_fixture/page_fixtures.py    shop, logged_in_shop, phone_shop, open_shop_as
  utilities/Reporting/report_hooks.py          Allure categories/environment/evidence, step

Here: env_config, base_url, browser_context_args, browser_factory and the environment's timeouts.
"""
import os

import pytest
from playwright.sync_api import expect

from playwright_wrapper.browser_factory import BrowserFactory
from playwright_wrapper.env_config import EnvConfig
from utilities.enum.account import Account

pytest_plugins = [
    "utilities.pytest_fixture.data_fixtures",
    "utilities.pytest_fixture.login_fixtures",
    "utilities.pytest_fixture.page_fixtures",
    "utilities.Reporting.report_hooks",
]


def pytest_addoption(parser):
    """--env: the environment of config/ENV_CONFIG.json; --account: the demo account of the logged-in tests."""
    parser.addoption("--env", default=os.getenv("ENV"), choices=EnvConfig.names(),
                     help="environment of config/ENV_CONFIG.json (default: its 'default'; also the ENV variable)")
    parser.addoption("--account", default=Account.STANDARD.value, choices=[account.value for account in Account],
                     help="Swag Labs demo account for the logged-in tests (default: standard-user)")


def pytest_report_header(config):
    """Show the environment and the account at the top of the run."""
    env = EnvConfig(config.getoption("--env"))
    return f"Environment: {env.name} ({env.base_url}); account for the logged-in tests: {config.getoption('--account')}"


@pytest.fixture(scope="session")
def env_config(pytestconfig) -> EnvConfig:
    """The settings of the environment of this run (config/ENV_CONFIG.json, --env)."""
    return EnvConfig(pytestconfig.getoption("--env"))


@pytest.fixture(scope="session")
def base_url(pytestconfig, env_config) -> str:
    """The shop's address: --base-url when given, otherwise the environment's."""
    return pytestconfig.getoption("base_url") or env_config.base_url


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args, env_config):
    """Every test's context: the environment's viewport and locale; own cookies, own cart (localStorage)."""
    return {**browser_context_args, **env_config.context_options}


@pytest.fixture(autouse=True)
def apply_environment_timeouts(request, env_config):
    """The environment's timeouts: expect() retries, and a browser test's actions and page loads."""
    expect.set_options(timeout=env_config.expect_timeout_ms)
    if "page" in request.fixturenames:
        context = request.getfixturevalue("page").context
        context.set_default_timeout(env_config.action_timeout_ms)
        context.set_default_navigation_timeout(env_config.navigation_timeout_ms)


@pytest.fixture
def browser_factory(browser, playwright, env_config, base_url):
    """Extra contexts for one test (another account, an emulated phone); closed after the test."""
    factory = BrowserFactory(browser, playwright, env_config, base_url)
    yield factory
    factory.close_all()
