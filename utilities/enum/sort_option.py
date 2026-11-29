"""SortOption: the four options of the products page's sort list, as the shop labels them."""
from enum import StrEnum


class SortOption(StrEnum):
    NAME_A_TO_Z = "Name (A to Z)"
    NAME_Z_TO_A = "Name (Z to A)"
    PRICE_LOW_TO_HIGH = "Price (low to high)"
    PRICE_HIGH_TO_LOW = "Price (high to low)"

    @property
    def sorts_by_price(self) -> bool:
        """True for the two price options, False for the two name options."""
        return self in (SortOption.PRICE_LOW_TO_HIGH, SortOption.PRICE_HIGH_TO_LOW)

    @property
    def descending(self) -> bool:
        """True for Z to A and high to low."""
        return self in (SortOption.NAME_Z_TO_A, SortOption.PRICE_HIGH_TO_LOW)
