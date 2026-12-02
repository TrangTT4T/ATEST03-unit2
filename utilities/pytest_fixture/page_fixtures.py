"""Fixtures for page objects (loaded by the root conftest.py through pytest_plugins).

  shop            every page object bound to this test's page (shop.login, shop.header, shop.cart ...)
  logged_in_shop  shop, logged in as the --account user with the saved cookie, on the products page
  phone_shop      shop in a context emulating an iPhone 13, logged in with the saved cookie
  open_shop_as    factory: another account, logged in through the form, in a context of its own
"""
from types import SimpleNamespace

import pytest
from playwright.sync_api import Page

from Pages import (CartPage, CheckoutCompletePage, CheckoutInformationPage, CheckoutOverviewPage, Header,
                   InventoryPage, LoginPage, ProductPage, SideMenu)
from utilities.enum.account import Account

PHONE = "iPhone 13"  # a Playwright device: viewport, touch, user agent, scale


def make_shop(page: Page) -> SimpleNamespace:
    """Every page object, bound to ``page``."""
    return SimpleNamespace(
        header=Header(page), menu=SideMenu(page), login=LoginPage(page), inventory=InventoryPage(page),
        product=ProductPage(page), cart=CartPage(page), checkout_information=CheckoutInformationPage(page),
        checkout_overview=CheckoutOverviewPage(page), checkout_complete=CheckoutCompletePage(page),
    )


@pytest.fixture
def shop(page: Page) -> SimpleNamespace:
    """Every page object, bound to this test's page."""
    return make_shop(page)


@pytest.fixture
def logged_in_shop(shop, login_strategy, saved_login_state) -> SimpleNamespace:
    """``shop``, logged in as the --account user WITHOUT the login form (saved cookie), on the products page."""
    login_strategy.log_in_with_saved_state(shop.inventory, saved_login_state)
    return shop


@pytest.fixture
def phone_shop(browser_factory, login_strategy, saved_login_state) -> SimpleNamespace:
    """``shop`` in a context that emulates an iPhone 13 (390x844, touch, mobile user agent, scale 3),
    logged in with the saved cookie, on the products page."""
    account_shop = make_shop(browser_factory.new_page(device=PHONE))
    login_strategy.log_in_with_saved_state(account_shop.inventory, saved_login_state)
    return account_shop


@pytest.fixture
def open_shop_as(browser_factory, login_strategy, swag_accounts):
    """Factory: open_shop_as(Account.VISUAL) logs that account in through the form, in a NEW context of
    its own (the environment's viewport), and returns its shop on the products page."""
    def open_shop(account: Account) -> SimpleNamespace:
        if account not in swag_accounts:
            pytest.skip(f"Set the username of {account} in .env (see .env.example)")
        account_shop = make_shop(browser_factory.new_page())
        login_strategy.log_in_with_form(account_shop.login, swag_accounts[account])
        account_shop.inventory.wait_for_products_page()
        return account_shop
    return open_shop
