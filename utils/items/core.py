# Defines those types. The rarity display names you can edit are here too, because rarities, bonus kinds, and item shapes are the vocabulary the catalog and the duel math share.

# Item types. Players do not see this file except name_ru inside RARITIES.
# item_id values are database keys. Keep them.
# bonus kind names are code. Keep them. value is the strength of that bonus.

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


RarityKey = Literal['common', 'rare', 'epic', 'legendary', 'chromatic']
BonusKind = Literal[
    'self',
    'opponent',
    'gold',
    'nullify',
    'tick_flat',
    'tick_percent',
    'cap_bonus',
    'loss_cut',
    'loot_double',
]

DUEL_BONUS_KINDS: frozenset[BonusKind] = frozenset({
    'self',
    'opponent',
    'gold',
    'nullify',
})

# How the loot-double chromatic stacks. The first copy uses the base percent. Each extra copy adds the extra percent.
# Why it is split: one copy should feel strong, and further copies should add less.
LOOT_DOUBLE_BASE_PERCENT = 200
LOOT_DOUBLE_EXTRA_PERCENT_PER_COPY = 25


@dataclass(frozen=True)
class ItemBonus:
    """One copy of an item bonus. Copies add together."""

    kind: BonusKind
    # What value means depends on kind:
    # self / opponent: added to the duel roll. gold: coins per duel. nullify: charges.
    # tick_flat / tick_percent / cap_bonus / loss_cut: idle income. loot_double: chance in percent.
    # Keep the kind names. They are code. Change value when you want that bonus stronger or weaker.
    value: int


@dataclass(frozen=True)
class ItemDef:
    item_id: str
    name: str
    rarity: RarityKey
    bonus: ItemBonus | None = None


@dataclass(frozen=True)
class RarityDef:
    key: RarityKey
    name_ru: str
    name_en: str
    drop_weight: int
    price_min: int
    price_max: int
    color: int  # Discord embed color
    emoji: str


@dataclass(frozen=True)
class DuelBonuses:
    """Duel effects after every item in the inventory has been added up."""

    self_bonus: int = 0
    opponent_penalty: int = 0
    gold_bonus: int = 0
    nullify_charges: int = 0


# Rarity table: display names, drop weight, sell prices, color, and emoji.
# Write name_ru. Keep the key, name_en can stay. drop_weight is the relative chance. price_min and price_max bound the sell roll.
RARITIES: dict[RarityKey, RarityDef] = {
    'common': RarityDef(
        key='common',
        name_ru="",
        name_en='Common',
        drop_weight=59,  # Relative chance. These weights are meant to sum near 100. Chromatic keeps the last 1.
        price_min=25,
        price_max=35,
        color=0xC0C0C0,
        emoji='📦',
    ),
    'rare': RarityDef(
        key='rare',
        name_ru="",
        name_en='Rare',
        drop_weight=25,
        price_min=60,
        price_max=80,
        color=0x3B82F6,
        emoji='💎',
    ),
    'epic': RarityDef(
        key='epic',
        name_ru="",
        name_en='Epic',
        drop_weight=10,
        price_min=170,
        price_max=230,
        color=0xA855F7,
        emoji='⚔️',
    ),
    'legendary': RarityDef(
        key='legendary',
        name_ru="",
        name_en='Legendary',
        drop_weight=5,
        price_min=700,
        price_max=900,
        color=0xF97316,
        emoji='👑',
    ),
    'chromatic': RarityDef(
        key='chromatic',
        name_ru="",
        name_en='Chromatic',
        drop_weight=1,
        price_min=2000,
        price_max=3000,
        color=0x22D3EE,
        emoji='🐉',
    ),
}

RARITY_ORDER: tuple[RarityKey, ...] = (
    'common',
    'rare',
    'epic',
    'legendary',
    'chromatic',
)


""


def format_bonus_hint(item: ItemDef) -> str:
    """Short bonus text for one item. Empty when the item has no bonus."""
    if item.bonus is None:
        return ''
    bonus = item.bonus
    if bonus.kind == 'self':
        return f'+{bonus.value}   '
    if bonus.kind == 'opponent':
        return f'-{bonus.value}   '
    if bonus.kind == 'gold':
        return (
            f'+{bonus.value}    / '
            f'-{bonus.value}  '
        )
    if bonus.kind == 'tick_flat':
        return f'+{bonus.value}   5 .   '
    if bonus.kind == 'tick_percent':
        return f'+{bonus.value}%    5 .  '
    if bonus.kind == 'cap_bonus':
        return f'+{bonus.value}      '
    if bonus.kind == 'loss_cut':
        return f'-{bonus.value}    20     '
    if bonus.kind == 'nullify':
        return f' {bonus.value}   '
    if bonus.kind == 'loot_double':
        return (
            f'{bonus.value}%:   ×2 '
            f'(+{LOOT_DOUBLE_EXTRA_PERCENT_PER_COPY}%    )'
        )
    return ''
