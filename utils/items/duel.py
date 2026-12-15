# Turns two inventories into win chances and bonus effects, because duel odds depend on items, and that formula must be the same for the preview and the real payout.

"""Duel bonuses, win chances, and payout helpers."""

from __future__ import annotations
from utils.random_utils import randint
from .catalog import ITEMS
from .core import DUEL_BONUS_KINDS, DuelBonuses

def _duel_side_winner(raw_c: int, raw_o: int, final_c: int, final_o: int) -> str:
    if raw_c == 20 and raw_o != 20:
        return 'c'
    if raw_o == 20 and raw_c != 20:
        return 'o'
    if raw_c == 1 and raw_o != 1:
        return 'o'
    if raw_o == 1 and raw_c != 1:
        return 'c'
    if final_c > final_o:
        return 'c'
    if final_o > final_c:
        return 'o'
    return 'tie'

def duel_win_chances(c_bonuses: DuelBonuses, o_bonuses: DuelBonuses) -> tuple[int, int]:
    c_wins = 0.0
    o_wins = 0.0
    for raw_c in range(1, 21):
        for raw_o in range(1, 21):
            final_c = raw_c + c_bonuses.self_bonus - o_bonuses.opponent_penalty
            final_o = raw_o + o_bonuses.self_bonus - c_bonuses.opponent_penalty
            side = _duel_side_winner(raw_c, raw_o, final_c, final_o)
            if side == 'c':
                c_wins += 1
            elif side == 'o':
                o_wins += 1
            else:
                c_wins += 0.5
                o_wins += 0.5
    chance_c = int(round(100 * c_wins / 400.0))
    if c_wins > 0 and o_wins > 0:
        chance_c = max(1, min(99, chance_c))
    elif c_wins <= 0:
        chance_c = 0
    else:
        chance_c = 100
    return (chance_c, 100 - chance_c)

def duel_underdog_win_mult_percent(win_chance: int) -> int:
    chance = max(0, min(100, int(win_chance)))
    if chance <= 10:
        return 300
    if chance <= 20:
        return 200
    if chance <= 40:
        return 150
    return 100

def duel_favorite_earn_cut_percent(win_chance: int) -> int:
    chance = max(0, min(100, int(win_chance)))
    if chance >= 80:
        return 0
    if chance >= 70:
        return 67
    if chance >= 60:
        return 50
    return 0

def duel_favorite_flat_payout(win_chance: int) -> bool:
    chance = max(0, min(100, int(win_chance)))
    return chance >= 80

def duel_underdog_loss_cut_percent(win_chance: int) -> int:
    chance = max(0, min(100, int(win_chance)))
    if chance <= 10:
        return 50
    if chance <= 20:
        return 40
    if chance <= 40:
        return 20
    return 0

def compute_duel_bonuses(item_counts: dict[str, int]) -> DuelBonuses:
    self_bonus = 0
    opponent_penalty = 0
    gold_bonus = 0
    nullify_charges = 0
    for item in ITEMS:
        if item.bonus is None:
            continue
        count = int(item_counts.get(item.item_id, 0))
        if count <= 0:
            continue
        bonus = item.bonus
        total_value = bonus.value * count
        if bonus.kind == 'self':
            self_bonus += total_value
        elif bonus.kind == 'opponent':
            opponent_penalty += total_value
        elif bonus.kind == 'gold':
            gold_bonus += total_value
        elif bonus.kind == 'nullify':
            nullify_charges += total_value
    return DuelBonuses(self_bonus=self_bonus, opponent_penalty=opponent_penalty, gold_bonus=gold_bonus, nullify_charges=nullify_charges)


def copy_combat_roll_counts(item_counts: dict[str, int]) -> dict[str, int]:
    """Item copies with a plus or minus bonus, skipping gold legendaries and chromatics that pay out in coins."""
    result: dict[str, int] = {}
    for item in ITEMS:
        if item.bonus is None or item.bonus.kind not in ('self', 'opponent'):
            continue
        count = int(item_counts.get(item.item_id, 0))
        if count > 0:
            result[item.item_id] = count
    return result


def apply_nullify_charges(item_counts: dict[str, int], charges: int) -> dict[str, int]:
    result = {key: int(value) for key, value in item_counts.items() if int(value) > 0}
    if charges <= 0:
        return result
    pool: list[str] = []
    for item in ITEMS:
        if item.bonus is None or item.bonus.kind not in DUEL_BONUS_KINDS:
            continue
        count = int(result.get(item.item_id, 0))
        if count > 0:
            pool.extend([item.item_id] * count)
    for _ in range(min(charges, len(pool))):
        idx = randint(0, len(pool) - 1)
        item_id = pool.pop(idx)
        remaining = int(result.get(item_id, 0)) - 1
        if remaining <= 0:
            result.pop(item_id, None)
        else:
            result[item_id] = remaining
    return result

def resolve_duel_inventories(challenger_counts: dict[str, int], opponent_counts: dict[str, int]) -> tuple[DuelBonuses, DuelBonuses]:
    c_raw = compute_duel_bonuses(challenger_counts)
    o_raw = compute_duel_bonuses(opponent_counts)
    c_effective = apply_nullify_charges(challenger_counts, o_raw.nullify_charges)
    o_effective = apply_nullify_charges(opponent_counts, c_raw.nullify_charges)
    c_final = compute_duel_bonuses(c_effective)
    o_final = compute_duel_bonuses(o_effective)
    return (DuelBonuses(self_bonus=c_final.self_bonus, opponent_penalty=c_final.opponent_penalty, gold_bonus=c_final.gold_bonus, nullify_charges=c_raw.nullify_charges), DuelBonuses(self_bonus=o_final.self_bonus, opponent_penalty=o_final.opponent_penalty, gold_bonus=o_final.gold_bonus, nullify_charges=o_raw.nullify_charges))
