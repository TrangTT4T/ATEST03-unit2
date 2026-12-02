"""ElementFinder: a locator string -> the Playwright selector (the same idea as Unit 1's element finder).

A locator is plain XPath with no prefix (the default, and what every page writes), or
"prefix=criteria" / "prefix:criteria": "id=cart", "testid=checkout" (the element whose data-test
attribute is "checkout"), "name=q", "css=#cart", "link=...", "partial link=...", "tag_name=h1",
"class_name=errors", "xpath=//h1".
"""
import re


class ElementFinder:
    # {raw}: the criteria as written; {quoted}: the criteria as an XPath string literal
    STRATEGIES = {
        "id": "id={raw}",
        "testid": "xpath=//*[@data-test={quoted}]",  # Swag Labs' test attribute: "testid=checkout"
        "name": "xpath=//*[@name={quoted}]",
        "xpath": "xpath={raw}",
        "link": "xpath=//a[normalize-space()={quoted}]",
        "partial link": "xpath=//a[contains(normalize-space(),{quoted})]",
        "css": "css={raw}",
        "tag_name": "css={raw}",
        "class_name": "css=.{raw}",
        "default": "xpath={raw}",
    }

    ############################################################################
    # Element finder methods
    # Scope: BasePage > locator string -> Playwright selector
    ############################################################################
    def to_playwright_selector(self, locator: str) -> str:
        """The Playwright selector for ``locator``.

        "//*[@id='cart']" -> "xpath=//*[@id='cart']";  "id=cart" or "id:cart" -> "id=cart"

        A locator starting with "/" or "(" is XPath (prefix "default"). Otherwise any word before
        the first "=" or ":" is the prefix, so a typo such as "nmae=q" fails here with a clear
        message instead of being sent to Playwright as XPath.

        :param locator: locator string, plain XPath or "prefix=criteria"
        :return: a selector for page.locator()
        :raises ValueError: when the locator is empty or its prefix is not supported
        """
        if not isinstance(locator, str) or not locator.strip():
            raise ValueError(f"A locator is a non-empty string, got {locator!r}")
        locator = locator.strip()
        prefix, criteria = "default", locator
        if not locator.startswith(("/", "(")):
            match = re.match(r"([A-Za-z_ ]+?)\s*[=:]\s*(.*)", locator, re.DOTALL)
            if match:
                prefix, criteria = match.group(1).strip().lower(), match.group(2)
        template = self.STRATEGIES.get(prefix)
        if template is None:
            raise ValueError(f"Element locator with prefix '{prefix}' is not supported: {locator!r}")
        quoted = f'"{criteria}"' if "'" in criteria else f"'{criteria}'"
        return template.format(raw=criteria, quoted=quoted)
