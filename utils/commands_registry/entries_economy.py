# Holds the help fields for loot, inventory, sell, craft, gifts, and status, because economy-command help text changes with the server's voice and should stay out of the loot code.

# Help text for the command list and the guide.
# What to do: fill description, detailed_description, usage, and example.
# Why aliases stay: those strings are the words people type, including the other keyboard layout.
# moderator_only uses MODERATOR_ROLE_ID. Leave that flag unless you want to change who may run the command.

"""Registry of economy commands: loot and the games."""

from utils.economy_gates import DUELIST_ROLE_HINT, DUELIST_ROLE_REQUIRED, economy_channels_clause
from utils.keyboard_layout import command_aliases
from utils.settings import (
    LOOT_BULK_COST_COINS,
    LOOT_COST_COINS,
    LOOT_CRAFT_COST,
    LOOT_LEGENDARY_SURCHARGE_COINS,
    LOOT_SELL_ALL_COMMISSION_PERCENT,
    LOOT_SELL_COMMISSION_PERCENT,
    STATUS_BASE_COINS_PER_TICK,
    STATUS_CAP_BASE,
    STATUS_CAP_PER_ATTACK,
    STATUS_TICK_SECONDS,
)

ECO_CHANNELS = economy_channels_clause()
ROLE_DUELIST_REQUIRED = DUELIST_ROLE_REQUIRED

ECONOMY_COMMANDS = {
    # Help text for !loot.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'loot': {
        'description': (
            ""
            ""
        ),
        'detailed_description': (
            f'{ROLE_DUELIST_REQUIRED} '
            f' : {LOOT_COST_COINS}   {LOOT_LEGENDARY_SURCHARGE_COINS}   . '
            f'  `all`: {LOOT_BULK_COST_COINS}      . '
            ""
            f'   {ECO_CHANNELS}.'
        ),
        'usage': "",
        'example': '`!loot`\n`!loot 3`\n`!loot all`\n`/loot`',
        'aliases': command_aliases('loot', 'l', 'lt', 'лут', exclude='loot'),
        'moderator_only': False
    },
    # Help text for !inventory.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'inventory': {
        'description': (
            ""
            ""
        ),
        'detailed_description': (
            f'{ROLE_DUELIST_REQUIRED} '
            ""
            ""
            f'   : {LOOT_SELL_COMMISSION_PERCENT}%, '
            f' all (++): {LOOT_SELL_ALL_COMMISSION_PERCENT}%. '
            ""
            ""
            f': Rare {LOOT_CRAFT_COST["rare"]} Common, '
            f'Epic {LOOT_CRAFT_COST["epic"]} Rare, '
            f'Legendary {LOOT_CRAFT_COST["legendary"]} Epic, '
            f'Chromatic {LOOT_CRAFT_COST["chromatic"]} Legendary. '
            ""
            f'  ,  {ECO_CHANNELS}.'
        ),
        'usage': '!inventory',
        'example': "",
        'aliases': command_aliases(
            'inventory', 'inv', 'i', 'инвентарь', 'инв',
            'money', 'mny', 'монеты', 'деньги', 'мани',
            'sell', 'sll', 'продать', 'продажа',
            'gift', 'gft', 'подарок', 'подарить',
            'craft', 'k', 'crft', 'крафт',
            exclude='inventory',
        ),
        'moderator_only': False
    },
    # Help text for !poker.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'poker': {
        'description': (
            ""
            ""
        ),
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
            '\n\n'
            ""
            ""
            ""
            ""
            ""
            f'  {DUELIST_ROLE_HINT}  :   , '
            ""
            f'   {ECO_CHANNELS}. '
            ""
        ),
        'usage': "",
        'example': "",
        'aliases': command_aliases('poker', 'p', 'pkr', 'покер', 'кости', exclude='poker'),
        'moderator_only': False
    },
    # Help text for !status.
    # Fill description, detailed_description, usage, and example. Leave aliases as the words people type.
    'status': {
        'description': (
            ""
            ""
        ),
        'detailed_description': (
            f'{ROLE_DUELIST_REQUIRED} '
            ""
            f'    {STATUS_TICK_SECONDS // 60}     '
            ""
            f' : {STATUS_BASE_COINS_PER_TICK}    . '
            f': {STATUS_CAP_BASE} + {STATUS_CAP_PER_ATTACK} ×     +  . '
            ""
            ""
            ""
            ""
            ""
            ""
        ),
        'usage': '!status',
        'example': "",
        'aliases': command_aliases('status', 'sts', 'статус', exclude='status'),
        'moderator_only': False,
    },
}
