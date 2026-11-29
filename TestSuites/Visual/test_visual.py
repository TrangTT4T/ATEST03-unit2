"""Visual comparison (Day 5: assertions beyond text), risk R05 (High). Requirement: @browse_catalog (REQ-06).

Playwright for Python has no screenshot assertion; utilities/Visual/visual_comparison.py compares two
screenshots with Pillow. The reference is the standard user's products page, taken in the same run,
browser and viewport: no baseline image is stored, so fonts and rendering never differ between
machines. The diff image (differing pixels in red) is saved and attached to Allure.
"""
import pytest

from TestSuites.test_setup import BaseTest
from utilities.enum.account import Account
from utilities.Visual.visual_comparison import VisualComparison

pytestmark = [pytest.mark.high, pytest.mark.regression, pytest.mark.browse_catalog]
MAX_DIFFERING_PIXELS = 0.001  # 0.1 %: rendering noise stays far below it


class TestVisual(BaseTest):
    @pytest.mark.parametrize("account", [
        Account.STANDARD,  # the reference against itself: proves that the comparison is stable
        pytest.param(Account.VISUAL, marks=pytest.mark.xfail(
            strict=True, reason="Finding V1: visual_user's products page differs from the standard user's: the "
                                "Backpack shows a dog, wrong prices, shifted titles and button, the cart icon "
                                "moved onto the sort list (checked 2026-11-28)")),
    ], ids=str)
    def test_products_page_looks_like_the_standard_users(self, open_shop_as, tmp_path, account):
        """The products page of ``account`` looks like the standard user's, pixel by pixel."""
        # Test data
        comparison = VisualComparison(tmp_path)

        # Execution steps
        step_number = 1
        with self.step(step_number, "Screenshot the standard user's products page (the reference)"):
            expected = open_shop_as(Account.STANDARD).inventory.take_screenshot()
        step_number += 1
        with self.step(step_number, f"Screenshot the products page of {account}"):
            actual = open_shop_as(account).inventory.take_screenshot()
        step_number += 1
        with self.step(step_number, f"Verify at most {MAX_DIFFERING_PIXELS:.1%} of the pixels differ"):
            result = comparison.compare(f"products-page-{account}", actual, expected)
            assert result.ratio <= MAX_DIFFERING_PIXELS, result.message
