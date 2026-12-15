# Holds the help fields for reports and clear, because moderation help text has to describe who may run the command, separate from the report code.

# Help text for the command list and the guide.
# What to do: fill description, detailed_description, usage, and example.
# Why aliases stay: those strings are the words people type, including the other keyboard layout.
# moderator_only uses MODERATOR_ROLE_ID. Leave that flag unless you want to change who may run the command.

from utils.keyboard_layout import command_aliases

MODERATION_COMMANDS = {
    # Help text for !automod.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'automod': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
            ""
            ""
        ),
        'usage': '!automod [on | off]',
        'example': "",
        'aliases': command_aliases('automod', 'atm', 'автомод', 'автомодерация', exclude='automod'),
        'moderator_only': True
    },
    # Help text for !wordgc.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'wordgc': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
        ),
        'usage': '!wordgc',
        'example': "",
        'aliases': command_aliases('wordgc', 'wgc', 'словочистка', exclude='wordgc'),
        'moderator_only': True
    },
    # Help text for !dbgc.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'dbgc': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
        ),
        'usage': '!dbgc',
        'example': "",
        'aliases': command_aliases('dbgc', 'dbg', 'чисткабазы', exclude='dbgc'),
        'moderator_only': True
    },
    # Help text for !freegamesdebug.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'freegamesdebug': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
        ),
        'usage': "",
        'example': '`!freegamesdebug`\n`!fgd 3`',
        'aliases': command_aliases('freegamesdebug', 'fgd', 'фригеймдебаг', exclude='freegamesdebug'),
        'moderator_only': True,
    },
    # Help text for !backuptime.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'backuptime': {
        'description': "",
        'detailed_description': (
            ""
            ""
        ),
        'usage': '!backuptime',
        'example': "",
        'aliases': command_aliases('backuptime', 'bkt', 'бекапвремя', exclude='backuptime'),
        'moderator_only': True,
    },
    # Help text for !backupnow.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'backupnow': {
        'description': "",
        'detailed_description': (
            ""
            ""
        ),
        'usage': '!backupnow',
        'example': "",
        'aliases': command_aliases('backupnow', 'bkn', 'бекапсейчас', exclude='backupnow'),
        'moderator_only': True,
    },
}
