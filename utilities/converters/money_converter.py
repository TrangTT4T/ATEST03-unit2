"""MoneyConverter: "$1,120.00" (or "Item total: $29.99") -> 1120.0."""
import re


class MoneyConverter:
    MONEY_PATTERN = re.compile(r"\$\s?([\d,]+\.\d{2})")  # a text pattern, not a locator

    @staticmethod
    def to_float(text: str) -> float:
        """The first $ amount in ``text`` as a number.

        :raises ValueError: when ``text`` holds no $ amount
        """
        match = MoneyConverter.MONEY_PATTERN.search(text)
        if not match:
            raise ValueError(f"No $ amount found in: {text!r}")
        return float(match.group(1).replace(",", ""))
