"""Header: the bar on every page after login - page title, cart icon and its badge."""
from playwright.sync_api import Locator

from playwright_wrapper.base_page import BasePage


class Header(BasePage):
    ############################################################################
    # Header methods
    # Scope: Every page after login > Header (title, cart badge, cart link)
    ############################################################################
    @property
    def page_title(self) -> Locator:
        """The title under the header, e.g. "Products", "Your Cart", "Checkout: Overview"."""
        return self.find_element(self._page_title)

    @property
    def cart_badge(self) -> Locator:
        """The number on the cart icon; absent when the cart is empty."""
        return self.find_element(self._cart_badge)

    def get_cart_badge_count(self) -> int:
        """The number on the cart icon, 0 when the cart is empty (the badge is then absent)."""
        if not self.is_element_visible(self._cart_badge):
            return 0
        return int(self.cart_badge.inner_text())

    def open_cart(self):
        """Click the cart icon and wait for the cart page."""
        self.click_element(self._cart_link)
        self.wait_until_url_contains("/cart.html")

    # --- Locators -------------------------------------------------------------
    # Header
    _page_title = "//*[@data-test='title']"
    _cart_link = "//*[@data-test='shopping-cart-link']"
    _cart_badge = "//*[@data-test='shopping-cart-badge']"
