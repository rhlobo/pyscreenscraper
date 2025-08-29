# pyscreenscraper/enums.py

"""
This module defines enumerations for standardized values used in the
ScreenScraper.fr API, such as media types and regions.

Using enums instead of raw strings helps prevent typos and makes the client's
interface clearer and more self-documenting.
"""

from enum import Enum, IntEnum


class MediaType(str, Enum):
    """
    Enumeration of the known media types available from the API.

    These values are used in the 'type' attribute of Media objects.
    """
    BOX_2D = "box-2D"
    BOX_3D = "box-3D"
    BEZEL = "bezel"
    CARTRIDGE = "cartridge"
    FANART = "fanart"
    HISTORICAL = "historical"
    MANUAL = "manual"
    MAP = "map"
    MARQUEE = "marquee"
    MIX_RBV1 = "mixrbv1"
    MIX_RBV2 = "mixrbv2"
    PC_ENGINE_FAN = "pcenginefan"
    SCREENSHOT = "screenshot"
    STEAMGRID = "steamgrid"
    TITLESHOT = "titleshot"
    VIDEO = "video"
    VIDEO_NORMALIZED = "video-normalized"
    WHEEL = "wheel"
    WHEEL_CARBON = "wheel-carbon"
    WHEEL_STEEL = "wheel-steel"


class Region(str, Enum):
    """
    Enumeration of common region codes.

    These are used to specify preference in search queries and to identify
    the region of a specific game or media asset.
    """
    USA = "us"
    EUROPE = "eu"
    JAPAN = "jp"
    WORLD = "wor"
    AUSTRALIA = "au"
    SPAIN = "es"
    FRANCE = "fr"
    GERMANY = "de"
    ITALY = "it"
    NETHERLANDS = "nl"
    UNITED_KINGDOM = "uk"
    KOREA = "kr"
    CHINA = "cn"
    BRAZIL = "br"
    SCANDINAVIA = "ss"
    SWEDEN = "se"
    DENMARK = "dk"
    FINLAND = "fi"
    NORWAY = "no"


class Language(str, Enum):
    """
    Enumeration of supported languages for text metadata.
    """
    ENGLISH = "en"
    FRENCH = "fr"
    SPANISH = "es"
    GERMAN = "de"
    ITALIAN = "it"
    PORTUGUESE = "pt"
    JAPANESE = "ja"


class System(IntEnum):
    """Enumeration of ScreenScraper.fr System IDs."""
    SUPER_NINTENDO = 4
    NINTENDO_64 = 14
    WII = 15
    GAME_BOY = 9
    GAME_BOY_COLOR = 10
    GAME_BOY_ADVANCE = 12
    NINTENDO_DS = 20
    VIRTUAL_BOY = 11
    GAME_AND_WATCH = 52
    SEGA_MASTER_SYSTEM = 2
    SEGA_GENESIS = 1
    SEGA_32X = 19
    SEGA_CD = 20
    SEGA_SATURN = 18
    SEGA_DREAMCAST = 23
    SEGA_GAME_GEAR = 21
    PLAYSTATION = 22
    PLAYSTATION_2 = 24
    PLAYSTATION_3 = 25
    PLAYSTATION_PORTABLE = 26
    NEO_GEO = 142
    NEO_GEO_POCKET = 27
    NEO_GEO_POCKET_COLOR = 28
    PC_ENGINE_TURBOGRAFX_16 = 31
    PC_ENGINE_SUPERGRAFX = 105
    WONDERSWAN = 43
    WONDERSWAN_COLOR = 44
    ATARI_2600 = 29
    ATARI_5200 = 40
    ATARI_7800 = 41
    ATARI_LYNX = 42
    COLECOVISION = 48
    INTELLIVISION = 115
    VECTREX = 102
    AMSTRAD_CPC = 65
    COMMODORE_64 = 70
    MSX = 113
    MSX2 = 116
    ZX_SPECTRUM = 76
    APPLE_II = 86
    DOS = 135
    WINDOWS = 136
    MAME = 75
    FINALBURN_ALPHA = 81
    FINALBURN_NEO = 264
    NINTENDO_ENTERTAINMENT_SYSTEM = 3
    NINTENDO_GAMECUBE = 13
    NINTENDO_3DS = 49
    NINTENDO_WII_U = 16
    NINTENDO_SWITCH = 270
    PLAYSTATION_4 = 255
    PLAYSTATION_5 = 296
    PLAYSTATION_VITA = 63
    XBOX = 32
    XBOX_360 = 33
    XBOX_ONE = 256
    AMIGA = 64
    ACORN_ARCHIMEDES = 90
    ACORN_ATOM = 92
    ACORN_ELECTRON = 95
    ACORN_BBC_MICRO = 93
    AQUARIUS = 159
    ATARI_800 = 45
    ATARI_JAGUAR = 34
    ATARI_ST = 46
    BALLY_ASTROCADE = 160
    CAMPUTER_LYNX = 161
    CASIO_PV_1000 = 210
    CASIO_LOOPY = 209
    CHANNEL_F = 88
    COMMODORE_16 = 162
    COMMODORE_PET = 166
    COMMODORE_PLUS_4 = 162
    COMMODORE_VIC_20 = 72
    CREATRONIC_MEGA_DUCK = 207
    DRAGON_32_64 = 69
    EMERSON_ARCADIA_2001 = 163
    FUJITSU_FM_TOWNS = 85
    FUJITSU_FM_7 = 164
    GAMEPARK_32 = 47
    HARTUNG_GAME_MASTER = 208
    LEAPFROG_LEAPSTER = 217
    LEAPFROG_DIDJ = 218
    MAGNAVOX_ODYSSEY_2 = 104
    MATTEL_HYPERSCAN = 165
    MICROSOFT_XBOX_SERIES = 297
    NEC_PC_FX = 74
    NOKIA_N_GAGE = 35
    ORIC_ATMOS = 100
    PHILIPS_CD_I = 131
    PHILIPS_VIDEOPAC = 104
    SAM_COUPE = 167
    SHARP_X1 = 168
    SHARP_X68000 = 79
    SINCLAIR_ZX81 = 77
    SNK_NEO_GEO_CD = 73
    TANGERINE_ORIC = 100
    TANDY_TRS_80_COLOR_COMPUTER = 68
    TEXAS_INSTRUMENTS_TI_99 = 169
    THOMSON_MO5 = 101
    TIGER_GAME_COM = 36
    VTECH_CREATIVISION = 170
    VTECH_VSMILE = 157
    WATARA_SUPERVISION = 171
    OPENBOR = 249
    SOLARUS = 250
    EASYRPG = 251
    TIC_80 = 258
    PICO_8 = 248
    UZEBOX = 252
    LUTRO = 253
    SCUMMVM = 125
    DOOM = 139
    QUAKE = 214
    PORTS = 135  # Often aliased to DOS for simplicity in some frontends
    AMIGA_CD32 = 130
    APPLE_IIGS = 204
    BANDAI_PLAYDIA = 206
    COMMODORE_AMIGA_CDTV = 129
    COMMODORE_MAX_MACHINE = 280
    EPOCH_SUPER_CASSETTE_VISION = 158
    GCE_VECTREX = 102
    NINTENDO_64DD = 153
    NINTENDO_FAMILY_COMPUTER_DISK_SYSTEM = 151
    NINTENDO_POKEMON_MINI = 203
    PC_ENGINE_CD = 152
    SEGA_NAOMI = 211
    SEGA_PICO = 155
    SEGA_SG_1000 = 109
    TIGER_TELEMATICS_GIZMONDO = 37
    TOMY_TUTOR = 172
    # Add more as they become available...
