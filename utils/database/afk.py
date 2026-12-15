# Stores that AFK clock and the pending ticks, because status income depends on when the member was last seen, which is a clock in the database.

import aiomysql


class AfkMixin:
    async def get_afk_status_row(self, user_id: int) -> dict:
        await self.ensure_user_stats_row(user_id)
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    """
                    SELECT last_status_at, pending_pvp_losses,
                           status_image_name, last_status_image_at
                    FROM user_stats
                    WHERE user_id = %s
                    """,
                    (int(user_id),),
                )
                row = await cur.fetchone()
        return row or {
            'last_status_at': None,
            'pending_pvp_losses': 0,
            'status_image_name': None,
            'last_status_image_at': None,
        }

    async def start_afk_clock_if_idle(self, user_id: int) -> None:
        """Starts the travel timer when one does not exist yet."""
        await self.ensure_user_stats_row(user_id)
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """
                    UPDATE user_stats
                    SET last_status_at = UTC_TIMESTAMP()
                    WHERE user_id = %s AND last_status_at IS NULL
                    """,
                    (int(user_id),),
                )

    async def apply_afk_claim(
        self,
        user_id: int,
        *,
        credited: int,
        pending_left: int,
        image_name: str,
    ) -> None:
        from utils.settings import DEFAULT_USER_COINS

        credited = max(0, int(credited))
        pending_left = max(0, int(pending_left))
        start_coins = DEFAULT_USER_COINS + credited
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """
                    INSERT INTO user_stats (
                        user_id, messages_total, messages_xp, voice_ticks,
                        duel_wins, coins, pending_pvp_losses,
                        last_status_at, status_image_name, last_status_image_at,
                        last_active_at
                    )
                    VALUES (
                        %s, 0, 0, 0, 0, %s, %s,
                        UTC_TIMESTAMP(), %s, UTC_TIMESTAMP(), UTC_TIMESTAMP()
                    )
                    ON DUPLICATE KEY UPDATE
                        coins = coins + %s,
                        pending_pvp_losses = %s,
                        last_status_at = UTC_TIMESTAMP(),
                        status_image_name = %s,
                        last_status_image_at = UTC_TIMESTAMP()
                    """,
                    (
                        int(user_id),
                        start_coins,
                        pending_left,
                        image_name,
                        credited,
                        pending_left,
                        image_name,
                    ),
                )
        if credited > 0:
            from utils.danger_ready_mail import schedule_danger_ready_check
            schedule_danger_ready_check(user_id)

    async def add_pending_pvp_loss(self, user_id: int, amount: int) -> None:
        amount = max(0, int(amount))
        if amount <= 0:
            return
        from utils.settings import DEFAULT_USER_COINS

        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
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
                    (int(user_id), DEFAULT_USER_COINS, amount, amount),
                )

    async def increment_duel_rivals(self, user_a: int, user_b: int) -> None:
        a, b = int(user_a), int(user_b)
        if a == b:
            return
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                for left, right in ((a, b), (b, a)):
                    await cur.execute(
                        """
                        INSERT INTO duel_rival_stats (user_id, opponent_id, fights)
                        VALUES (%s, %s, 1)
                        ON DUPLICATE KEY UPDATE fights = fights + 1
                        """,
                        (left, right),
                    )

    async def get_top_duel_rival_id(self, user_id: int) -> int | None:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """
                    SELECT opponent_id
                    FROM duel_rival_stats
                    WHERE user_id = %s
                    ORDER BY fights DESC, opponent_id ASC
                    LIMIT 1
                    """,
                    (int(user_id),),
                )
                row = await cur.fetchone()
        return int(row[0]) if row else None
