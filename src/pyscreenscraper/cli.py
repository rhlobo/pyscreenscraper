#!/usr/bin/env python
# cli.py

"""
A feature-rich command-line tool for interacting with the
ScreenScraper.fr API to scrape metadata and media for ROMs.
"""


import os
import sys
import json
import yaml
import click

import xml.etree.ElementTree as ET

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

from . import ScreenScraperClient, exceptions
from .enums import System


# --- Helper Functions ---

def print_auth_help_and_exit():
    """Prints detailed authentication instructions and exits."""
    click.echo(click.style("Authentication Error: Credentials not found or invalid.", fg="red"))
    click.echo("Please provide your ScreenScraper.fr credentials in one of two ways:")
    click.echo("\n1. Environment Variables (Recommended):")
    click.echo(click.style("  export SS_DEV_ID='your_dev_id'", fg="yellow"))
    click.echo(click.style("  export SS_DEV_PASSWORD='your_dev_password'", fg="yellow"))
    click.echo(click.style("  export SS_USER_ID='your_username'", fg="yellow"))
    click.echo(click.style("  export SS_USER_PASSWORD='your_password'", fg="yellow"))
    click.echo("\n2. Command-Line Arguments:")
    click.echo(click.style("  --dev-id YOUR_ID --dev-password YOUR_PASSWORD ...etc.", fg="yellow"))
    click.echo("\nNote: Using registered user credentials (USER_ID, USER_PASSWORD) is highly recommended for reliable access.")
    sys.exit(1)


def get_client(ctx):
    """Initializes and returns a ScreenScraperClient instance from context."""
    if not ctx.obj['CLIENT']:
        try:
            ctx.obj['CLIENT'] = ScreenScraperClient(
                dev_id=ctx.obj['DEV_ID'],
                dev_password=ctx.obj['DEV_PASSWORD'],
                software_name="pyScreenScraperCLI",
                user_id=ctx.obj['USER_ID'],
                user_password=ctx.obj['USER_PASSWORD']
            )
        except (ValueError, exceptions.AuthenticationError):
            print_auth_help_and_exit()

    return ctx.obj['CLIENT']


def get_local_file_metadata(rom_path: Path) -> bool:
    """Checks for existing local metadata files in various formats."""
    FILE_FORMATS_AND_PARSERS = [
        ("yaml", get_local_yaml_metadata),
        ("json", get_local_json_metadata),
        ("xml", get_local_xml_metadata),
    ]
    for fmt, parser in FILE_FORMATS_AND_PARSERS:
        metadata_file = rom_path.parent / f"{rom_path.stem}.metadata.{fmt}"
        if not metadata_file.exists() or metadata_file.stat().st_size == 0:
            continue

        try:
            if (data := parser(metadata_file)):
                return data
        except Exception:
            continue

    return None


def get_local_yaml_metadata(file_path: Path) -> bool:
    """Loads YML and returns metadata if valid, else None."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def get_local_json_metadata(file_path: Path):
    """Loads JSON and returns metadata if valid, else None."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_local_xml_metadata(file_path: Path):
    """Loads XML and returns metadata as a dict if valid, else None."""
    tree = ET.parse(file_path)
    root = tree.getroot()
    # Convert XML to dict (simple flat structure)
    return {child.tag: child.text for child in root}


# --- Click Command Group ---

@click.group(context_settings=dict(help_option_names=['-h', '--help']))
@click.option('--dev-id', default=lambda: os.environ.get('SS_DEV_ID'), help="Developer ID. Reads from SS_DEV_ID env var if not set.")
@click.option('--dev-password', default=lambda: os.environ.get('SS_DEV_PASSWORD'), help="Developer Password. Reads from SS_DEV_PASSWORD env var.")
@click.option('--user-id', default=lambda: os.environ.get('SS_USER_ID'), help="Registered User ID. Reads from SS_USER_ID env var.")
@click.option('--user-password', default=lambda: os.environ.get('SS_USER_PASSWORD'), help="Registered User Password. Reads from SS_USER_PASSWORD env var.")
@click.pass_context
def cli(ctx, dev_id, dev_password, user_id, user_password):
    """
    pyScreenScraper CLI: A tool to scrape game ROM metadata and media.
    """
    if not all([dev_id, dev_password, user_id, user_password]):
        print_auth_help_and_exit()

    ctx.ensure_object(dict)
    ctx.obj['DEV_ID'] = dev_id
    ctx.obj['DEV_PASSWORD'] = dev_password
    ctx.obj['USER_ID'] = user_id
    ctx.obj['USER_PASSWORD'] = user_password
    ctx.obj['CLIENT'] = None # Lazy load the client

# --- Single File Commands ---

@cli.command()
@click.argument('rom_path', type=click.Path(exists=True, dir_okay=False, resolve_path=True))
@click.option('--system-id', required=True, type=int, help="Numerical ID of the game's system (e.g., 4 for SNES).")
@click.option('--output', '-o', 'output_file', type=click.Path(), help="Path to save the metadata file.")
@click.option('--format', 'output_format', type=click.Choice(['yaml', 'json', 'xml'], case_sensitive=False), default='yaml', show_default=True)
@click.pass_context
def scrape(ctx, rom_path, system_id, output_file, output_format):
    """
    Scrape metadata for a single ROM file.
    """
    client = get_client(ctx)
    rom_path = Path(rom_path)

    try:
        click.echo(f"Calculating CRC32 for '{rom_path.name}'...")
        rom_crc = client.calculate_crc32(rom_path)

        click.echo(f"Searching game with CRC '{rom_crc}' for System ID {system_id}...")
        game = client.search_game(system_id=system_id, crc=rom_crc)

        game_dict = game.dict(by_alias=True)

        match output_format:
            case 'xml':
                # This is a simplistic conversion for demonstration
                root = ET.Element("game")
                for key, val in game_dict.items():
                    child = ET.SubElement(root, str(key))
                    child.text = str(val)
                output_data = ET.tostring(root, encoding='unicode')
            case 'json':
                output_data = json.dumps(game_dict, indent=2)
            case 'yaml':
                output_data = yaml.dump(game_dict, sort_keys=False, allow_unicode=True)
            case _:
                output_data = yaml.dump(game_dict, sort_keys=False, allow_unicode=True)

        output_path = Path(output_file) if output_file else rom_path.parent / f"{rom_path.stem}.metadata.{output_format}"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(output_data)

        click.secho(f"Successfully saved metadata to '{output_path}'", fg="green")
    except exceptions.GameNotFoundError:
        click.secho("Error: Game not found in the ScreenScraper.fr database.", fg="red")
    except exceptions.ScreenScraperError as e:
        click.secho(f"An API error occurred: {e}", fg="red")
    except Exception as e:
        click.secho(f"An unexpected error occurred: {e}", fg="red")


@cli.command()
@click.argument('rom_path', type=click.Path(exists=True, dir_okay=False, resolve_path=True))
@click.option('--system-id', required=True, type=int, help="Numerical ID of the game's system.")
@click.option('--media-type', required=True, help="Type of media to download (e.g., 'box-2D', 'screenshot').")
@click.option('--output', '-o', 'output_file', type=click.Path(), help="Path to save the media file.")
@click.pass_context
def download(ctx, rom_path, system_id, media_type, output_file):
    """
    Download a specific media file for a single ROM.
    """
    client = get_client(ctx)
    rom_path = Path(rom_path)

    try:
        rom_crc = client.calculate_crc32(rom_path)

        click.echo(f"Searching for ROM '{rom_path.name}' to get media links...")
        game = client.search_game(system_id=system_id, crc=rom_crc)
        # TODO GAme should be loaded (from local metadata if available, else from inet and caching it)
        # For that, I should standarize how this cache will be saved... Maybe an cache dir, <GAME_SYSTEM>_<CRC32>.yml files?

        media_to_download = next((m for m in game.medias if m.type == media_type), None)

        if not media_to_download:
            click.secho(f"Error: Media type '{media_type}' not found for this game.", fg="red")
            return

        if output_file:
            dest_path = Path(output_file)
        else:
            # Default filename: <ROM_BASEFILENAME>.<MEDIA_TYPE>.<EXTENSION>
            extension = Path(media_to_download.url).suffix
            dest_path = rom_path.parent / f"{rom_path.stem}.{media_type}{extension}"

        click.echo(f"Downloading '{media_type}' to '{dest_path}'...")
        client.download_media(media_to_download, dest_path, overwrite=True)
        click.secho("Download complete.", fg="green")

    except exceptions.GameNotFoundError:
        click.secho("Error: Game not found, cannot download media.", fg="red")
    except exceptions.ScreenScraperError as e:
        click.secho(f"An API error occurred: {e}", fg="red")

# --- Batch Commands ---

def scrape_worker(client, rom_path, system_id, skip_existing):
    """Worker function for batch scraping."""
    metadata_file = rom_path.parent / f"{rom_path.stem}.metadata.yaml"

    if skip_existing and get_file_metadata(rom_path):
        return f"Skipped (exists):  {rom_path.name}"

    try:
        rom_crc = client.calculate_crc32(rom_path)
        game = client.search_game(system_id=system_id, crc=rom_crc)
        game_dict = game.dict(by_alias=True)
        output_data = yaml.dump(game_dict, sort_keys=False, allow_unicode=True)

        with open(metadata_file, 'w', encoding='utf-8') as f:
            f.write(output_data)

        return f"Scraped: {rom_path.name}"
    except exceptions.GameNotFoundError:
        # Create an empty file to mark as "not found" and avoid re-scraping
        with open(metadata_file, 'w', encoding='utf-8') as f:
            yaml.dump({"error": "not_found"}, f)
        return f"Not Found: {rom_path.name}"
    except exceptions.ScreenScraperError as e:
        return f"API Error on {rom_path.name}: {e}"
    except Exception as e:
        return f"Failed {rom_path.name}: {e}"

@cli.command('batch-scrape')
@click.argument('rom_dir', type=click.Path(exists=True, file_okay=False, resolve_path=True))
@click.option('--system-id', required=True, type=int, help="Numerical ID for all ROMs in the directory.")
@click.option('--threads', '-t', type=int, default=4, show_default=True, help="Number of concurrent threads.")
@click.option('--skip-existing/--no-skip-existing', default=True, show_default=True, help="Skip ROMs with existing, valid metadata files.")
@click.pass_context
def batch_scrape(ctx, rom_dir, system_id, threads, skip_existing):
    """
    Recursively scrape metadata for all ROMs in a directory.
    """
    client = get_client(ctx)
    rom_dir = Path(rom_dir)
    rom_files = list(rom_dir.rglob('*.*')) # Simple filter, can be improved

    with ThreadPoolExecutor(max_workers=threads) as executor:
        futures = [executor.submit(scrape_worker, client, rom, system_id, skip_existing) for rom in rom_files]

        with click.progressbar(as_completed(futures), length=len(rom_files), label="Scraping ROMs") as bar:
            for future in bar:
                result = future.result()
                # Progress bar is updated automatically, could log results if needed

    click.secho("Batch scraping complete.", fg="green")

def download_worker(client, rom_path, system_id, media_type, skip_existing):
    """Worker function for batch downloading."""
    metadata_file = rom_path.parent / f"{rom_path.stem}.metadata.yaml"
    if not metadata_file.exists():
        return f"Skipped (no metadata): {rom_path.name}"

    try:

        # Get media URL from local metadata to save API calls
        with open(metadata_file, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        if "medias" not in data or "error" in data:
            return f"Skipped (invalid metadata): {rom_path.name}"

        media_info = next((m for m in data['medias'] if m.get('type') == media_type), None)
        if not media_info:
            return f"Skipped (no '{media_type}'): {rom_path.name}"

        extension = Path(media_info['url']).suffix
        dest_path = rom_path.parent / f"{rom_path.stem}.{media_type}{extension}"

        if skip_existing and dest_path.exists() and dest_path.stat().st_size > 0:
            return f"Skipped (exists): {dest_path.name}"

        # We need a Media object for the download method
        from pyscreenscraper.models import Media
        media_obj = Media(**media_info)
        client.download_media(media_obj, dest_path, overwrite=True)
        return f"Downloaded '{media_type}' for {rom_path.name}"

    except Exception as e:
        return f"Failed {rom_path.name}: {e}"

@cli.command('batch-download')
@click.argument('rom_dir', type=click.Path(exists=True, file_okay=False, resolve_path=True))
@click.option('--system-id', required=True, type=int, help="Numerical ID for all ROMs in the directory.")
@click.option('--media-type', required=True, help="Type of media to download for all ROMs.")
@click.option('--threads', '-t', type=int, default=8, show_default=True, help="Number of concurrent download threads.")
@click.option('--skip-existing/--no-skip-existing', default=True, show_default=True, help="Skip ROMs with existing, non-empty media files.")
@click.pass_context
def batch_download(ctx, rom_dir, system_id, media_type, threads, skip_existing):
    """
    Recursively download media for all ROMs in a directory.

    This command relies on metadata files already being present from 'batch-scrape'.
    """
    client = get_client(ctx)
    rom_dir = Path(rom_dir)
    rom_files = list(rom_dir.rglob('*.*'))

    with ThreadPoolExecutor(max_workers=threads) as executor:
        futures = [executor.submit(download_worker, client, rom, system_id, media_type, skip_existing) for rom in rom_files]

        with click.progressbar(as_completed(futures), length=len(rom_files), label="Downloading Media") as bar:
            for future in bar:
                result = future.result()

    click.secho("Batch download complete.", fg="green")


if __name__ == '__main__':
    cli()
