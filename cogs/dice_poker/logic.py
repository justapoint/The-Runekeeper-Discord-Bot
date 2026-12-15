# Compares dice hands and decides who won the round, because hand rankings have to be pure rules, testable without Discord.

"""Dice poker hands, rerolls, and the guest's choice."""

import itertools
import random
from collections import Counter

from .config import DICE_COUNT, DICE_SIDES

DICE_EMOJI = {1: '1️⃣', 2: '2️⃣', 3: '3️⃣', 4: '4️⃣', 5: '5️⃣', 6: '6️⃣'}
RANK_NOTHING, RANK_PAIR, RANK_TWO_PAIRS, RANK_THREE = range(4)
RANK_STRAIGHT_FIVE, RANK_STRAIGHT_SIX, RANK_FULL_HOUSE, RANK_FOUR, RANK_FIVE = range(4, 9)


def roll_dice(count: int = DICE_COUNT) -> list[int]:
    """Returns that many dice, each from 1 through the number of sides, because a hand starts from a fresh roll."""
    return [random.randint(1, DICE_SIDES) for _ in range(count)]


def format_dice(dice: list[int] | tuple[int, ...]) -> str:
    """Returns the emoji line for these dice, because the chat shows faces as emoji, not bare numbers."""
    return ' '.join(DICE_EMOJI[int(value)] for value in dice)


def evaluate_hand(dice: list[int] | tuple[int, ...]) -> tuple[int, int, int, int]:
    """Returns the rank and the tie-break faces for five dice, because payout and the guest's choice depend on which poker hand the dice make."""
    values = [int(value) for value in dice]
    if len(values) != DICE_COUNT:
        raise ValueError(f'expected {DICE_COUNT} dice, got {len(values)}')
    counts = Counter(values)
    by_freq = sorted(counts.items(), key=lambda item: (item[1], item[0]), reverse=True)
    sorted_vals = tuple(sorted(values))
    if by_freq[0][1] == 5: return RANK_FIVE, by_freq[0][0], 0, 0
    if by_freq[0][1] == 4: return RANK_FOUR, by_freq[0][0], 0, by_freq[1][0]
    if by_freq[0][1] == 3 and by_freq[1][1] == 2: return RANK_FULL_HOUSE, by_freq[0][0], by_freq[1][0], 0
    if sorted_vals == (2, 3, 4, 5, 6): return RANK_STRAIGHT_SIX, 0, 0, 0
    if sorted_vals == (1, 2, 3, 4, 5): return RANK_STRAIGHT_FIVE, 0, 0, 0
    if by_freq[0][1] == 3:
        return RANK_THREE, by_freq[0][0], 0, sum(value for value in values if value != by_freq[0][0])
    pairs = sorted((face for face, count in counts.items() if count == 2), reverse=True)
    if len(pairs) == 2: return RANK_TWO_PAIRS, pairs[0], pairs[1], next(value for value in values if counts[value] == 1)
    if pairs: return RANK_PAIR, pairs[0], 0, sum(value for value in values if value != pairs[0])
    return RANK_NOTHING, 0, 0, sum(values)


def group_dice(dice: list[int] | tuple[int, ...]) -> list[int]:
    """Returns the dice ordered by the hand they make, because the message reads more clearly when matching faces sit together."""
    values, (rank, primary, secondary, _) = [int(value) for value in dice], evaluate_hand(dice)
    counts = Counter(values)
    if rank == RANK_FIVE: return [primary] * DICE_COUNT
    if rank == RANK_FOUR: return [next(value for value in values if value != primary)] + [primary] * 4
    if rank == RANK_FULL_HOUSE: return [secondary] * 2 + [primary] * 3
    if rank in (RANK_STRAIGHT_FIVE, RANK_STRAIGHT_SIX): return sorted(values)
    if rank == RANK_THREE: return sorted(value for value in values if value != primary) + [primary] * 3
    if rank == RANK_TWO_PAIRS: return [next(value for value in values if counts[value] == 1), secondary, secondary, primary, primary]
    if rank == RANK_PAIR: return sorted(value for value in values if value != primary) + [primary, primary]
    return sorted(values)


def compare_hands(a, b) -> int:
    """Returns 1 when the first hand wins, -1 when the second wins, and 0 on a tie, because the winner is the higher poker hand."""
    return (evaluate_hand(a) > evaluate_hand(b)) - (evaluate_hand(a) < evaluate_hand(b))


def player_wins(player_dice, bot_dice) -> bool:
    """Returns True when the player's hand ties or beats the guest, because a tie pays the player."""
    return compare_hands(player_dice, bot_dice) >= 0


def hand_rank(dice) -> int:
    """Returns the rank number of this hand, because several checks only need the rank, not the tie-break faces."""
    return evaluate_hand(dice)[0]


def _apply_reroll(dice, indices, rolls):
    """Returns the hand with those indexes replaced by the given rolls, because the guest's odds are counted by trying every new face on the chosen dice."""
    result = list(dice)
    for index, value in zip(indices, rolls):
        result[index] = value
    return result


def _count_strict_wins(bot_dice, player_dice, reroll_indices):
    """Returns how many reroll outcomes beat the player, and how many outcomes exist, because the guest rerolls only when a new roll can beat the player."""
    if not reroll_indices:
        return ((1, 1) if compare_hands(bot_dice, player_dice) > 0 else (0, 1))
    total, wins = DICE_SIDES ** len(reroll_indices), 0
    for rolls in itertools.product(range(1, DICE_SIDES + 1), repeat=len(reroll_indices)):
        if compare_hands(_apply_reroll(bot_dice, reroll_indices, rolls), player_dice) > 0:
            wins += 1
    return wins, total


def win_probability_after_reroll(bot_dice, player_dice, reroll_indices) -> float:
    """Returns that chance for one set of indexes, because the guest compares reroll choices by the chance they win."""
    wins, total = _count_strict_wins(bot_dice, player_dice, reroll_indices)
    return wins / total


def choose_bot_reroll_indices(bot_dice, player_dice):
    """Returns the indexes whose reroll gives the best chance to beat the player, because the guest should keep a winning hand and reroll the rest when behind."""
    bot_dice, player_dice = list(map(int, bot_dice)), list(map(int, player_dice))
    if compare_hands(bot_dice, player_dice) > 0:
        return ()
    best_indices, best_wins, best_total = tuple(range(DICE_COUNT)), -1, 1
    for mask in range(1 << DICE_COUNT):
        indices = tuple(index for index in range(DICE_COUNT) if mask & (1 << index))
        wins, total = _count_strict_wins(bot_dice, player_dice, indices)
        if wins * best_total > best_wins * total or (wins * best_total == best_wins * total and len(indices) < len(best_indices)):
            best_indices, best_wins, best_total = indices, wins, total
    return best_indices


def bot_finalize_hand(bot_dice, player_dice):
    """Returns the guest's dice with the chosen indexes rolled again, because after the player locks in, the guest takes their reroll."""
    result = list(bot_dice)
    for index in choose_bot_reroll_indices(bot_dice, player_dice):
        result[index] = random.randint(1, DICE_SIDES)
    return result


def _expand_token(part: str) -> list[int] | None:
    """Returns those positions, from 1 through 5, because a reroll can be one position or several digits typed together."""
    if not part.isdigit():
        return None
    if 1 <= int(part) <= DICE_COUNT:
        return [int(part)]
    if all(1 <= int(ch) <= DICE_COUNT for ch in part):
        return [int(ch) for ch in part]
    return None


def parse_reroll_positions(raw: str) -> list[int] | None:
    """Returns the unique zero-based indexes, or None when the text is not positions, because the modal sends free text, and only real die positions may be rerolled."""
    parts = [part for part in (raw or '').strip().replace(',', ' ').split() if part]
    if not parts:
        return None
    indices, seen = [], set()
    for part in parts:
        expanded = _expand_token(part)
        if expanded is None:
            return None
        for position in expanded:
            index = position - 1
            if index not in seen:
                seen.add(index)
                indices.append(index)
    return indices or None


def reroll_player_dice(dice: list[int], indices: list[int]) -> list[int]:
    """Returns the hand with those indexes replaced by new rolls, because the player's chosen dice are rolled again once."""
    result = list(dice)
    for index in indices:
        result[index] = random.randint(1, DICE_SIDES)
    return result
