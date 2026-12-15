# Holds the help fields for help, ping, suggestions, and appeals, because help and utility command descriptions belong with the registry, where the command list reads them.

# Help text for the command list and the guide.
# What to do: fill description, detailed_description, usage, and example.
# Why aliases stay: those strings are the words people type, including the other keyboard layout.
# moderator_only uses MODERATOR_ROLE_ID. Leave that flag unless you want to change who may run the command.

from utils.keyboard_layout import command_aliases

UTILITY_COMMANDS = {
    # Help text for !ping.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'ping': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
        ),
        'usage': '!ping',
        'example': "",
        'aliases': command_aliases('ping', 'png', 'пинг', exclude='ping'),
        'moderator_only': True
    },
    # Help text for !clear.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'clear': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
            ""
        ),
        'usage': "",
        'example': "",
        'aliases': command_aliases('clear', 'clr', 'очистить', exclude='clear'),
        'moderator_only': True
    },
}

META_COMMANDS = {
    # Help text for !help.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'help': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
            ""
        ),
        'usage': '!help',
        'example': "",
        'aliases': command_aliases('help', 'hlp', 'помощь', 'хелп', exclude='help'),
        'moderator_only': False
    },
    # Help text for !c.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'c': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
            ""
            ""
            ""
        ),
        'usage': "",
        'example': "",
        'aliases': command_aliases('c', 'chk', 'check', 'проверка', exclude='c'),
        'moderator_only': False
    },
    # Help text for !suggestion.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'suggestion': {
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
            ""
            ""
            ""
            ""
        ),
        'aliases': command_aliases('suggestion', 'sug', 'предложение', exclude='suggestion'),
        'moderator_only': False
    },
    # Help text for !appeal.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'appeal': {
        'description': "",
        'detailed_description': (
            ""
            ""
            ""
            ""
            ""
        ),
        'usage': '!appeal <male|female|unknown>',
        'example': "",
        'aliases': command_aliases('appeal', 'apl', 'местоимение', exclude='appeal'),
        'moderator_only': False
    },
}
