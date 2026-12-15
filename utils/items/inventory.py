# Does those counts from an item dictionary, because counting legendary power and sell surcharges is used by several economy steps.

"""Inventory counts, duel strength, and loot prices."""

from __future__ import annotations

from utils.random_utils import randint

from .catalog import ITEMS, get_item
from .duel import compute_duel_bonuses
from .core import (
    BonusKind,
    LOOT_DOUBLE_BASE_PERCENT,
    LOOT_DOUBLE_EXTRA_PERCENT_PER_COPY,
    RarityKey,
)


def count_rarity_copies(item_counts: dict[str, int], rarity: RarityKey) -> int:
    """Total copies of items of one rarity."""
    total = 0
    for item_id, count in item_counts.items():
        item = get_item(str(item_id))
        if item is None or int(count) <= 0:
            continue
        if item.rarity == rarity:
            total += int(count)
    return total


def duel_power_sort_key(
    item_counts: dict[str, int],
    coins: int = 0,
    danger_level: int = 1,
) -> tuple[int, int, int, int, int, int, int]:
    """Sort key for duel strength, highest first: total buff size, then legendary, chromatic, epic, rare, common, then coins."""
    from utils.danger_level import danger_roll_bonus

    bonuses = compute_duel_bonuses(item_counts)
    roll = danger_roll_bonus(danger_level)
    buff_size = int(bonuses.self_bonus) + int(bonuses.opponent_penalty) + (2 * roll)
    return (
        buff_size,
        count_rarity_copies(item_counts, 'legendary'),
        count_rarity_copies(item_counts, 'chromatic'),
        count_rarity_copies(item_counts, 'epic'),
        count_rarity_copies(item_counts, 'rare'),
        count_rarity_copies(item_counts, 'common'),
        max(0, int(coins)),
    )


def count_legendary_power(item_counts: dict[str, int]) -> int:
    """How many legendaries are in the inventory. Chromatics do not change the loot price."""
    power = 0
    for item_id, count in item_counts.items():
        item = get_item(str(item_id))
        if item is None or int(count) <= 0:
            continue
        if item.rarity == 'legendary':
            power += int(count)
    return power


def count_bonus_kind(item_counts: dict[str, int], kind: BonusKind) -> int:
    """Total copies of items with one bonus kind."""
    total = 0
    for item in ITEMS:
        if item.bonus is None or item.bonus.kind != kind:
            continue
        total += max(0, int(item_counts.get(item.item_id, 0)))
    return total


def bonus_kind_chance(kind: BonusKind) -> int:
    """Trigger chance in percent from the item definition, or 0 when no such item exists."""
    for item in ITEMS:
        if item.bonus is not None and item.bonus.kind == kind:
            return max(0, int(item.bonus.value))
    return 0


def loot_cost_with_surcharge(base_cost: int, legendary_power: int, surcharge: int) -> int:
    """Base loot price plus the legendary surcharge."""
    return max(0, int(base_cost) + max(0, int(legendary_power)) * max(0, int(surcharge)))


def roll_loot_double_price(price: int, item_counts: dict[str, int]) -> int:
    """With the loot_double chance, raises the drop price by two, plus 25 percent for each copy after the first."""
    copies = count_bonus_kind(item_counts, 'loot_double')
    if copies <= 0:
        return max(1, int(price))
    chance = bonus_kind_chance('loot_double')
    if chance <= 0 or randint(1, 100) > chance:
        return max(1, int(price))
    mult_percent = (
        LOOT_DOUBLE_BASE_PERCENT
        + max(0, copies - 1) * LOOT_DOUBLE_EXTRA_PERCENT_PER_COPY
    )
    return max(1, int(price) * mult_percent // 100)
