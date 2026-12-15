# Stores and reads duel rows, because duel history and stakes have to survive a restart, so they cannot live only in memory.

import aiomysql


class DuelsMixin:
    async def apply_duel_result(
        self,
        winner_id: int | None,
        loser_id: int | None,
        *,
        win_coins: int | None = None,
        loss_coins: int | None = None,
        winner_boss_win: bool = False,
        winner_defense: bool = False,
    ):

        from utils.settings import (
            DEFAULT_USER_COINS,
            DUEL_LOSS_COINS,
            DUEL_WIN_COINS,
        )

        win_amount = DUEL_WIN_COINS if win_coins is None else max(0, int(win_coins))
        loss_amount = DUEL_LOSS_COINS if loss_coins is None else max(0, int(loss_coins))
        boss_inc = 1 if winner_boss_win else 0
        defense_inc = 1 if winner_defense else 0

        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                if winner_id is not None:
                    winner_start = DEFAULT_USER_COINS + win_amount
                    await cur.execute(
                        """
                        INSERT INTO user_stats (
                            user_id, messages_total, messages_xp, voice_ticks,
                            duel_wins, duel_boss_wins, duel_defenses,
                            coins, last_active_at
                        )
                        VALUES (%s, 0, 0, 0, 1, %s, %s, %s, UTC_TIMESTAMP())
                        ON DUPLICATE KEY UPDATE
                            duel_wins = duel_wins + 1,
                            duel_boss_wins = duel_boss_wins + %s,
                            duel_defenses = duel_defenses + %s,
                            coins = coins + %s
                        """,
                        (
                            winner_id,
                            boss_inc,
                            defense_inc,
                            winner_start,
                            boss_inc,
                            defense_inc,
                            win_amount,
                        ),
                    )

                if loser_id is not None:
                    loser_start = DEFAULT_USER_COINS
                    await cur.execute(
                        """
                        INSERT INTO user_stats (
                            user_id, messages_total, messages_xp, voice_ticks,
                            duel_wins, coins, pending_pvp_losses, last_active_at
                        )
                        VALUES (%s, 0, 0, 0, 0, %s, %s, UTC_TIMESTAMP())
                        ON DUPLICATE KEY UPDATE
                            pending_pvp_losses = pending_pvp_losses + %s
                        """,
                        (loser_id, loser_start, loss_amount, loss_amount),
                    )

        from utils.danger_ready_mail import schedule_danger_ready_check

        if winner_id is not None and win_amount > 0:
            schedule_danger_ready_check(winner_id)

    async def add_duel_battle_log(
        self,
        *,
        challenger_id: int,
        defender_id: int | None,
        challenger_name: str,
        defender_name: str,
        challenger_won: bool,
        challenger_chance: int,
        is_boss: bool,
        challenger_coins_delta: int,
        defender_coins_delta: int,
    ) -> None:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """
                    INSERT INTO duel_battle_logs (
                        challenger_id, defender_id,
                        challenger_name, defender_name,
                        challenger_won, challenger_chance, is_boss,
                        challenger_coins_delta, defender_coins_delta
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        challenger_id,
                        defender_id,
                        (challenger_name or "")[:64],
                        (defender_name or "")[:64],
                        1 if challenger_won else 0,
                        int(challenger_chance),
                        1 if is_boss else 0,
                        int(challenger_coins_delta),
                        int(defender_coins_delta),
                    ),
                )

    async def get_duel_battle_logs_since(self, user_id: int, hours: int = 1) -> list[dict]:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    """
                    SELECT *
                    FROM duel_battle_logs
                    WHERE created_at >= (UTC_TIMESTAMP() - INTERVAL %s HOUR)
                      AND (challenger_id = %s OR defender_id = %s)
                    ORDER BY created_at DESC
                    """,
                    (max(1, int(hours)), user_id, user_id),
                )
                return await cur.fetchall()

    async def get_inventory_obtained_since(self, user_id: int, hours: int = 1) -> list[dict]:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    """
                    SELECT item_id, sell_price, obtained_at
                    FROM user_inventory
                    WHERE user_id = %s
                      AND obtained_at >= (UTC_TIMESTAMP() - INTERVAL %s HOUR)
                    ORDER BY obtained_at DESC
                    """,
                    (user_id, max(1, int(hours))),
                )
                return await cur.fetchall()
