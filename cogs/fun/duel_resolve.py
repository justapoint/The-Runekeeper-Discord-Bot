# Rolls the duel and applies the inventory bonuses, because the dice result and the item bonuses have to be decided in one place so the payout cannot disagree with the roll.

from __future__ import annotations

import discord

from utils.danger_level import apply_danger_earn_bonus, merge_danger_duel_bonuses
from utils.database import db
from utils.items import (
    DuelBonuses,
    duel_favorite_earn_cut_percent,
    duel_favorite_flat_payout,
    duel_underdog_loss_cut_percent,
    duel_underdog_win_mult_percent,
    resolve_duel_inventories,
)
from utils.messages import (
    DUEL_CRIT_FAIL,
    DUEL_CRIT_SUCCESS,
    DUEL_OUTCOME_PENDING,
    DUEL_OUTCOME_PVP,
    DUEL_SCORE_LINE,
)
from utils.random_utils import randint
from utils.settings import DUEL_WIN_COINS, LEVELS_XP_COOLDOWN
from utils.user_stats_service import user_stats_service

from .duel import DuelOpponent


class DuelResolveMixin:
    def _roll_duel_scores(self) -> tuple[int, int]:
        """Rolls two d20s again until they differ, then returns them, because a duel roll should not tie before bonuses are applied."""
        left = randint(1, 20)
        right = randint(1, 20)
        guards = 0
        while left == right and guards < 50:
            left = randint(1, 20)
            right = randint(1, 20)
            guards += 1
        return left, right

    async def _resolve_duel_rolls(
        self,
        challenger_id: int,
        opponent: DuelOpponent,
    ) -> tuple[int, int, int, int, DuelBonuses, DuelBonuses]:
        """Returns the raw rolls, the final scores, and both bonus sets, because the shown score includes item bonuses and danger, and a tie after that is rerolled."""
        try:
            challenger_counts = await db.get_user_item_counts(challenger_id)
        except Exception:
            challenger_counts = {}

        try:
            challenger_danger = await db.get_danger_level(challenger_id)
        except Exception:
            challenger_danger = 1

        try:
            opponent_counts = await db.get_user_item_counts(opponent.id)
        except Exception:
            opponent_counts = {}
        try:
            opponent_danger = await db.get_danger_level(opponent.id)
        except Exception:
            opponent_danger = 1

        def _with_danger(c_b: DuelBonuses, o_b: DuelBonuses) -> tuple[DuelBonuses, DuelBonuses]:
            """Returns both bonus sets with danger merged in, because danger level changes the same bonuses the inventory already produced."""
            return (
                merge_danger_duel_bonuses(c_b, challenger_danger),
                merge_danger_duel_bonuses(o_b, opponent_danger),
            )

        guards = 0
        while guards < 50:
            raw_c, raw_o = self._roll_duel_scores()
            c_bonuses, o_bonuses = _with_danger(
                *resolve_duel_inventories(challenger_counts, opponent_counts)
            )
            final_c = raw_c + c_bonuses.self_bonus - o_bonuses.opponent_penalty
            final_o = raw_o + o_bonuses.self_bonus - c_bonuses.opponent_penalty
            c_crit = raw_c in (1, 20)
            o_crit = raw_o in (1, 20)
            if c_crit or o_crit or final_c != final_o:
                return raw_c, raw_o, final_c, final_o, c_bonuses, o_bonuses
            guards += 1

        raw_c, raw_o = self._roll_duel_scores()
        c_bonuses, o_bonuses = _with_danger(
            *resolve_duel_inventories(challenger_counts, opponent_counts)
        )
        final_c = raw_c + c_bonuses.self_bonus - o_bonuses.opponent_penalty
        final_o = raw_o + o_bonuses.self_bonus - c_bonuses.opponent_penalty
        return raw_c, raw_o, final_c, final_o, c_bonuses, o_bonuses

    @staticmethod
    def _challenger_won_duel(raw_c: int, raw_o: int, final_c: int, final_o: int) -> bool:
        """Returns True when the challenger wins by a crit or by the higher final score, because a natural 20 or 1 decides the fight before the modified totals do."""
        if raw_c == 20 and raw_o != 20:
            return True
        if raw_o == 20 and raw_c != 20:
            return False
        if raw_c == 1 and raw_o != 1:
            return False
        if raw_o == 1 and raw_c != 1:
            return True
        return final_c > final_o

    @staticmethod
    def _format_npc_bonus_suffix(bonuses: DuelBonuses) -> str:
        """Returns that short suffix, or an empty string when there is no bonus, because an NPC opponent shows their roll and gold bonuses beside the score."""
        chunks: list[str] = []
        roll_parts: list[str] = []
        if bonuses.self_bonus:
            roll_parts.append(f'+{bonuses.self_bonus}')
        if bonuses.opponent_penalty:
            roll_parts.append(f'-{bonuses.opponent_penalty}')
        if roll_parts:
            chunks.append(f'🎲{"/".join(roll_parts)}')
        if bonuses.gold_bonus:
            chunks.append(f'💰+{bonuses.gold_bonus}')
        if not chunks:
            return ''
        return ' ' + ' '.join(chunks)

    def _build_duel_outcome_line(
        self,
        challenger: discord.abc.User,
        opponent: DuelOpponent,
        *,
        challenger_won: bool,
        win_coins: int,
        loss_coins: int,
    ) -> str:
        """Returns the outcome lines for the win and the loss, because the result names the winner and the coins that moved."""
        if challenger_won:
            winner = self._style_duel_name(
                self._duel_short_name(challenger.display_name or str(challenger))
            )
        else:
            winner = self._style_duel_name(self._duel_short_name(opponent.display_name))
        return (
            DUEL_OUTCOME_PVP.format(winner=winner, coins=win_coins)
            + '\n'
            + DUEL_OUTCOME_PENDING.format(coins=loss_coins)
        )

    def _build_duel_score_line(
        self,
        challenger: discord.abc.User,
        opponent: DuelOpponent,
        raw_c: int,
        raw_o: int,
        final_c: int,
        final_o: int,
        chance_c: int,
        chance_o: int,
        opponent_bonuses: DuelBonuses | None = None,
    ) -> str:
        """Returns that score line, because the fight message shows both rolls, the chances, and a crit mark."""
        c_name = self._style_duel_name(
            self._duel_short_name(challenger.display_name or str(challenger))
        )
        o_name = self._style_duel_name(self._duel_short_name(opponent.display_name))
        bonus_suffix = ''
        if opponent_bonuses is not None:
            bonus_suffix = self._format_npc_bonus_suffix(opponent_bonuses)

        def _side_score(raw: int, final: int, *, left: bool) -> str:
            """Returns that piece of the score line, because a 20 and a 1 are shown as crits, and every other roll shows the final number."""
            if raw == 20:
                return f'{DUEL_CRIT_SUCCESS} ✨' if left else f'✨ {DUEL_CRIT_SUCCESS}'
            if raw == 1:
                return f'{DUEL_CRIT_FAIL} 💀' if left else f'💀 {DUEL_CRIT_FAIL}'
            return f'**{final}**'

        return DUEL_SCORE_LINE.format(
            c_pct=chance_c,
            challenger=c_name,
            c_score=_side_score(raw_c, final_c, left=True),
            o_score=_side_score(raw_o, final_o, left=False),
            opponent=o_name,
            opponent_bonuses=bonus_suffix,
            o_pct=chance_o,
        )

    @staticmethod
    def _compute_duel_payouts(
        *,
        winner_chance: int,
        loser_chance: int,
        winner_gold: int,
        winner_danger_level: int = 1,
    ) -> tuple[int, int]:
        """Returns the coins the winner gains and the coins the loser pays, because favorites earn less, underdogs earn more, and danger raises the winner's coins."""
        if duel_favorite_flat_payout(winner_chance):
            win_coins = DUEL_WIN_COINS
        else:
            base_win = DUEL_WIN_COINS + winner_gold
            cut_percent = duel_favorite_earn_cut_percent(winner_chance)
            if cut_percent == 50:
                win_coins = max(1, base_win // 2)
            elif cut_percent == 67:
                win_coins = max(1, base_win // 3)
            elif cut_percent:
                win_coins = max(1, base_win * (100 - cut_percent) // 100)
            else:
                win_coins = base_win
            win_coins = max(1, win_coins * duel_underdog_win_mult_percent(winner_chance) // 100)

        win_coins = apply_danger_earn_bonus(win_coins, winner_danger_level)
        loss_coins = win_coins
        loss_cut = duel_underdog_loss_cut_percent(loser_chance)
        if loss_cut:
            loss_coins = max(0, loss_coins * (100 - loss_cut) // 100)
        return win_coins, loss_coins

    async def _grant_duel_win_xp(self, winner: discord.abc.User, target) -> None:
        """Grants that xp through the levels cog, because a duel win is worth as much xp as the winner's recent chat time."""
        try:
            stats = await user_stats_service.get_stats_snapshot(winner.id)
            text_minutes = int(
                (int(stats.get('messages_xp', 0)) * LEVELS_XP_COOLDOWN) // 60
            )
            if text_minutes <= 0:
                return
            levels_cog = self.bot.get_cog('Levels')
            if levels_cog is None:
                return
            channel = getattr(target, 'channel', None)
            member = winner
            guild = getattr(target, 'guild', None)
            if guild is not None:
                cached = guild.get_member(winner.id)
                if cached is not None:
                    member = cached
            await levels_cog.grant_duel_victory_xp(
                member,
                text_minutes,
                level_up_fallback_channel=channel,
            )
        except Exception as exc:
            print(f'Duel XP grant failed for {winner.id}: {exc}')
