"""LoginStrategy: how a test gets logged in - through the form, or with a saved cookie (no form).

* login_with_form(login_page, credentials): the login form, for tests about logging in, or a second
  account in a context of its own;
* saved_state_file(credentials): logs in through the form ONCE per session (per xdist worker), saves
  cookies + localStorage (context.storage_state) to .auth/, and renews the file when it is older than
  MAX_AGE_SECONDS (Swag Labs' session cookie expires 10 minutes after the login);
* use_saved_login(inventory_page, state_file): puts only the saved COOKIE into a test's own context and
  opens the products page - the cart (localStorage) is not copied, so every test starts empty.
"""
import logging
import os
import time
from pathlib import Path

from playwright.sync_api import Browser

from Pages import InventoryPage, LoginPage


class LoginStrategy:
    MAX_AGE_SECONDS = 9 * 60

    def __init__(self, browser: Browser, context_options: dict, base_url: str, auth_dir: Path):
        self.browser = browser
        self.context_options = context_options
        self.base_url = base_url
        self.auth_dir = Path(auth_dir)
        self._saved: dict[str, tuple[Path, float]] = {}  # username -> (state file, when it was saved)
        self.logger = logging.getLogger(type(self).__name__)

    ############################################################################
    # Login methods
    # Scope: Login page > form login, saved login state, cookie reuse
    ############################################################################
    def log_in_with_form(self, login_page: LoginPage, credentials: dict):
        """Open the login page, log in through the form and wait for the products page."""
        login_page.open_page()
        login_page.log_in_and_wait_for_products_page(credentials["username"], credentials["password"])

    def saved_state_file(self, credentials: dict) -> Path:
        """The saved login of ``credentials``: logged in through the form only when no fresh file exists."""
        username = credentials["username"]
        saved = self._saved.get(username)
        if saved is None or time.monotonic() - saved[1] > self.MAX_AGE_SECONDS:
            path = self.auth_dir / f"{username}_{os.getpid()}.json"  # one file per xdist worker
            context = self.browser.new_context(**self.context_options, base_url=self.base_url)
            self.log_in_with_form(LoginPage(context.new_page()), credentials)
            self.auth_dir.mkdir(exist_ok=True)
            context.storage_state(path=str(path))
            context.close()
            self.logger.info("Logged in as %s through the form; state saved in %s", username, path.name)
            self._saved[username] = (path, time.monotonic())
        return self._saved[username][0]

    def log_in_with_saved_state(self, inventory_page: InventoryPage, state_file: Path):
        """Log the page's context in with the saved cookie and open the products page (no login form).

        :raises RuntimeError: when the products page does not open (the cookie did not hold)
        """
        inventory_page.add_login_cookies(state_file)
        inventory_page.open_page()
        inventory_page.wait_for_products_page()
