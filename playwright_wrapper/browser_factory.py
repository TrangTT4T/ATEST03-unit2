"""BrowserFactory: extra browser contexts beyond the test's own `page` (another account, a device).

pytest-playwright gives every test one context and one page. A test that needs a second one - a
second account to compare with, or an emulated phone - asks the factory; every context it opens
gets the configured options and timeouts, and close_all() closes them after the test.
"""
from playwright.sync_api import Browser, Page, Playwright

from playwright_wrapper.run_config import RunConfig


class BrowserFactory:
    def __init__(self, browser: Browser, playwright: Playwright, config: RunConfig, base_url: str):
        self.browser = browser
        self.playwright = playwright
        self.config = config
        self.base_url = base_url
        self._contexts = []

    ############################################################################
    # Context methods
    # Scope: Browser > new contexts with the environment's settings
    ############################################################################
    def new_page(self, device: str | None = None) -> Page:
        """A page in a new context: the environment's viewport and locale, or a Playwright device.

        :param device: a name of playwright.devices, e.g. "iPhone 13" (screen, touch, user agent, scale)
        :return: the page; its context is closed by close_all()
        """
        options = dict(self.config.context_options)
        if device:
            options = {key: value for key, value in self.playwright.devices[device].items()
                       if key != "default_browser_type"}  # the device's screen, in the browser of this run
        context = self.browser.new_context(**options, base_url=self.base_url)
        self.apply_timeouts(context)
        self._contexts.append(context)
        return context.new_page()

    def apply_timeouts(self, context):
        """Give ``context`` the environment's action and navigation timeouts."""
        context.set_default_timeout(self.config.action_timeout_ms)
        context.set_default_navigation_timeout(self.config.navigation_timeout_ms)

    def close_all(self):
        """Close every context this factory opened."""
        for context in self._contexts:
            context.close()
        self._contexts.clear()
