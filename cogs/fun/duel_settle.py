# Writes the duel payout and the inventory changes, because coins and items move in the database only after the winner is known.

from __future__ import annotations

from utils.database import db
from utils.settings import DUEL_BOSS_MAX_CHANCE, DUEL_RESULT_DELETE_AFTER
from utils.temp_messages import send_deleting_message

from .views import DuelRematchView


class DuelSettleMixin:
    async def _settle_duel(
        self, target, challenger, opponent, *, raw_c: int, raw_o: int, final_c: int,
        final_o: int, c_bonuses, o_bonuses, chance_c: int, chance_o: int,
        result_text: str,
    ) -> bool:
        """Applies the payout, logs the fight, grants win xp, and sends the result with a rematch button, because coins, the battle log, and the result message happen only after the winner is known."""
        is_boss_fight = opponent.is_boss or chance_c <= DUEL_BOSS_MAX_CHANCE
        challenger_won = self._challenger_won_duel(raw_c, raw_o, final_c, final_o)
        winner_chance, loser_chance = (
            (chance_c, chance_o) if challenger_won else (chance_o, chance_c)
        )
        winner_gold = c_bonuses.gold_bonus if challenger_won else o_bonuses.gold_bonus
        challenger_danger = await db.get_danger_level(challenger.id)
        if challenger_won:
            winner_danger = challenger_danger
        else:
            winner_danger = await db.get_danger_level(opponent.id)
        win_coins, loss_coins = self._compute_duel_payouts(
            winner_chance=winner_chance, loser_chance=loser_chance,
            winner_gold=winner_gold, winner_danger_level=winner_danger,
        )
        result_text = f'{result_text}\n{self._build_duel_outcome_line(
            challenger, opponent, challenger_won=challenger_won,
            win_coins=win_coins, loss_coins=loss_coins,
        )}'
        winner_id, loser_id = (
            (challenger.id, opponent.id) if challenger_won else (opponent.id, challenger.id)
        )
        winner_boss_win = (
            winner_id is not None
            and (chance_c if challenger_won else chance_o) <= DUEL_BOSS_MAX_CHANCE
        )
        winner_defense = bool(winner_id is not None and not challenger_won)
        challenger_coins_delta, defender_coins_delta = (
            (win_coins, 0)
            if challenger_won else (-loss_coins, win_coins)
        )
        try:
            await db.apply_duel_result(
                winner_id, loser_id, win_coins=win_coins, loss_coins=loss_coins,
                winner_boss_win=winner_boss_win, winner_defense=winner_defense,
            )
        except Exception as exc:
            print(f'Duel result apply failed ({challenger.id}): {exc}')
        try:
            await db.add_duel_battle_log(
                challenger_id=challenger.id,
                defender_id=opponent.id,
                challenger_name=challenger.display_name or str(challenger),
                defender_name=opponent.display_name, challenger_won=challenger_won,
                challenger_chance=chance_c, is_boss=is_boss_fight,
                challenger_coins_delta=challenger_coins_delta,
                defender_coins_delta=defender_coins_delta,
            )
        except Exception as exc:
            print(f'Duel battle log failed ({challenger.id}): {exc}')
        try:
            await db.increment_duel_rivals(challenger.id, opponent.id)
        except Exception as exc:
            print(f'Duel rival stats failed ({challenger.id}): {exc}')
        if challenger_won:
            await self._grant_duel_win_xp(challenger, target)
        rematch_view = None
        if challenger_won and opponent.member is not None:
            rematch_view = DuelRematchView(
                self, defender_id=opponent.id, attacker_id=challenger.id,
                timeout=float(DUEL_RESULT_DELETE_AFTER),
            )
        await send_deleting_message(
            target, result_text, view=rematch_view, delay=DUEL_RESULT_DELETE_AFTER,
        )
        return True
