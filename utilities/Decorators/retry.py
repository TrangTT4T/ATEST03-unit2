"""@retry: run a step again when it fails with a known passing error (a network hiccup), never with a sleep.

    @retry(times=2, on=(PlaywrightTimeoutError,))
    def open_page(self, path=None): ...

Only for actions whose failure is outside the shop's logic (a page load that timed out once); an
assertion is never retried, or a real defect would be hidden. Every retry is logged.
"""
import functools
import logging


def retry(times: int = 2, on: tuple[type[BaseException], ...] = (Exception,)):
    """Decorator: call the function up to ``times`` times while it raises one of ``on``."""
    def decorate(function):
        @functools.wraps(function)
        def call_with_retry(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return function(*args, **kwargs)
                except on as error:
                    if attempt == times:
                        raise
                    logging.getLogger(function.__qualname__).warning(
                        "Attempt %s/%s failed (%s), trying again", attempt, times, type(error).__name__)
        return call_with_retry
    return decorate
