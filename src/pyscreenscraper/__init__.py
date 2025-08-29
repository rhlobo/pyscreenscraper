# pyscreenscraper/__init__.py

"""
pyScreenScraper: A Python client for the ScreenScraper.fr API.

This package provides a convenient and robust interface for querying the
ScreenScraper.fr database for video game metadata and media.
"""

__version__ = "1.0.0"

from .client import ScreenScraperClient
from .models import Game, Media, System, Rom, Genre, Publisher, Developer
from .enums import MediaType, Region, Language
from . import exceptions

__all__ = [
    "ScreenScraperClient",
    "Game",
    "Media",
    "System",
    "Rom",
    "Genre",
    "Publisher",
    "Developer",
    "MediaType",
    "Region",
    "Language",
    "exceptions",
]
