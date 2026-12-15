# Calculates that cost and those rewards, because danger level has a price, a reward, and a roman numeral, and those rules are used by the shop and the profile.

"""Danger level: cost, bonuses, rewards, and roman numerals."""

from __future__ import annotations

from utils.items.core import DuelBonuses

DANGER_LEVEL_DEFAULT = 1
DANGER_LEVELUP_COST_PER_TIER = 10_000
DANGER_REWARD_LEGENDARY_BASE = 3
DANGER_REWARD_CHROMATIC_BASE = 1
DANGER_REWARD_MILESTONE = 5
DANGER_EARN_PERCENT_PER_TIER = 10


def normalize_danger_level(level: int | None) -> int:
    """Returns at least level 1, because a missing or broken danger level still has to be a real tier."""
    try:
        value = int(level) if level is not None else DANGER_LEVEL_DEFAULT
    except (TypeError, ValueError):
        value = DANGER_LEVEL_DEFAULT
    return max(DANGER_LEVEL_DEFAULT, value)


def to_roman(number: int) -> str:
    """Returns that numeral in ASCII capitals, because the rank card and the level-up text show the danger tier as a roman numeral."""
    n = max(1, int(number))
    numerals = (
        (1000, 'M'),
        (900, 'CM'),
        (500, 'D'),
        (400, 'CD'),
        (100, 'C'),
        (90, 'XC'),
        (50, 'L'),
        (40, 'XL'),
        (10, 'X'),
        (9, 'IX'),
        (5, 'V'),
        (4, 'IV'),
        (1, 'I'),
    )
    parts: list[str] = []
    for value, symbol in numerals:
        while n >= value:
            parts.append(symbol)
            n -= value
    return ''.join(parts)


def danger_levelup_cost(target_level: int) -> int:
    """Returns target level times 10000, because buying the next danger tier has a fixed price per level."""
    return max(0, int(target_level)) * DANGER_LEVELUP_COST_PER_TIER


def danger_roll_bonus(danger_level: int) -> int:
    """Returns that bonus, 0 at level 1, because each danger tier adds one point to the duel roll, and a new tier replaces the old bonus."""
    return max(0, normalize_danger_level(danger_level) - 1)


def danger_earn_percent(danger_level: int) -> int:
    """Returns that percent, because a higher danger tier adds a percent to the winner's payout."""
    return danger_roll_bonus(danger_level) * DANGER_EARN_PERCENT_PER_TIER


def danger_levelup_reward_counts(new_level: int) -> tuple[int, int]:
    """Returns how many of each, with a higher multiple every 5 levels, because reaching a danger tier grants legendary and chromatic items."""
    level = normalize_danger_level(new_level)
    mult = 1 + (level // DANGER_REWARD_MILESTONE)
    return (
        DANGER_REWARD_LEGENDARY_BASE * mult,
        DANGER_REWARD_CHROMATIC_BASE * mult,
    )


def apply_danger_earn_bonus(base_amount: int, danger_level: int) -> int:
    """Returns the base amount plus that percent, because the winner's coins include the danger percent."""
    amount = max(0, int(base_amount))
    percent = danger_earn_percent(danger_level)
    if percent <= 0 or amount <= 0:
        return amount
    return amount + (amount * percent // 100)


def merge_danger_duel_bonuses(bonuses: DuelBonuses, danger_level: int) -> DuelBonuses:
    """Returns the bonuses with that +x and -x added, because the danger roll bonus sits on top of the inventory bonuses."""
    roll = danger_roll_bonus(danger_level)
    if roll <= 0:
        return bonuses
    return DuelBonuses(
        self_bonus=int(bonuses.self_bonus) + roll,
        opponent_penalty=int(bonuses.opponent_penalty) + roll,
        gold_bonus=int(bonuses.gold_bonus),
        nullify_charges=int(bonuses.nullify_charges),
    )
