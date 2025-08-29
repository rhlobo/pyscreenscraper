# pyscreenscraper/exceptions.py

"""
This module defines the set of custom exceptions used throughout the pyScreenScraper library.

Having a clear and specific exception hierarchy allows consuming applications to build
robust error-handling logic tailored to the various issues that can arise when
interacting with the ScreenScraper.fr API.
"""

class ScreenScraperError(Exception):
    """Base exception class for all pyScreenScraper errors."""
    pass

class AuthenticationError(ScreenScraperError):
    """
    Raised when API authentication fails.

    This can occur due to invalid developer credentials (`devid`, `devpassword`) or
    invalid user credentials (`ssid`, `sspassword`). The ScreenScraper.fr API
    does not distinguish between the two, so the error message will be generic.
    """
    pass

class APIResponseError(ScreenScraperError):
    """
    Raised for unexpected or malformed responses from the API.

    This could be due to:
    - Invalid JSON or XML that cannot be parsed.
    - An unexpected response structure that fails Pydantic validation.
    - A non-200 HTTP status code indicating a server-side problem.
    """
    pass

class GameNotFoundError(ScreenScraperError):
    """
    Raised when a query for a specific game yields no results.

    This is a common and expected exception when scraping a collection that may
    contain unrecognized ROMs (e.g., hacks, translations, or bad dumps).
    It is separate from other errors to allow for specific handling of these "KO scrapes".
    """
    pass

class QuotaExceededError(ScreenScraperError):
    """
    Raised when the user's daily API request quota has been reached.

    The ScreenScraper.fr API enforces strict daily limits on requests, which vary
    based on user tier (guest, registered, donor). This exception indicates that
    no more requests can be made until the quota resets.
    """
    pass

class ServerLoadError(ScreenScraperError):
    """
    Raised when the API is temporarily disabled due to high server load.

    This typically happens for guest or non-registered users during peak times.
    The API response often contains a message like "API closed for non-registered members".
    Using registered user credentials significantly reduces the likelihood of this error.
    """
    pass

class SystemNotFoundError(ScreenScraperError):
    """
    Raised when an invalid or non-existent `systemeid` is provided.
    """
    pass
