# Holds the help fields for ball, dice, memes, duels, and poker, because fun-command help text changes with the server's voice and should stay out of the command code.

# Help text for the command list and the guide.
# What to do: fill description, detailed_description, usage, and example.
# Why aliases stay: those strings are the words people type, including the other keyboard layout.
# moderator_only uses MODERATOR_ROLE_ID. Leave that flag unless you want to change who may run the command.

from utils.keyboard_layout import command_aliases
from utils.settings import (
    DUEL_COOLDOWN,
    DUEL_SELECT_MAX,
    DUEL_WIN_COINS,
)
from utils.economy_gates import DUELIST_ROLE_REQUIRED

ROLE_DUELIST_REQUIRED = DUELIST_ROLE_REQUIRED

FUN_COMMANDS = {
    # Help text for !ball.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'ball': {
        'description': "",
        'detailed_description': (
            ""
            ""
        ),
        'usage': "",
        'example': "",
        'aliases': command_aliases('ball', 'b', 'bl8', 'шар', exclude='ball'),
        'moderator_only': False
    },
    # Help text for !choose.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'choose': {
        'description': "",
        'detailed_description': (
            ""
            ""
        ),
        'usage': "",
        'example': "",
        'aliases': command_aliases('choose', 'chs', 'выбрать', 'выбор', exclude='choose'),
        'moderator_only': False
    },
    # Help text for !roll.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'roll': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
        ),
        'usage': "",
        'example': "",
        'aliases': command_aliases('roll', 'r', 'rll', 'кинь', exclude='roll'),
        'moderator_only': False
    },
    # Help text for !meme.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'meme': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
            ""
            ""
            ""
            ""
            ""
            ""
            ""
            ""
            ""
            ""
            ""
            ""
            ""
        ),
        'usage': "",
        'example': (
            '`!meme bonk`\n'
        ),
        'aliases': command_aliases('meme', 'm', 'mem', 'мем', exclude='meme'),
        'moderator_only': False
    },
    # Help text for !duel.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'duel': {
        'description': (
            ""
            ""
        ),
        'detailed_description': (
            f'{ROLE_DUELIST_REQUIRED} '
            f'   .    {DUEL_SELECT_MAX},    {DUEL_SELECT_MAX}. '
            f': {DUEL_WIN_COINS}     (       ). '
            ""
            ""
            f' {DUEL_COOLDOWN} . '
            ""
        ),
        'usage': '!duel',
        'example': "",
        'aliases': command_aliases('duel', 'd', 'due', 'дуэль', exclude='duel'),
        'moderator_only': False
    },
}
