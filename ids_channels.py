# Turns each channel and audit name from .env into an integer. Empty stays 0 and that output stays off, because channel numbers differ on every server, so they belong in .env and only one file should read them.

import os


def _env_int(name: str, default: int) -> int:
    # Read one id from .env. An empty value, or a value that is not a number, becomes default.
    # Default here is 0. The bot treats 0 as "this output is off", so a blank .env does not post to a random channel.
    """Returns that integer, or the default when the value is empty or not a number, because channel ids come from .env as text, and a blank value means that output stays off."""
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError:
        return default


# Discord channel ids. Put the number in .env under the same name. Do not hardcode it here.
# How to copy an id: turn on Developer Mode in Discord, right click the channel, Copy Channel ID.
# Two names with the same id send both outputs into one channel.
# Leave an id empty to turn that output off.

# Audit logs. Each one is a channel that receives a copy of that kind of event.
AUDIT_AVATAR_NICK_ID = _env_int("AUDIT_AVATAR_NICK_ID", 0)  # Avatar and nickname changes.
AUDIT_BAN_LEAVE_ID = _env_int("AUDIT_BAN_LEAVE_ID", 0)  # Bans and members leaving. One channel for both.
AUDIT_JOIN_ID = _env_int("AUDIT_JOIN_ID", 0)  # Members joining.
AUDIT_ROLES_PERMISSIONS_ID = _env_int("AUDIT_ROLES_PERMISSIONS_ID", 0)  # Role and permission changes.
AUDIT_VOICE_ID = _env_int("AUDIT_VOICE_ID", 0)  # Voice channel joins, leaves, and moves.

# Server channels the bot reads or writes.
CATEGORY_VOICE_CHANNELS_ID = _env_int("CATEGORY_VOICE_CHANNELS_ID", 0)  # Category where personal voice rooms are created.
CHANNEL_CHECK_ID = _env_int("CHANNEL_CHECK_ID", 0)  # Moderation reports from the check command.
CHANNEL_COMMANDS_ID = _env_int("CHANNEL_COMMANDS_ID", 0)  # Full command list panel.
CHANNEL_BOT_COMMANDS_ID = _env_int("CHANNEL_BOT_COMMANDS_ID", 0)  # Short command panel, grouped for members.
CHANNEL_GUIDE_ID = _env_int("CHANNEL_GUIDE_ID", 0)  # Guide panel.
CHANNEL_FREE_GAMES_NOTIFICATIONS_ID = _env_int("CHANNEL_FREE_GAMES_NOTIFICATIONS_ID", 0)  # Free game posts.
CHANNEL_LEVEL_UP_ID = _env_int("CHANNEL_LEVEL_UP_ID", 0)  # Level mail. Also one of the two channels where economy commands work.
CHANNEL_TRASH_ID = _env_int("CHANNEL_TRASH_ID", 0)  # Second economy channel: inventory, sell, loot, and similar.
CHANNEL_LOOT_CATALOG_ID = _env_int("CHANNEL_LOOT_CATALOG_ID", 0)  # Item catalog panel.
CHANNEL_RULES_ID = _env_int("CHANNEL_RULES_ID", 0)  # Rules panel. If 0, the bot also looks for a channel named rules.
CHANNEL_TEXT_ID = _env_int("CHANNEL_TEXT_ID", 0)  # Main chat. Level xp from messages is counted here.
CHANNEL_VOICE_ID = _env_int("CHANNEL_VOICE_ID", 0)  # Voice lobby. Joining it creates a personal room in the category above.
CHANNEL_YOUTUBE_NOTIFICATIONS_ID = _env_int("CHANNEL_YOUTUBE_NOTIFICATIONS_ID", 0)  # Where new videos are posted.
CHANNEL_TELEGRAM_NOTIFICATIONS_ID = _env_int("CHANNEL_TELEGRAM_NOTIFICATIONS_ID", 0)  # Where Telegram posts are copied.
CHANNEL_DB_BACKUP_ID = _env_int("CHANNEL_DB_BACKUP_ID", 0)  # Where the database backup file is sent.
CHANNEL_RECOMMENDATIONS_ID = _env_int("CHANNEL_RECOMMENDATIONS_ID", 0)  # Where !suggestion posts land.
CHANNEL_GUILDS_ID = _env_int("CHANNEL_GUILDS_ID", 0)  # Guild direction panel and buttons.

# One channel for the role-button panel. Copy this line, import it in ids.py,
# and add another dict in ROLE_PANELS inside cogs/role_assignment.py to post a second panel.
ROLE_CHANNEL_PROGRAMMING_ID = _env_int("ROLE_CHANNEL_PROGRAMMING_ID", 0)
