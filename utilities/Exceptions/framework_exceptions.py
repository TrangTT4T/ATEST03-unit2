"""The framework's own exceptions: a failure in the set-up names its cause, never a bare KeyError.

They derive from FrameworkError, and Allure / AutoClassification sort them as set-up problems, not
as product defects.
"""


class FrameworkError(Exception):
    """A problem of the test framework or its set-up, not of the shop under test."""


class ConfigError(FrameworkError):
    """config/ENV_CONFIG.json is missing a value, or --env names an environment it does not have."""


class TestDataError(FrameworkError):
    """A test data file in Inputs/ is missing, or a key a test asks for is not in it."""

    __test__ = False  # not a test class, although its name starts with "Test"


class LoginStateError(FrameworkError):
    """A saved login did not hold: the shop showed the login page instead of the products page."""
