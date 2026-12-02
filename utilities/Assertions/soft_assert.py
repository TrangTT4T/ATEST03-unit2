"""SoftAssert: check several things, then fail ONCE with every check that failed.

A plain assert stops at the first wrong field; when a receipt has a wrong name AND a wrong total,
the report then shows only the first. SoftAssert collects them:

    soft = SoftAssert()
    soft.check_equal(receipt.postal_code, "12345", "postal code")
    soft.check_that(receipt.contains("Order Receipt"), "the title is in the PDF")
    soft.assert_all()          # AssertionError listing every failed check

Each failed check is also attached to Allure.
"""
import allure


class SoftAssert:
    def __init__(self):
        self.failures: list[str] = []

    ############################################################################
    # Check methods
    # Scope: Any test > collect failed checks, report them together
    ############################################################################
    def check_that(self, condition: bool, description: str):
        """Record ``description`` as failed when ``condition`` is false."""
        if not condition:
            self.failures.append(description)
            allure.attach(description, name="Soft assertion failed", attachment_type=allure.attachment_type.TEXT)

    def check_equal(self, actual, expected, what: str):
        """Record a failure when ``actual`` != ``expected``, naming ``what`` was compared."""
        self.check_that(actual == expected, f"{what}: expected {expected!r}, got {actual!r}")

    def assert_all(self):
        """Fail with every recorded failure, one per line; do nothing when all checks passed."""
        if self.failures:
            lines = "\n".join(f"  {number}. {failure}" for number, failure in enumerate(self.failures, 1))
            raise AssertionError(f"{len(self.failures)} check(s) failed:\n{lines}")
