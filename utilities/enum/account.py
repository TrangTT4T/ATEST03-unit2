"""Account: the Swag Labs demo accounts by the name the tests and --account use."""
from enum import StrEnum


class Account(StrEnum):
    STANDARD = "standard-user"
    LOCKED_OUT = "locked-out-user"
    PROBLEM = "problem-user"
    PERFORMANCE_GLITCH = "performance-glitch-user"
    ERROR = "error-user"
    VISUAL = "visual-user"
