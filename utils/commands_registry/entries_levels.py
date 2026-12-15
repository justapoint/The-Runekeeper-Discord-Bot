# Holds the help fields for profile, leaderboard, and rank, because level-command help text changes with the server's voice and should stay out of the xp code.

# Help text for the command list and the guide.
# What to do: fill description, detailed_description, usage, and example.
# Why aliases stay: those strings are the words people type, including the other keyboard layout.
# moderator_only uses MODERATOR_ROLE_ID. Leave that flag unless you want to change who may run the command.

from utils.keyboard_layout import command_aliases
from utils.settings import (
    LEVEL_BASE,
    LEVEL_MULTIPLIER,
    LEVELS_XP_COOLDOWN,
    LEVELS_VOICE_XP_TICK_SECONDS,
    XP_PER_MESSAGE_MIN,
    XP_PER_MESSAGE_MAX,
)

LEVELS_COMMANDS = {
    # Help text for !leaderboard.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'leaderboard': {
        'description': (
            ""
            ""
        ),
        'detailed_description': (
            ""
            ""
            ""
        ),
        'usage': '!leaderboard',
        'example': "",
        'aliases': command_aliases(
            'leaderboard', 'levels', 'lvl', 'топ', 'уровни', 'лидерборд',
            exclude='leaderboard',
        ),
        'moderator_only': False
    },
    # Help text for !setlevel.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'setlevel': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
            ""
        ),
        'usage': "",
        'example': "",
        'aliases': command_aliases('setlevel', 'stl', 'установить', exclude='setlevel'),
        'moderator_only': False,
        'owner_only': True
    },
    # Help text for !profile.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'profile': {
        'description': (
            ""
            ""
        ),
        'detailed_description': (
            ""
            f'  : {XP_PER_MESSAGE_MIN}  {XP_PER_MESSAGE_MAX} '
            f'( {XP_PER_MESSAGE_MIN}),     {LEVELS_XP_COOLDOWN} . '
            f'    {XP_PER_MESSAGE_MIN}  {XP_PER_MESSAGE_MAX}, '
            f'    {LEVELS_VOICE_XP_TICK_SECONDS:.1f} . '
            f'      '
            f'{LEVEL_BASE} × {LEVEL_MULTIPLIER}^(-1) .'
        ),
        'usage': "",
        'example': "",
        'aliases': command_aliases(
            'profile', 'prof', 'prf', 'профиль',
            'stats', 'stt', 'стата', 'статистика',
            'rank', 'rnk', 'уровень', 'ранг',
            exclude='profile',
        ),
        'moderator_only': False
    },
}
