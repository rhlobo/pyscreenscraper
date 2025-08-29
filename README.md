# pyScreenScraper: A Python Client for the ScreenScraper.fr API

`pyScreenScraper` is a comprehensive and reliable Python module for interacting with the community-driven [ScreenScraper.fr](https://www.screenscraper.fr/) retro gaming database.

The ScreenScraper.fr API is powerful but largely undocumented, with unique behaviors and strict usage policies. This client abstracts away the complexities of authentication, request construction, response parsing, and rate limiting, providing a clean, object-oriented, and developer-friendly interface.


## Features
- **Simple, High-Level Interface**: Clean methods like `search_game()` make querying easy.
- **Robust Error Handling**: A comprehensive set of custom exceptions for handling specific API errors (e.g., `GameNotFoundError`, `QuotaExceededError`).
- **Pydantic Data Models**: API responses are parsed and validated into clean, type-hinted Python objects (`Game`, `Media`, `System`, etc.).
- **Hash Calculation Utilities**: Built-in helper methods to calculate `CRC32`, `MD5`, and `SHA1` hashes for your ROM files.
- **Media Download Helper**: A convenient method to download media assets like box art, screenshots, and videos.
- **Responsible by Design**: Encourages best practices like using registered user credentials and caching results to respect the community-run service.


## Installation

```shell
pip install pyscreenscraper
```

Or, using `uv`:

```
uv pip install pyscreenscraper
```


## Getting Started

### 1. Credentials

To use the ScreenScraper.fr API, you need two sets of credentials:

1. **Developer Credentials**: Register on the [ScreenScraper.fr forums](https://www.google.com/search?q=https://www.screenscraper.fr/forum/) to get a **Developer ID (`devid`)** and **Developer Password (`devpassword`)**.

2. **User Credentials**: For reliable access, you **must** use the credentials of a registered ScreenScraper.fr user (**`ssid`** and **`sspassword`**). Guest access is highly restrictive and often disabled during peak server load.

It is highly recommended to store these credentials as environment variables rather than hardcoding them in your script.

```shell
export SS_DEV_ID="your_dev_id"
export SS_DEV_PASSWORD="your_dev_password"
export SS_USER_ID="your_screenscraper_username"
export SS_USER_PASSWORD="your_screenscraper_password"
```


### 2. Basic Usage: Scraping a Single ROM

This example shows the fundamental workflow: initialize the client, calculate a ROM's hash, search for the game, and print its details.

```python
import os
from pathlib import Path
from pyscreenscraper import ScreenScraperClient, exceptions

# --- 1. Configuration ---
try:
    DEV_ID = os.environ["SS_DEV_ID"]
    DEV_PASSWORD = os.environ["SS_DEV_PASSWORD"]
    USER_ID = os.environ["SS_USER_ID"]
    USER_PASSWORD = os.environ["SS_USER_PASSWORD"]
except KeyError:
    print("Error: Please set your ScreenScraper credentials as environment variables.")
    exit(1)

# --- Define the ROM file and its system ID ---
You can find system IDs on the ScreenScraper.fr website.
ROM_FILE = Path("/path/to/your/roms/Chrono Trigger (USA).sfc")
SYSTEM_ID = 4  # Super Nintendo Entertainment System

# --- 2. Initialize the Client ---
client = ScreenScraperClient(
    dev_id=DEV_ID,
    dev_password=DEV_PASSWORD,
    software_name="MyAwesomeScraper",
    user_id=USER_ID,
    user_password=USER_PASSWORD
)

# --- 3. Scrape the ROM ---
if not ROM_FILE.exists():
    print(f"Error: ROM file not found at '{ROM_FILE}'")
    exit(1)

try:
    # Calculate the CRC32 hash for the most reliable lookup
    rom_crc = client.calculate_crc32(ROM_FILE)
    print(f"Searching for ROM '{ROM_FILE.name}' with CRC32: {rom_crc}")

    # Query the API
    game = client.search_game(system_id=SYSTEM_ID, crc=rom_crc)

    print("\n--- Game Information ---")
    print(f"Name: {game.nom}")
    print(f"System: {game.system.text}")
    print(f"Region: {game.region}")
    print(f"Release Date: {game.date}")
    print(f"Publisher: {game.editeur.text if game.editeur else 'N/A'}")
    print(f"Synopsis:\n{game.synopsis}\n")

    # --- 4. Download Media ---
    # Find the 2D box art for the game's primary region
    box_art = next((m for m in game.medias if m.type == 'box-2D' and m.region == game.region), None)

    if box_art:
        print(f"Found box art. Downloading to 'boxart.png'...")
        client.download_media(box_art, "boxart.png", overwrite=True)
        print("Download complete.")
    else:
        print("No matching box art found for this game.")

except exceptions.GameNotFoundError:
    print("Error: Game not found in the ScreenScraper.fr database.")
except exceptions.AuthenticationError as e:
    print(f"Authentication failed: {e}")
except exceptions.QuotaExceededError:
    print("API quota exceeded. Please wait 24 hours.")
except exceptions.ServerLoadError as e:
    print(f"Server is under high load and rejected the request: {e}")
except exceptions.ScreenScraperError as e:
    print(f"An API error occurred: {e}")
except Exception as e:
    print(f"An unexpected error occurred: {e}")
```


## Best Practices for Responsible API Usage

The ScreenScraper.fr service is a community-run project. Abusing the API can degrade performance for everyone. Please follow these guidelines:
- **Always Use Registered User Credentials**: Do not rely on guest access. It is unreliable and puts more strain on the servers.
- **Cache Aggressively**: **Never request data for the same file twice.** Implement a local cache (e.g., a JSON file per ROM or an SQLite database) to store results. Before making an API call, always check your local cache first. This is the single most important thing you can do to manage your API quota.
- **Prefer Hash-Based Lookups**: Always use `crc`, `md5`, or `sha1` for lookups. They are far more accurate and efficient for the server than searching by filename.
- **Handle** "KO Scrapes": The API has a much lower daily limit for failed searches ("KO scrapes"). If a game is not found, cache this result so you don't waste your limited KO quota by searching for it again.
- **Consider Donating**: If you are performing large-scale scraping, please consider [donating to ScreenScraper.fr](https://www.screenscraper.fr/contact.php).
