# Merges the category files and answers who may run a command, because help, the guide, and permission checks need one combined list of commands.

from ids import MODERATOR_ROLE_ID, OWNER_ID

from .entries_fun import FUN_COMMANDS
from .entries_economy import ECONOMY_COMMANDS
from .entries_meta import META_COMMANDS, UTILITY_COMMANDS
from .entries_levels import LEVELS_COMMANDS
from .entries_owner import OWNER_COMMANDS
from .entries_moderation import MODERATION_COMMANDS

ALL_COMMANDS = {
    **UTILITY_COMMANDS,
    **FUN_COMMANDS,
    **ECONOMY_COMMANDS,
    **META_COMMANDS,
    **LEVELS_COMMANDS,
    **OWNER_COMMANDS,
    **MODERATION_COMMANDS,
}


def is_owner(member):
    """Returns whether this member is the bot owner."""
    if not OWNER_ID or not member:
        return False
    return member.id == OWNER_ID


def is_moderator(member):
    """Returns whether this member has the moderator role."""
    if not MODERATOR_ROLE_ID or not member:
        return False
    role = member.guild.get_role(MODERATOR_ROLE_ID)
    if not role:
        return False
    return role in member.roles


def can_use_command(member, command_name):
    """Returns whether this member may run the command."""
    if not command_name in ALL_COMMANDS:
        return False

    cmd_info = ALL_COMMANDS[command_name]

    if cmd_info.get('owner_only', False):
        return is_owner(member)

    # The owner may run every command.
    if is_owner(member):
        return True

    if cmd_info['moderator_only']:
        return is_moderator(member)

    from utils.economy_gates import HIDDEN_FROM_PUBLIC_LISTS, duels_enabled
    if (
        command_name in HIDDEN_FROM_PUBLIC_LISTS
        and not duels_enabled()
        and not is_owner(member)
    ):
        return False

    # Ordinary commands are open to everyone.
    return True


def get_all_commands():
    """Returns commands for public lists, hiding duel commands while duels are locked."""
    from utils.economy_gates import HIDDEN_FROM_PUBLIC_LISTS, duels_enabled
    if duels_enabled():
        return ALL_COMMANDS
    return {
        name: info
        for name, info in ALL_COMMANDS.items()
        if name not in HIDDEN_FROM_PUBLIC_LISTS
    }


__all__ = [
    'ALL_COMMANDS',
    'can_use_command',
    'get_all_commands',
    'is_owner',
    'is_moderator',
]
