# Holds those labels and the rarity aliases, because sell labels, craft labels, and rarity words people type are wording, so they stay out of the sale math.

# What to do: replace every "" with your own sentence.
# Why it is empty: this copy ships without the author's wording, so you write yours.
# Why the bot still runs: a blank sentence is skipped, so that reply stays quiet.
# A list of "" is random variants. Copy a line to add one. Delete a line to remove one.
# Keep {curly} names exactly. The bot fills them. A renamed placeholder comes out blank.

from utils.items import RarityKey

CATALOG_MESSAGE_MAX_LEN = 1800
INVENTORY_FIELD_MAX = 1024


LOOT_EMBED_WHITE = 0xFFFFFF
LOOT_EMBED_CHROMATIC = 0x22C55E

BULK_SELL_RARITIES: frozenset[RarityKey] = frozenset({'common', 'rare', 'epic'})
SELECT_SELL_RARITIES: frozenset[RarityKey] = frozenset({'legendary', 'chromatic'})
SELL_CANCEL_VALUE = '__cancel__'
SELL_ALL_VALUE = '__all__'
SELL_RARITY_BUTTON_LABELS: dict[RarityKey, str] = {
    'common': "",
    'rare': "",
    'epic': "",
    'legendary': "",
    'chromatic': "",
}

# Label on the sell-all button. A blank label hides it. The coin emoji next to it can stay.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SELL_ALL_BUTTON_LABEL = ""
SELL_ALL_BUTTON_EMOJI = '🪙'
GIFT_CANCEL_VALUE = '__cancel__'
GIFT_SELECT_MAX_ITEMS = 24
LOOT_ALL_ALIASES: frozenset[str] = frozenset({'all', 'все', 'всё'})
CRAFTABLE_RARITIES: tuple[RarityKey, ...] = ('rare', 'epic', 'legendary', 'chromatic')

RARITY_ALIASES: dict[str, RarityKey] = {
    'common': 'common',
    'обычная': 'common',
    'обычный': 'common',
    'обыч': 'common',
    'c': 'common',
    'rare': 'rare',
    'редкая': 'rare',
    'редкий': 'rare',
    'редк': 'rare',
    'r': 'rare',
    'epic': 'epic',
    'эпическая': 'epic',
    'эпический': 'epic',
    'эпик': 'epic',
    'e': 'epic',
    'legendary': 'legendary',
    'легендарная': 'legendary',
    'легендарный': 'legendary',
    'легендарка': 'legendary',
    'лег': 'legendary',
    'l': 'legendary',
    'chromatic': 'chromatic',
    'хроматическая': 'chromatic',
    'хроматический': 'chromatic',
    'хром': 'chromatic',
    'chroma': 'chromatic',
}
