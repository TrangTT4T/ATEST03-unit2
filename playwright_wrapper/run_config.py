"""RunConfig: the settings of the test run, read from config/CONFIG.json.

The one site under test (Swag Labs): its base URL, the browser context's locale and viewport, and
the three Playwright timeouts (an action, a navigation, an expect() retry).
"""
import json
from pathlib import Path

from utilities.Exceptions.framework_exceptions import ConfigError

CONFIG_FILE = Path(__file__).resolve().parents[1] / "config" / "CONFIG.json"


class RunConfig:
    REQUIRED = ("base_url", "locale", "viewport", "action_timeout_ms", "navigation_timeout_ms", "expect_timeout_ms")

    def __init__(self, config_file: Path = CONFIG_FILE):
        """Load the settings.

        :raises ConfigError: the file misses a value
        """
        settings = json.loads(Path(config_file).read_text(encoding="utf-8"))
        missing = [key for key in self.REQUIRED if key not in settings]
        if missing:
            raise ConfigError(f"{Path(config_file).name} misses {missing}")
        self.settings = settings

    ############################################################################
    # Setting methods
    # Scope: The run > URL, browser context options, timeouts
    ############################################################################
    @property
    def base_url(self) -> str:
        """The shop's address, e.g. "https://www.saucedemo.com"."""
        return self.settings["base_url"]

    @property
    def context_options(self) -> dict:
        """Browser context options: viewport and locale."""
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
