# Re-exports every id from ids_channels.py and ids_roles.py, plus the owner id, because features should ask for a channel or role by one name, without caring which file stored the number.

# One import point for every Discord id.
# The numbers themselves are read in ids_channels.py and ids_roles.py from .env.
# Other files do `from ids import CHANNEL_TEXT_ID` so they do not care which file defined it.
# Add a new id in those files, then add its name to the import list below, or the rest of the bot cannot see it.

import os
def _env_int(name: str, default: int) -> int:
    """Returns that integer, or the default when the value is empty or not a number, because channel and role ids come from .env as text."""
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError:
        return default



from ids_channels import (
    AUDIT_AVATAR_NICK_ID,
    AUDIT_BAN_LEAVE_ID,
    AUDIT_JOIN_ID,
    AUDIT_ROLES_PERMISSIONS_ID,
    AUDIT_VOICE_ID,
    CATEGORY_VOICE_CHANNELS_ID,
    CHANNEL_CHECK_ID,
    CHANNEL_COMMANDS_ID,
    CHANNEL_BOT_COMMANDS_ID,
    CHANNEL_FREE_GAMES_NOTIFICATIONS_ID,
    CHANNEL_GUIDE_ID,
    CHANNEL_GUILDS_ID,
    CHANNEL_LEVEL_UP_ID,
    CHANNEL_TRASH_ID,
    CHANNEL_LOOT_CATALOG_ID,
    CHANNEL_RULES_ID,
    CHANNEL_TEXT_ID,
    CHANNEL_VOICE_ID,
    CHANNEL_YOUTUBE_NOTIFICATIONS_ID,
    CHANNEL_TELEGRAM_NOTIFICATIONS_ID,
    CHANNEL_DB_BACKUP_ID,
    CHANNEL_RECOMMENDATIONS_ID,
    ROLE_CHANNEL_PROGRAMMING_ID,
)
from ids_roles import (
    MODERATOR_ROLE_ID,
    ROLE_1_PYTHON_ID,
    ROLE_INTERESTS_DUELIST_ID,
    GUILD_ROLE_PROGRAMMING_ID,
    ROLE_COMM_LEVEL_25_ID,
    ROLE_COMM_LEVEL_50_ID,
    ROLE_COMM_LEVEL_75_ID,
    ROLE_COMM_LEVEL_100_ID,
)

# Your Discord user id. Owner-only commands (set level, set money, wipe, purge) check this.
# 0 means those commands have no owner, so they refuse everyone. That is safer than a leftover real id.
OWNER_ID = _env_int("OWNER_ID", 0)
