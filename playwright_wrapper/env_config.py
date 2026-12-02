"""EnvConfig: the settings of one test environment, read from config/ENV_CONFIG.json.

    pytest                      # the default environment of the file ("production")
    pytest --env <name>         # another one, once added; also the ENV variable: ENV=<name> pytest

Each environment gives the base URL, locale, viewport and the three Playwright timeouts (an action,
a navigation, an expect() retry). Adding an environment is adding a block to the JSON file.
"""
import json
from pathlib import Path

from utilities.Exceptions.framework_exceptions import ConfigError

CONFIG_FILE = Path(__file__).resolve().parents[1] / "config" / "ENV_CONFIG.json"


class EnvConfig:
    REQUIRED = ("base_url", "locale", "viewport", "action_timeout_ms", "navigation_timeout_ms", "expect_timeout_ms")

    def __init__(self, name: str | None = None, config_file: Path = CONFIG_FILE):
        """Load environment ``name`` (default: the file's "default").

        :raises ConfigError: the file has no such environment, or the environment misses a value
        """
        config = json.loads(Path(config_file).read_text(encoding="utf-8"))
        self.name = name or config["default"]
        environments = config["environments"]
        if self.name not in environments:
            raise ConfigError(f"No environment {self.name!r} in {Path(config_file).name}: "
                              f"use one of {sorted(environments)}")
        settings = environments[self.name]
        missing = [key for key in self.REQUIRED if key not in settings]
        if missing:
            raise ConfigError(f"Environment {self.name!r} misses {missing} in {Path(config_file).name}")
        self.settings = settings

    ############################################################################
    # Setting methods
    # Scope: One environment > URL, browser context options, timeouts
    ############################################################################
    @property
    def base_url(self) -> str:
        """The shop's address, e.g. "https://www.saucedemo.com"."""
        return self.settings["base_url"]

    @property
    def context_options(self) -> dict:
        """Browser context options of this environment: viewport and locale."""
        return {"viewport": self.settings["viewport"], "locale": self.settings["locale"]}

    @property
    def action_timeout_ms(self) -> int:
        """How long a click, fill ... waits for its element."""
        return self.settings["action_timeout_ms"]

    @property
    def navigation_timeout_ms(self) -> int:
        """How long a page load (goto) may take."""
        return self.settings["navigation_timeout_ms"]

    @property
    def expect_timeout_ms(self) -> int:
        """How long expect() retries an assertion."""
        return self.settings["expect_timeout_ms"]

    @classmethod
    def names(cls, config_file: Path = CONFIG_FILE) -> list[str]:
        """Every environment of the file, for the --env choices."""
        return sorted(json.loads(Path(config_file).read_text(encoding="utf-8"))["environments"])
