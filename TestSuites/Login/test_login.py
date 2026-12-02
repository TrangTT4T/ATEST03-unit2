"""Login (risk R04, High). Requirement: @secure_login (REQ-05).

The rejected logins come from Inputs/login.json, their messages from Inputs/messages.json (by key);
the accounts come from .env (the demo accounts) or are made up by Faker for every test.
"""
import re

import pytest
from playwright.sync_api import expect

from TestSuites.test_setup import BaseTest, LoggedInTest
from utilities.TestDataUtil.test_data import TestData

pytestmark = [pytest.mark.high, pytest.mark.secure_login]
LOGIN = TestData.read_input_file("login")


class TestLogin(BaseTest):
    @pytest.mark.smoke
    def test_customer_logs_in_and_sees_the_products(self, page, shopper):
        """The --account user (default standard-user) logs in and lands on the products page with every product."""
        # Execution steps
        step_number = 1
        with self.step(step_number, "Open the login page"):
            self.shop.login.open_page()
        step_number += 1
        with self.step(step_number, f"Log in as {shopper['username']}"):
            self.shop.login.log_in(shopper["username"], shopper["password"])
        step_number += 1
        with self.step(step_number, f"Verify the products page lists the {len(self.products)} products"):
            expect(page).to_have_url(re.compile(r"/inventory\.html$"))
            expect(self.shop.header.page_title).to_have_text("Products")
            assert sorted(self.shop.inventory.get_product_names()) == sorted(self.products)

    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.parametrize("case", LOGIN["rejected"], ids=[case["id"] for case in LOGIN["rejected"]])
    def test_login_is_rejected(self, page, accounts, case):
        """A wrong, locked-out or incomplete login shows its error and stays on the login page."""
        # Test data
        account = accounts[case["account"]]

        # Execution steps
        step_number = 1
        with self.step(step_number, "Open the login page"):
            self.shop.login.open_page()
        step_number += 1
        with self.step(step_number, f"Log in as {case['account']} (username {account['username']!r})"):
            self.shop.login.log_in(account["username"], account["password"])
        step_number += 1
        with self.step(step_number, f"Verify the error {case['error']!r} and that the products page is not opened"):
            self.messages.expect_message(self.shop.login.error_message, case["error"])
            expect(page).not_to_have_url(re.compile(r"/inventory\.html"))

    @pytest.mark.regression
    @pytest.mark.negative
    def test_products_page_needs_a_login(self):
        """A visitor who opens /inventory.html without logging in is sent back to the login form."""
        # Execution steps
        step_number = 1
        with self.step(step_number, "Open the products page without logging in"):
            self.shop.inventory.open_page()
        step_number += 1
        with self.step(step_number, "Verify the login form says a login is needed"):
            expect(self.shop.login.login_button).to_be_visible()
            self.messages.expect_message(self.shop.login.error_message, "login.not_logged_in")


class TestLogout(LoggedInTest):
    @pytest.mark.regression
    def test_customer_logs_out(self):
        """Logout returns to the login page, and the products page then asks for a login again."""
        # Execution steps
        step_number = 1
        with self.step(step_number, "Log out from the side menu"):
            self.shop.menu.log_out()
        step_number += 1
        with self.step(step_number, "Verify the login form is shown"):
            expect(self.shop.login.login_button).to_be_visible()
        step_number += 1
        with self.step(step_number, "Open the products page directly"):
            self.shop.inventory.open_page()
        step_number += 1
        with self.step(step_number, "Verify the shop asks for a login"):
            self.messages.expect_message(self.shop.login.error_message, "login.not_logged_in")
