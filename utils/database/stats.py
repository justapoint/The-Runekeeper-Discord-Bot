# Writes those counters and can delete rare words, because message counts and favorite words are bulky and should stay off the main user row.

import aiomysql


class StatsMixin:
    async def increment_user_stats_batch(self, updates: dict[int, dict[str, int]]):
        if not updates:
            return
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                for user_id, deltas in updates.items():
                    messages_total = int(deltas.get('messages_total', 0))
                    messages_xp = int(deltas.get('messages_xp', 0))
                    voice_ticks = int(deltas.get('voice_ticks', 0))
                    if messages_total == messages_xp == voice_ticks == 0:
                        continue
                    await cur.execute(
                        """
                        INSERT INTO user_stats (user_id, messages_total, messages_xp, voice_ticks, last_active_at)
                        VALUES (%s, %s, %s, %s, UTC_TIMESTAMP()) AS new_row
                        ON DUPLICATE KEY UPDATE
                            messages_total = messages_total + new_row.messages_total,
                            messages_xp = messages_xp + new_row.messages_xp,
                            voice_ticks = voice_ticks + new_row.voice_ticks,
                            last_active_at = UTC_TIMESTAMP()
                        """,
                        (user_id, messages_total, messages_xp, voice_ticks),
                    )

    async def ensure_user_stats_row(self, user_id: int):
        from utils.settings import DEFAULT_USER_COINS

        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                    await cur.execute(
                        """
                        INSERT INTO user_stats (
                            user_id, messages_total, messages_xp, voice_ticks,
                            duel_wins, duel_boss_wins, duel_defenses,
                            coins, danger_level, last_active_at
                        )
                        VALUES (%s, 0, 0, 0, 0, 0, 0, %s, 1, UTC_TIMESTAMP())
                        ON DUPLICATE KEY UPDATE user_id = user_id
                        """,
                        (user_id, DEFAULT_USER_COINS),
                    )

    async def upsert_user_words_batch(self, rows: list[tuple[int, str, int]]):
        if not rows:
            return
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.executemany(
                    """
                    INSERT INTO user_words (user_id, word, count)
                    VALUES (%s, %s, %s) AS new_row
                    ON DUPLICATE KEY UPDATE count = count + new_row.count
                    """,
                    rows,
                )

    async def get_user_stats(self, user_id: int):
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    "SELECT * FROM user_stats WHERE user_id = %s",
                    (user_id,),
                )
                return await cur.fetchone()

    async def get_user_top_words(self, user_id: int, limit: int = 20):
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    """
                    SELECT word, count FROM user_words
                    WHERE user_id = %s
                    ORDER BY count DESC, word ASC
                    LIMIT %s
                    """,
                    (user_id, limit),
                )
                return await cur.fetchall()

    async def garbage_collect_user_words(self, min_count: int) -> int:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "DELETE FROM user_words WHERE count < %s",
                    (min_count,),
                )
                return cur.rowcount
