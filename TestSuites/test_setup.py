"""Base test classes: what every test of a TestSuites/ file gets before its first step.

    class TestCart(LoggedInTest):
        def test_add_one_product_to_the_cart(self):
            step_number = 1
            with self.step(step_number, "Add Sauce Labs Backpack from the products page"):
                self.shop.inventory.add_product_to_cart("Sauce Labs Backpack")

BaseTest (not logged in) binds, through an autouse fixture, before each test:
  self.shop       every page object of this test's page (shop.login, shop.header, shop.inventory ...)
  self.step       numbered steps: Allure step + trace group
  self.products   Inputs/products.json by name
  self.soft       SoftAssert: several checks, one failure listing them all
  self.messages   ErrorMsgValidator: the shop's error messages by key (Inputs/messages.json)

LoggedInTest also logs self.shop in as the --account user with the saved cookie (no login form)
and opens the products page; add_products() puts products in the cart from there.
"""
import pytest

from utilities.Assertions.soft_assert import SoftAssert
from utilities.Validations.error_msg_validator import ErrorMsgValidator


class BaseTest:
    @pytest.fixture(autouse=True)
    def _bind_test_tools(self, shop, step, products):
        """Give the test its shop, steps, product data, soft assertions and message validator."""
        self.shop = shop
        self.step = step
        self.products = products
        self.soft = SoftAssert()
        self.messages = ErrorMsgValidator()


class LoggedInTest(BaseTest):
    @pytest.fixture(autouse=True)
    def _log_in(self, logged_in_shop):
        """Log the test's shop in with the saved cookie and open the products page."""
        self.shop = logged_in_shop

    def add_products(self, product_names: list[str]):
        """Add every product of ``product_names`` from the products page."""
        self.shop.inventory.add_products_to_cart(product_names)
