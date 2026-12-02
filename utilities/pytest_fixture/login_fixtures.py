"""Fixtures for logging in (loaded by the root conftest.py through pytest_plugins).

  login_strategy     LoginStrategy of the session: form login, saved login state, cookie reuse
  saved_login_state  the --account user's saved login: the form ONCE per session, renewed after 9 minutes
"""
from pathlib import Path

import pytest

from utilities.LoginStrategy.login_strategy import LoginStrategy

AUTH_DIR = Path(__file__).resolve().parents[2] / ".auth"  # saved login states (git ignores it)


@pytest.fixture(scope="session")
def login_strategy(browser, run_config, base_url) -> LoginStrategy:
    """One LoginStrategy per session (per xdist worker): it remembers the saved login states."""
    return LoginStrategy(browser, run_config.context_options, base_url, AUTH_DIR)


@pytest.fixture
def saved_login_state(login_strategy, shopper) -> Path:
    """The saved login of the --account user (.auth/<user>_<process>.json), fresh enough to use."""
    return login_strategy.saved_state_file(shopper)
