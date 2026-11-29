"""ErrorMsgValidator: the shop's error messages live in ONE file (Inputs/messages.json), tests name them by key.

    validator.verify(shop.login.error_message, "login.locked_out")

When the shop rewords a message, Inputs/messages.json changes, not every test that shows it.
"""
from playwright.sync_api import Locator, expect

from utilities.Exceptions.framework_exceptions import TestDataError
from utilities.TestDataUtil.test_data import TestData


class ErrorMsgValidator:
    def __init__(self):
        self.messages = TestData.read("messages")

    ############################################################################
    # Message methods
    # Scope: Any page > error message text by key
    ############################################################################
    def message(self, key: str) -> str:
        """The text of message ``key``, e.g. "checkout.first_name_required" -> "Error: First Name is required".

        :raises TestDataError: when Inputs/messages.json has no such key
        """
        area, _, name = key.partition(".")
        try:
            return self.messages[area][name]
        except KeyError:
            raise TestDataError(f"No message {key!r} in Inputs/messages.json") from None

    def verify(self, error_locator: Locator, key: str):
        """Assert (with expect's retry) that ``error_locator`` shows exactly message ``key``."""
        expect(error_locator).to_have_text(self.message(key))
