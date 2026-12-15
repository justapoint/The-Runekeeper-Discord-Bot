# Checks the duelist role, the lock, and the one economy channel. Add an id to open a second channel, because loot, duels, and poker must refuse to run in the wrong channel, and duels must stop when they are locked.

"""Economy access: duelist role, duels lock, and economy channels."""

from __future__ import annotations

from discord.ext import commands

from ids import (
    CHANNEL_LEVEL_UP_ID,
    ROLE_CHANNEL_PROGRAMMING_ID,
    ROLE_INTERESTS_DUELIST_ID,
)

DUELIST_ROLE_MENTION = f'<@&{ROLE_INTERESTS_DUELIST_ID}>'
INTERESTS_CHANNEL_MENTION = f'<#{ROLE_CHANNEL_PROGRAMMING_ID}>'
# For one-off panels such as the command guide and the rules: a clickable role tag.
DUELIST_ROLE_HINT_GUIDE = f'{DUELIST_ROLE_MENTION} (  {INTERESTS_CHANNEL_MENTION})'
DUELIST_ROLE_REQUIRED_GUIDE = f'  {DUELIST_ROLE_HINT_GUIDE}.'
# Replies to a member: the role name and a link to the channel.
DUELIST_ROLE_HINT = f' (  {INTERESTS_CHANNEL_MENTION})'
DUELIST_ROLE_REQUIRED = f'     {DUELIST_ROLE_HINT}.'


def has_duelist_role(user) -> bool:
    """Returns whether this member has the duelist role, because loot, duels, and the danger line on the rank card are for duelists."""
    roles = getattr(user, 'roles', None)
    if not roles:
        return False
    return any(getattr(role, 'id', None) == ROLE_INTERESTS_DUELIST_ID for role in roles)


async def reject_if_not_duelist(target, user) -> bool:
    """Sends that refusal and returns True when the command should stop, because a member without the duelist role gets a short refusal instead of the command."""
    if has_duelist_role(user):
        return False
    from utils.temp_messages import send_temp_message
    await send_temp_message(target, DUELIST_ROLE_REQUIRED)
    return True


LOCKED_PREFIX_COMMANDS = frozenset({
    'duel', 'loot', 'inventory', 'status',
})

LOCKED_SLASH_NAMES = frozenset({
    'duel', 'дуэль',
    'loot', 'лут',
    'inventory', 'инвентарь',
    'money', 'монеты', 'мани',
    'sell', 'продать',
    'gift', 'подарок',
    'craft', 'крафт',
    'status', 'статус',
})

HIDDEN_FROM_PUBLIC_LISTS = frozenset({
    'duel', 'loot', 'inventory', 'status',
})


class DuelsLocked(commands.CheckFailure):
    """The duel lock hides this command from members."""


def duels_enabled() -> bool:
    """Returns that cache, and True until the cache has been loaded, because the duel lock is stored in the database and cached on the connection."""
    from utils.database import db
    cached = getattr(db, '_duels_enabled_cache', None)
    if cached is None:
        return True
    return bool(cached)


def apply_prefix_command_lock(bot: commands.Bot, *, enabled: bool) -> None:
    """Sets those commands hidden while duels are locked, because locking duels hides the economy prefix commands from the help list."""
    locked = not enabled
    for cmd in bot.walk_commands():
        if cmd.name in LOCKED_PREFIX_COMMANDS:
            cmd.hidden = locked


def strip_locked_slash_commands(bot: commands.Bot) -> None:
    """Removes each locked slash name, because locking duels removes the economy slash commands from the tree."""
    for name in LOCKED_SLASH_NAMES:
        bot.tree.remove_command(name)


async def restore_locked_slash_commands(bot: commands.Bot) -> None:
    """Asks the fun and loot cogs to register them again, because unlocking duels puts the slash commands back."""
    fun = bot.get_cog('Fun')
    loot = bot.get_cog('Loot')
    if fun is not None and hasattr(fun, 'register_duel_slash'):
        fun.register_duel_slash()
    if loot is not None and hasattr(loot, 'register_economy_slash'):
        loot.register_economy_slash()


def channel_mention(channel_id: int | None, fallback: str) -> str:
    """Returns the channel mention, or the fallback text when the id is empty, because messages should link a channel when its id is set."""
    if channel_id:
        return f'<#{int(channel_id)}>'
    return fallback


# One channel where loot, inventory, duels, poker, and status run.
# Add another id to this tuple to open the same commands in a second channel.
ECONOMY_CHANNEL_IDS = (
    CHANNEL_LEVEL_UP_ID,
)


def economy_channel_ids() -> set[int]:
    """Returns those ids, skipping blanks, because loot, duels, poker, and status run only in the channels listed for the economy."""
    return {int(channel_id) for channel_id in ECONOMY_CHANNEL_IDS if channel_id}


def is_economy_channel(channel) -> bool:
    """Returns True when this channel is one of those ids, because a command has to know if it was typed in an economy channel."""
    channel_id = getattr(channel, 'id', None) if channel is not None else None
    if channel_id is None:
        return False
    return int(channel_id) in economy_channel_ids()


def economy_channels_clause(separator: str = "") -> str:
    """Joins those channel mentions with the separator, because error text names the channels where the command is allowed."""
    parts = [channel_mention(channel_id, '') for channel_id in ECONOMY_CHANNEL_IDS]
    parts = [part for part in parts if part]
    if parts:
        return separator.join(parts)
    return ""


def economy_channels_short(separator: str = ' / ') -> str:
    """Joins those mentions, because command descriptions need a short list of the economy channels."""
    parts = [channel_mention(channel_id, '') for channel_id in ECONOMY_CHANNEL_IDS if channel_id]
    return separator.join(parts)


def format_channels_message(template: str) -> str:
    """Fills that placeholder, because templates keep a {channels} placeholder for the economy channels."""
    return template.format(channels=economy_channels_clause())
