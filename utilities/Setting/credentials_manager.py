"""CredentialsManager: the demo accounts' usernames and password, read from .env (never from a pushed file).

    .env (git ignores it; .env.example lists the names):
        SWAG_USERNAME=...   SWAG_LOCKED_OUT_USERNAME=...   ...   SWAG_PASSWORD=...

The values are the demo accounts listed on the Swag Labs login page. A test that needs an account
whose variable is missing is skipped with the names to set, never failed.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

from utilities.enum.account import Account

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class CredentialsManager:
    USERNAME_VARIABLES = {
        Account.STANDARD: "SWAG_USERNAME",
        Account.LOCKED_OUT: "SWAG_LOCKED_OUT_USERNAME",
        Account.PROBLEM: "SWAG_PROBLEM_USERNAME",
        Account.PERFORMANCE_GLITCH: "SWAG_PERFORMANCE_GLITCH_USERNAME",
        Account.ERROR: "SWAG_ERROR_USERNAME",
        Account.VISUAL: "SWAG_VISUAL_USERNAME",
    }
    PASSWORD_VARIABLE = "SWAG_PASSWORD"

    def __init__(self, env_file: Path = ENV_FILE):
        load_dotenv(env_file)

    ############################################################################
    # Credential methods
    # Scope: .env > username and password per demo account
    ############################################################################
    def missing_variables(self, accounts: list[Account]) -> list[str]:
        """The .env variables that are not set for ``accounts`` (and the password)."""
        names = [self.USERNAME_VARIABLES[account] for account in accounts] + [self.PASSWORD_VARIABLE]
        return [name for name in dict.fromkeys(names) if not os.getenv(name)]

    def available_accounts(self) -> dict[Account, dict]:
        """Every account whose username is set: {Account.STANDARD: {"username": ..., "password": ...}}."""
        password = os.getenv(self.PASSWORD_VARIABLE, "")
        return {account: {"username": os.environ[variable], "password": password}
                for account, variable in self.USERNAME_VARIABLES.items() if os.getenv(variable)}
