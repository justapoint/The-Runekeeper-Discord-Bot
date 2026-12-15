# Loads .env and exposes those values under names the rest of the bot imports, because the token, database login, and command prefix must be read once, before any feature starts.

"""Bot configuration.

Copy .env.example to .env and fill it. Do not put secrets in this file.
This file reads .env itself, so you do not need python-dotenv.
An empty token or database name makes startup fail on purpose. An empty channel id is handled in ids.py and just turns that output off.
"""

import os
from pathlib import Path


def _load_dotenv() -> None:
    """Loads .env from the project folder. Existing variables stay, notes starting with # are skipped, and quotes around a value are stripped, because the token and database login live in .env and have to be in the environment before anything else reads them."""
    env_path = Path(__file__).resolve().parent / ".env"
    if not env_path.is_file():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            continue
        if value and len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        os.environ.setdefault(key, value)


def _env_int(name: str, default: int) -> int:
    # Numbers in .env arrive as text. Blank or broken text falls back to default instead of crashing startup.
    """Returns the integer from the environment, or the default when the value is missing or not a number, because numbers in .env arrive as text, and a blank value should fall back instead of crashing startup."""
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError:
        return default


_load_dotenv()

# Bot login token from the Discord developer portal. Empty means the bot cannot log in.
DISCORD_TOKEN = os.environ.get("DISCORD_TOKEN", "")
# Prefix for text commands. "!" is the default, so !profile works. Slash commands do not use this.
COMMAND_PREFIX = os.environ.get("COMMAND_PREFIX", "!")

# YouTube Data API v3 key. Empty turns video checks off. The bot still runs.
YOUTUBE_API_KEY = os.environ.get("YOUTUBE_API_KEY", "")

# MySQL connection. The bot creates its tables on connect. This is MySQL, through aiomysql.
# DB_NAME has no default on purpose. A blank name should not open someone else's database.
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = _env_int("DB_PORT", 3306)
DB_USER = os.environ.get("DB_USER", "root")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
DB_NAME = os.environ.get("DB_NAME", "")

# Owner purge command. The words below are the command shape. The password is GLOBAL_PURGE_PASSWORD in .env.
# Why split: the word order can be shown in the command list. The password must stay only in .env.
# Change the words if you want a different phrase. Keep them a tuple of separate words, in order.
GLOBAL_PURGE_COMMAND_WORDS = (
    'rune',
    'global',
    'inactive',
    'member',
    'purge',
    'protocol',
)
GLOBAL_PURGE_PASSWORD = os.environ.get("GLOBAL_PURGE_PASSWORD", "")

# Owner economy wipe. Same idea as purge: words here, password only in .env.
# Why a second password: wiping coins is a different action from kicking inactive members.
GLOBAL_ECONOMY_WIPE_COMMAND_WORDS = (
    'rune',
    'global',
    'economy',
    'duel',
    'wipe',
    'protocol',
)
GLOBAL_ECONOMY_WIPE_PASSWORD = os.environ.get("GLOBAL_ECONOMY_WIPE_PASSWORD", "")

# Turns duels on or off for the whole server. Uses the economy wipe password, not a third secret.
# Why the same password: both commands change the economy, and one less secret is easier to keep.
GLOBAL_DUELS_LOCK_COMMAND_WORDS = (
    'rune',
    'global',
    'duel',
    'feature',
    'lock',
    'protocol',
)
