"""Fixtures for test data and accounts (loaded by the root conftest.py through pytest_plugins).

  products              Inputs/products.json: every product by name (id, price, description)
  credentials           CredentialsManager: the demo accounts from .env
  swag_accounts         the demo accounts that are set; skips when one the run needs is missing
  shopper               the account of the run: --account (default standard-user)
  accounts              every login of Inputs/login.json by name: demo accounts + made-up ones (Faker)
  checkout_information  a made-up customer for the checkout form (Faker)
"""
import pytest

from utilities.enum.account import Account
from utilities.Setting.credentials_manager import CredentialsManager
from utilities.TestDataUtil.test_data import TestData


@pytest.fixture(scope="session")
def products() -> dict:
    """Every product by name, from Inputs/products.json (id, price, description)."""
    return TestData.read("products")["products"]


@pytest.fixture(scope="session")
def credentials() -> CredentialsManager:
    """The demo accounts' usernames and password from .env."""
    return CredentialsManager()


@pytest.fixture(scope="session")
def swag_accounts(pytestconfig, credentials) -> dict:
    """The demo accounts that are set in .env, by Account; skips when one the run needs is missing.

    The login tests need the standard and the locked-out user; the logged-in tests need --account.
    """
    needed = [Account.STANDARD, Account.LOCKED_OUT, Account(pytestconfig.getoption("--account"))]
    missing = credentials.missing_variables(needed)
    if missing:
        pytest.skip(f"Set {', '.join(missing)} in .env (copy .env.example; the values are on the login page)")
    return credentials.available_accounts()


@pytest.fixture(scope="session")
def shopper(pytestconfig, swag_accounts) -> dict:
    """The account the logged-in tests use: --account (default standard-user)."""
    return swag_accounts[Account(pytestconfig.getoption("--account"))]


@pytest.fixture
def accounts(swag_accounts) -> dict:
    """Every login of Inputs/login.json by name: the demo accounts + made-up ones (Faker), new per test."""
    standard_user = swag_accounts[Account.STANDARD]
    return {
        **swag_accounts,
        "unknown-user": TestData.random_unregistered_login(),
        "wrong-password": {"username": standard_user["username"], "password": TestData.random_password()},
        "missing-username": {"username": "", "password": standard_user["password"]},
        "missing-password": {"username": standard_user["username"], "password": ""},
    }


@pytest.fixture
def checkout_information() -> dict:
    """A made-up customer for the checkout form (Faker): first_name, last_name, postal_code."""
    return TestData.random_checkout_information()
