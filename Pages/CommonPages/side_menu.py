"""SideMenu: the menu behind the burger button on every page after login - Logout, Reset App State."""
from playwright_wrapper.base_page import BasePage


class SideMenu(BasePage):
    ############################################################################
    # Menu methods
    # Scope: Every page after login > Side menu (Logout, Reset App State)
    ############################################################################
    def log_out(self):
        """Open the side menu, click Logout and wait for the login page."""
        self.click_element(self._menu_button)
        self.click_element(self._logout_link)
        self.wait_until_url_ends_with("/")  # the login page is the root of the shop

    def reset_app_state(self):
        """Open the side menu, click Reset App State (empties the cart) and close the menu."""
        self.click_element(self._menu_button)
        self.click_element(self._reset_link)
        self.click_element(self._close_menu_button)

    # --- Locators -------------------------------------------------------------
    # Side menu
    _menu_button = "//*[@id='react-burger-menu-btn']"
    _close_menu_button = "//*[@id='react-burger-cross-btn']"
    _logout_link = "//*[@data-test='logout-sidebar-link']"
    _reset_link = "//*[@data-test='reset-sidebar-link']"
