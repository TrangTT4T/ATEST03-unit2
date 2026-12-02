"""Authentication state reuse (Day 6), login risk (High). Requirement: @secure_login (REQ-05).

LoginStrategy logs in once and saves cookies + localStorage to a file (saved_login_state); a context
created from that file starts already logged in, without the login form.
"""
import pytest
from playwright.sync_api import Browser, expect

from Pages import Header, InventoryPage
from TestSuites.test_setup import BaseTest

pytestmark = [pytest.mark.high, pytest.mark.regression, pytest.mark.secure_login]


class TestAuthState(BaseTest):
    def test_saved_login_state_opens_the_products_without_login(self, browser: Browser, base_url, saved_login_state):
        """A context created from the saved login opens the products page directly."""
        # Execution steps
        step_number = 1
        with self.step(step_number, "Open a new browser context with the saved login"):
            context = browser.new_context(base_url=base_url, storage_state=str(saved_login_state))
            page = context.new_page()
        step_number += 1
        with self.step(step_number, "Open the products page"):
            InventoryPage(page).open_page()
        step_number += 1
        with self.step(step_number, "Verify the products are shown, without the login form"):
            expect(Header(page).page_title).to_have_text("Products")
        step_number += 1
        with self.step(step_number, "Close the context"):
            context.close()

    def test_login_state_does_not_leak_into_other_tests(self, saved_login_state):
        """Isolation check: the default `page` has its own context, so it is NOT logged in."""
        # Execution steps
        step_number = 1
        with self.step(step_number, "Open the products page with the default page"):
            self.shop.inventory.open_page()
        step_number += 1
        with self.step(step_number, "Verify the login form asks for a login"):
            expect(self.shop.login.login_button).to_be_visible()
            self.messages.expect_message(self.shop.login.error_message, "login.not_logged_in")
