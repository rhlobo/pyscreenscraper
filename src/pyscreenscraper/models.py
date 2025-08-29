# pyscreenscraper/models.py

"""
This module defines the Pydantic data models that represent the structure of
the ScreenScraper.fr API responses.

Pydantic is used for automatic parsing, data validation, and type hinting,
which provides robustness against malformed or unexpected API data. These models
transform the raw XML response into a clean, easy-to-use Python object hierarchy.
"""

from typing import List, Optional, Union
from pydantic import BaseModel, Field

# Note: The API response is deeply nested. These models are designed to
# capture the structure of the XML output from the 'jeuInfos.php' endpoint.
# Optional fields are used extensively as not all games have all data points.

class System(BaseModel):
    """Represents a gaming system/platform."""
    id: int
    text: str = Field(alias='#text')

class Publisher(BaseModel):
    """Represents a game's publisher."""
    id: int
    text: str = Field(alias='#text')

class Developer(BaseModel):
    """Represents a game's developer."""
    id: int
    text: str = Field(alias='#text')

class Genre(BaseModel):
    """Represents a game's genre."""
    id: int
    nom: str
    sousgenres: Optional[list['Genre']] = None

class Media(BaseModel):
    """Represents a single media asset (image, video, etc.)."""
    type: str
    url: str
    region: Optional[str] = None
    format: Optional[str] = None
    size: Optional[int] = None
    md5: Optional[str] = None
    sha1: Optional[str] = None

class Rom(BaseModel):
    """Represents a specific ROM file associated with a game."""
    id: int
    nom: str
    taille: int
    crc: str
    md5: str
    sha1: str
    region: Optional[str] = None

class Game(BaseModel):
    """
    Represents the core information for a single game. This is the main
    data object returned from a successful API query.
    """
    id: int
    nom: str
    system: System
    region: Optional[str] = None
    editeur: Optional[Publisher] = Field(None, alias='publisher')
    developpeur: Optional[Developer] = Field(None, alias='developer')
    joueurs: Optional[str] = Field(None, alias='players')
    note: Optional[str] = Field(None, alias='rating')
    synopsis: Optional[str] = None
    classification: Optional[str] = None
    date: Optional[str] = Field(None, alias='release_date')
    genres: List[Genre] = Field(default_factory=list)
    medias: List[Media] = Field(default_factory=list)
    roms: List[Rom] = Field(default_factory=list)

    class Config:
        """Pydantic config to allow population by field name OR alias."""
        allow_population_by_field_name = True

class UserQuota(BaseModel):
    """Represents the user's API quota information."""
    threads: int
    requetes: int
    requetes_ko: int
    max_threads: int
    max_requetes_par_jour: int
    max_requetes_ko_par_jour: int
    temps_recalage: str # Time until quota reset

class ScreenScraperResponse(BaseModel):
    """The root model for a 'jeuInfos.php' API response."""
    jeu: Optional[Game] = Field(None, alias='game')
    ssuser: UserQuota
