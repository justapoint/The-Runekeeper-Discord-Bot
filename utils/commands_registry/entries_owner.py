# Holds the help fields for owner commands, because owner-command help text should document dangerous tools without living inside those tools.

# Help text for the command list and the guide.
# What to do: fill description, detailed_description, usage, and example.
# Why aliases stay: those strings are the words people type, including the other keyboard layout.
# moderator_only uses MODERATOR_ROLE_ID. Leave that flag unless you want to change who may run the command.

from config import (
    COMMAND_PREFIX,
    GLOBAL_DUELS_LOCK_COMMAND_WORDS,
    GLOBAL_ECONOMY_WIPE_COMMAND_WORDS,
    GLOBAL_PURGE_COMMAND_WORDS,
)
from utils.keyboard_layout import command_aliases

GLOBAL_PURGE_GUIDE_INVOKE = f"{COMMAND_PREFIX}{' '.join(GLOBAL_PURGE_COMMAND_WORDS)}"
GLOBAL_ECONOMY_WIPE_GUIDE_INVOKE = (
    f"{COMMAND_PREFIX}{' '.join(GLOBAL_ECONOMY_WIPE_COMMAND_WORDS)}"
)
GLOBAL_DUELS_LOCK_GUIDE_INVOKE = (
    f"{COMMAND_PREFIX}{' '.join(GLOBAL_DUELS_LOCK_COMMAND_WORDS)}"
)

OWNER_COMMANDS = {
    # Help text for !setmoney.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'setmoney': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
            ""
        ),
        'usage': "",
        'example': "",
        'aliases': command_aliases('setmoney', 'smn', 'сетмани', 'установитьмани', exclude='setmoney'),
        'moderator_only': False,
        'owner_only': True
    },
    # Help text for !items.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'items': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
            ""
            ""
        ),
        'usage': "",
        'example': (
            '`!items add 5 Rare`\n'
            '`!items del half Common`\n'
            ""
        ),
        'aliases': command_aliases('items', 'itm', 'предметы', exclude='items'),
        'moderator_only': False,
        'owner_only': True
    },
    # Help text for !syncroles.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'syncroles': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
            ""
            ""
        ),
        'usage': '!syncroles',
        'example': "",
        'aliases': command_aliases(
            'syncroles', 'synclevels', 'slv', 'актуализация',
            exclude='syncroles',
        ),
        'moderator_only': False,
        'owner_only': True,
    },
    # Help text for !global_purge.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'global_purge': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
            ""
            '(`GLOBAL_PURGE_PASSWORD`).'
        ),
        'usage': GLOBAL_PURGE_GUIDE_INVOKE,
        'example': f'`{GLOBAL_PURGE_GUIDE_INVOKE}`',
        'aliases': [],
        'moderator_only': False,
        'owner_only': True,
        'guide_display_name': GLOBAL_PURGE_GUIDE_INVOKE,
    },
    # Help text for !global_economy_wipe.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'global_economy_wipe': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
            ""
            ""
            ""
            '(`GLOBAL_ECONOMY_WIPE_PASSWORD`).'
        ),
        'usage': GLOBAL_ECONOMY_WIPE_GUIDE_INVOKE,
        'example': f'`{GLOBAL_ECONOMY_WIPE_GUIDE_INVOKE}`',
        'aliases': [],
        'moderator_only': False,
        'owner_only': True,
        'guide_display_name': GLOBAL_ECONOMY_WIPE_GUIDE_INVOKE,
    },
    # Help text for !global_duels_lock.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'global_duels_lock': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
            ""
            ""
            ""
            '(`GLOBAL_ECONOMY_WIPE_PASSWORD`).'
        ),
        'usage': GLOBAL_DUELS_LOCK_GUIDE_INVOKE,
        'example': f'`{GLOBAL_DUELS_LOCK_GUIDE_INVOKE}`',
        'aliases': [],
        'moderator_only': False,
        'owner_only': True,
        'guide_display_name': GLOBAL_DUELS_LOCK_GUIDE_INVOKE,
    },
    # Help text for !tgrepostdebug.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'tgrepostdebug': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
        ),
        'usage': '!tgrepostdebug',
        'example': '`!tgrepostdebug`\n`!tgrd`',
        'aliases': command_aliases('tgrepostdebug', 'tgrd', 'тгрепост', exclude='tgrepostdebug'),
        'moderator_only': False,
        'owner_only': True,
    },
}
