# pyscreenscraper/client.py

"""
This module contains the main ScreenScraperClient class, which is the primary
interface for interacting with the ScreenScraper.fr API.
"""

import hashlib
import time
import zlib
from pathlib import Path
from typing import Optional, Union

import requests
import xmltodict

from .exceptions import (
    APIResponseError,
    AuthenticationError,
    GameNotFoundError,
    QuotaExceededError,
    ServerLoadError,
    SystemNotFoundError,
)
from .models import Game, ScreenScraperResponse
from .enums import Region, Language

class ScreenScraperClient:
    """
    A client for the ScreenScraper.fr API v2.

    This client handles authentication, request construction, response parsing,
    and error handling for the ScreenScraper.fr API.
    """
    BASE_URL = "https://www.screenscraper.fr/api2/"

    def __init__(
        self,
        dev_id: str,
        dev_password: str,
        software_name: str,
        user_id: Optional[str] = None,
        user_password: Optional[str] = None,
        timeout: int = 30,
    ):
        """
        Initializes the ScreenScraperClient.

        Args:
            dev_id: Your developer ID.
            dev_password: Your developer password.
            software_name: The name of your application.
            user_id: A registered user's username for prioritized access.
            user_password: A registered user's password.
            timeout: The timeout in seconds for API requests.
        """
        self.software_name = software_name
        self.timeout = timeout

        self._session = requests.Session()
        self._base_params = {
            "devid": dev_id,
            "devpassword": dev_password,
            "softname": software_name,
            "output": "xml",  # XML is more reliable than JSON from this API
        }
        if user_id and user_password:
            self._base_params["ssid"] = user_id
            self._base_params["sspassword"] = user_password

        # To be populated by the first successful request
        self.user_quota = None

    def _make_request(self, endpoint: str, params: dict) -> dict:
        """
        Internal method to make a GET request to the API.

        Args:
            endpoint: The API endpoint to call (e.g., 'jeuInfos.php').
            params: A dictionary of parameters for the request.

        Returns:
            A dictionary parsed from the XML response.

        Raises:
            APIResponseError: If the request fails or the response is invalid.
            AuthenticationError: If credentials are bad.
            QuotaExceededError: If the daily quota is hit.
            ServerLoadError: If the API is closed for non-registered users.
        """
        url = f"{self.BASE_URL}{endpoint}"
        all_params = {**self._base_params, **params}

        try:
            response = self._session.get(url, params=all_params, timeout=self.timeout)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            raise APIResponseError(f"HTTP request failed: {e}") from e

        if not response.text:
            raise APIResponseError("Received empty response from API.")

        # Check for common error messages in the raw text
        if "Erreur : L'un des parametres dev est incorrect" in response.text:
            raise AuthenticationError("Invalid developer ID or password.")
        if "Erreur : L'un des parametres utilisateur est incorrect" in response.text:
            raise AuthenticationError("Invalid user ID or password.")
        if "API fermee aux membres non-inscrits" in response.text:
            raise ServerLoadError("API is closed for non-registered users due to high load.")
        if "le nombre maximum de requetes journalieres est atteint" in response.text:
            raise QuotaExceededError("Maximum daily requests quota has been reached.")
        if "systemeid non valide" in response.text:
            raise SystemNotFoundError(f"The provided system ID is invalid.")


        try:
            # The API wraps the main content in a 'Data' tag which we can discard.
            parsed_dict = xmltodict.parse(response.text).get('Data', {})
            return parsed_dict
        except Exception as e:
            raise APIResponseError(f"Failed to parse XML response: {e}") from e

    def search_game(
        self,
        system_id: int,
        crc: Optional[str] = None,
        md5: Optional[str] = None,
        sha1: Optional[str] = None,
        rom_name: Optional[str] = None,
        rom_size: Optional[int] = None,
        game_id: Optional[int] = None,
        region: Optional[Union[Region, str]] = None,
        language: Optional[Union[Language, str]] = None,
    ) -> Game:
        """
        Searches for a game using various identification methods.

        This is the primary method for retrieving game data. It's recommended to
        use file hashes (CRC, MD5, SHA1) for the most accurate results.

        Args:
            system_id: The numerical ID for the game's system.
            crc: The CRC32 hash of the ROM file.
            md5: The MD5 hash of the ROM file.
            sha1: The SHA1 hash of the ROM file.
            rom_name: The filename of the ROM.
            rom_size: The size of the ROM in bytes.
            game_id: The internal ScreenScraper game ID.
            region: Preferred region for media and metadata.
            language: Preferred language for text metadata.

        Returns:
            A Game object containing the found game's information.

        Raises:
            GameNotFoundError: If no game matching the criteria is found.
            ValueError: If no identification method is provided.
        """
        params = {"systemeid": system_id}

        # Add identification parameters
        if crc: params["crc"] = crc
        elif md5: params["md5"] = md5
        elif sha1: params["sha1"] = sha1
        elif rom_name and rom_size is not None:
            params["romnom"] = rom_name
            params["romtaille"] = rom_size
        elif game_id: params["gameid"] = game_id
        else:
            raise ValueError("Must provide at least one identification method (hash, rom_name/size, or game_id).")

        # Add optional preferences
        if region: params["region"] = region.value if isinstance(region, Region) else region
        if language: params["lang"] = language.value if isinstance(language, Language) else language

        response_data = self._make_request("jeuInfos.php", params)

        # Update user quota information from the response
        if 'ssuser' in response_data:
            # self.user_quota = UserQuota.parse_obj(response_data['ssuser'])
            pass # Pydantic v2 doesn't have parse_obj, handle this later if needed

        if not response_data.get("jeu"):
            raise GameNotFoundError("No game found matching the provided criteria.")

        try:
            # Use Pydantic to parse and validate the 'jeu' part of the response
            game_data = ScreenScraperResponse.parse_obj(response_data).jeu
            if not game_data:
                raise GameNotFoundError("Response structure valid, but no game data present.")
            return game_data
        except Exception as e:
            raise APIResponseError(f"Failed to validate API response against data model: {e}") from e

    def download_media(self, media: 'Media', destination_path: Union[str, Path], overwrite: bool = False):
        """
        Downloads a media file to a specified path.

        Args:
            media: A Media object (from a Game object) to download.
            destination_path: The local file path to save the media to.
            overwrite: If True, overwrite the file if it already exists.
        """
        dest = Path(destination_path)
        if dest.exists() and not overwrite:
            print(f"File already exists at '{dest}'. Skipping download.")
            return

        dest.parent.mkdir(parents=True, exist_ok=True)

        try:
            with self._session.get(media.url, stream=True, timeout=self.timeout) as r:
                r.raise_for_status()
                with open(dest, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
        except requests.exceptions.RequestException as e:
            raise APIResponseError(f"Failed to download media from {media.url}: {e}") from e

    @staticmethod
    def calculate_crc32(file_path: Union[str, Path]) -> str:
        """
        Calculates the CRC32 checksum of a file.

        Args:
            file_path: Path to the file.

        Returns:
            The CRC32 checksum as an 8-character uppercase hexadecimal string.
        """
        file_path = Path(file_path)
        buffer_size = 65536
        crc_value = 0
        with open(file_path, 'rb') as f:
            while chunk := f.read(buffer_size):
                crc_value = zlib.crc32(chunk, crc_value)
        return f'{crc_value & 0xFFFFFFFF:08X}'

    @staticmethod
    def calculate_md5(file_path: Union[str, Path]) -> str:
        """Calculates the MD5 hash of a file."""
        file_path = Path(file_path)
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()

    @staticmethod
    def calculate_sha1(file_path: Union[str, Path]) -> str:
        """Calculates the SHA1 hash of a file."""
        file_path = Path(file_path)
        hash_sha1 = hashlib.sha1()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha1.update(chunk)
        return hash_sha1.hexdigest()
