# Reads and updates that row, because xp, level, and the member list are the core user row, used by levels and by cleanup.

import aiomysql

class UsersMixin:
    async def get_user_data(self, user_id: int):
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    "SELECT * FROM user_levels WHERE user_id = %s",
                    (user_id,),
                )
                return await cur.fetchone()

    async def create_user(self, user_id: int):
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "INSERT INTO user_levels (user_id, xp, level) VALUES (%s, 0, 1)",
                    (user_id,),
                )

    async def get_or_create_user(self, user_id: int):
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    "INSERT IGNORE INTO user_levels (user_id, xp, level) VALUES (%s, 0, 1)",
                    (user_id,),
                )
                await cur.execute(
                    "SELECT * FROM user_levels WHERE user_id = %s",
                    (user_id,),
                )
                return await cur.fetchone()

    async def update_user_xp(self, user_id: int, xp: int, level: int):
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "UPDATE user_levels SET xp = %s, level = %s WHERE user_id = %s",
                    (xp, level, user_id),
                )

    async def get_top_users(self, limit: int = 5):
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    """
                    SELECT * FROM user_levels
                    ORDER BY level DESC, xp DESC, RAND()
                    LIMIT %s
                    """,
                    (limit,),
                )
                return await cur.fetchall()

    async def get_user_rank(self, user_id: int) -> int:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    """
                    SELECT user_id
                    FROM user_levels
                    ORDER BY level DESC, xp DESC, RAND()
                    """
                )
                ordered_users = await cur.fetchall()
                for idx, row in enumerate(ordered_users, start=1):
                    if row['user_id'] == user_id:
                        return idx
                return 1

    async def get_all_user_levels(self):
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    "SELECT user_id, xp, level FROM user_levels ORDER BY user_id"
                )
                return await cur.fetchall()

    async def get_all_tracked_user_ids(self) -> set[int]:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute("SELECT user_id FROM user_levels")
                rows = await cur.fetchall()
                return {int(row[0]) for row in rows}

    async def get_top_users_by_coins(self, limit: int = 10) -> list[dict]:
        from utils.settings import DEFAULT_USER_COINS
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    """SELECT u.user_id, COALESCE(s.coins, %s) AS coins,
                    COALESCE(i.inventory_value, 0) AS inventory_value,
                    COALESCE(s.coins, %s) + COALESCE(i.inventory_value, 0) AS total_wealth
                    FROM (SELECT user_id FROM user_stats UNION SELECT DISTINCT user_id FROM user_inventory) AS u
                    LEFT JOIN user_stats AS s ON s.user_id = u.user_id
                    LEFT JOIN (SELECT user_id, SUM(sell_price) AS inventory_value FROM user_inventory GROUP BY user_id) AS i
                    ON i.user_id = u.user_id ORDER BY total_wealth DESC, u.user_id ASC LIMIT %s""",
                    (DEFAULT_USER_COINS, DEFAULT_USER_COINS, max(1, int(limit))),
                )
                rows = await cur.fetchall()
        for row in rows:
            row['coins'] = int(row.get('coins') if row.get('coins') is not None else DEFAULT_USER_COINS)
            row['inventory_value'] = int(row.get('inventory_value') or 0)
            row['total_wealth'] = int(row.get('total_wealth') or row['coins'])
        return rows

    async def get_all_user_item_counts_map(self) -> dict[int, dict[str, int]]:
        await self.sanitize_unknown_inventory_items()
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute("SELECT user_id, item_id, COUNT(*) AS cnt FROM user_inventory GROUP BY user_id, item_id")
                rows = await cur.fetchall()
        result: dict[int, dict[str, int]] = {}
        for user_id, item_id, count in rows:
            result.setdefault(int(user_id), {})[str(item_id)] = int(count)
        return result

    async def get_all_user_coins_map(self) -> dict[int, int]:
        from utils.settings import DEFAULT_USER_COINS
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute("SELECT user_id, coins FROM user_stats")
                rows = await cur.fetchall()
        return {int(uid): max(0, int(coins if coins is not None else DEFAULT_USER_COINS)) for uid, coins in rows}

    async def get_all_user_data_ids(self) -> set[int]:
        self._ensure_pool()
        queries = (
            "SELECT user_id FROM user_levels", "SELECT user_id FROM user_stats",
            "SELECT DISTINCT user_id FROM user_words", "SELECT DISTINCT user_id FROM user_profile_settings",
            "SELECT user_id FROM voice_channel_owners",             "SELECT DISTINCT user_id FROM user_inventory",
            "SELECT user_id FROM duel_rival_stats",
            "SELECT opponent_id FROM duel_rival_stats",
        )
        ids: set[int] = set()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                for query in queries:
                    await cur.execute(query)
                    ids.update(int(row[0]) for row in await cur.fetchall())
        return ids

    async def delete_users_data(self, user_ids: list[int]) -> int:
        if not user_ids:
            return 0
        self._ensure_pool()
        placeholders, params = ','.join(['%s'] * len(user_ids)), tuple(user_ids)
        tables = (
            'user_inventory', 'duel_rival_stats', 'user_words', 'user_stats',
            'user_profile_settings', 'voice_channel_owners', 'user_levels',
        )
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                for table in tables:
                    await cur.execute(f"DELETE FROM {table} WHERE user_id IN ({placeholders})", params)
                return cur.rowcount
