# Lists the items and rolls one when loot or a sale asks, because the actual item list is data, so rolls and shops read it from here.

# What to do: replace every "" with your own sentence.
# Why it is empty: this copy ships without the author's wording, so you write yours.
# Why the bot still runs: a blank sentence is skipped, so that reply stays quiet.
# A list of "" is random variants. Copy a line to add one. Delete a line to remove one.
# Keep {curly} names exactly. The bot fills them. A renamed placeholder comes out blank.

from __future__ import annotations

from utils.random_utils import choice, randint

from .core import ItemBonus, ItemDef, RARITIES, RARITY_ORDER, RarityKey


GENERIC_RARITY_IDS: frozenset[RarityKey] = frozenset({'common', 'rare', 'epic'})
NAMED_RARITY_IDS: frozenset[RarityKey] = frozenset({'legendary', 'chromatic'})

FLAVOR_NAMES: dict[RarityKey, tuple[str, ...]] = {
    'common': (
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
    ),
    'rare': (
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
    ),
    'epic': (
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
    ),
}

ITEMS: tuple[ItemDef, ...] = (
    ItemDef(item_id='common', name="", rarity='common'),
    ItemDef(item_id='rare', name="", rarity='rare'),
    ItemDef(item_id='epic', name="", rarity='epic'),
    ItemDef(
        item_id='legendary_pair_luck',
        name="",
        rarity='legendary',
        bonus=ItemBonus(kind='self', value=1),
    ),
    ItemDef(
        item_id='legendary_pair_curse',
        name="",
        rarity='legendary',
        bonus=ItemBonus(kind='opponent', value=1),
    ),
    ItemDef(
        item_id='legendary_trio_dawn',
        name="",
        rarity='legendary',
        bonus=ItemBonus(kind='tick_flat', value=10),
    ),
    ItemDef(
        item_id='legendary_cap_purse',
        name="",
        rarity='legendary',
        bonus=ItemBonus(kind='cap_bonus', value=100),
    ),
    ItemDef(
        item_id='legendary_ward_loss',
        name="",
        rarity='legendary',
        bonus=ItemBonus(kind='loss_cut', value=1),
    ),
    ItemDef(
        item_id='chromatic_pair_power',
        name="",
        rarity='chromatic',
        bonus=ItemBonus(kind='tick_percent', value=5),
    ),
    ItemDef(
        item_id='chromatic_pair_ruin',
        name="",
        rarity='chromatic',
        bonus=ItemBonus(kind='loot_double', value=50),
    ),
    ItemDef(
        item_id='chromatic_solo_chaos',
        name="",
        rarity='chromatic',
        bonus=ItemBonus(kind='nullify', value=3),
    ),
)

ITEMS_BY_ID: dict[str, ItemDef] = {item.item_id: item for item in ITEMS}

ITEMS_BY_RARITY: dict[RarityKey, tuple[ItemDef, ...]] = {
    key: tuple(item for item in ITEMS if item.rarity == key) for key in RARITY_ORDER
}


def get_item(item_id: str) -> ItemDef | None:
    return ITEMS_BY_ID.get(item_id)


def item_ids_for_rarity(rarity: RarityKey) -> list[str]:
    return [item.item_id for item in ITEMS_BY_RARITY[rarity]]


def roll_flavor_name(item: ItemDef) -> str:
    names = FLAVOR_NAMES.get(item.rarity)
    if names:
        return choice(names)
    return item.name


def infer_item_rarity(item_id: str) -> RarityKey | None:
    item = get_item(item_id)
    if item is not None:
        return item.rarity
    raw = (item_id or '').strip().lower()
    if not raw:
        return None
    for key in RARITY_ORDER:
        if raw == key or raw.startswith(f'{key}_'):
            return key
    return None


def replacement_item_id(item_id: str) -> str:
    """Canonical id: a known item, a generic rarity, or a random named item."""
    item = get_item(item_id)
    if item is not None:
        return item.item_id
    rarity = infer_item_rarity(item_id) or 'common'
    if rarity in GENERIC_RARITY_IDS:
        return rarity
    pool = item_ids_for_rarity(rarity)
    if not pool:
        return 'common'
    return choice(pool)


def roll_sell_price(rarity: RarityKey) -> int:
    rarity_def = RARITIES[rarity]
    return randint(rarity_def.price_min, rarity_def.price_max)


def roll_item_of_rarity(rarity: RarityKey) -> tuple[ItemDef, int, str]:
    """A random item of one rarity, its sell price, and the name for the message."""
    if rarity in GENERIC_RARITY_IDS:
        item = ITEMS_BY_ID[rarity]
    else:
        pool = ITEMS_BY_RARITY[rarity]
        item = choice(pool)
    return item, roll_sell_price(rarity), roll_flavor_name(item)


def roll_loot_item(
    *,
    exclude_rarities: frozenset[RarityKey] | set[RarityKey] | None = None,
) -> tuple[ItemDef, int, str]:
    """Picks a rarity by weight, an item inside that tier, and the sell price."""
    blocked = exclude_rarities or frozenset()
    while True:
        total = sum(RARITIES[key].drop_weight for key in RARITY_ORDER)
        roll = randint(1, total)
        cumulative = 0
        chosen: RarityKey = 'common'
        for key in RARITY_ORDER:
            cumulative += RARITIES[key].drop_weight
            if roll <= cumulative:
                chosen = key
                break

        if chosen in blocked:
            continue

        return roll_item_of_rarity(chosen)
