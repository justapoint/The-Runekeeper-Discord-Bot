# Reads and updates that danger row, because danger level and its cost are stored per member, apart from ordinary chat xp.

from __future__ import annotations
import aiomysql
from utils.danger_level import DANGER_LEVEL_DEFAULT, danger_levelup_cost, danger_levelup_reward_counts, normalize_danger_level
from utils.items import roll_item_of_rarity

class DangerMixin:
    async def get_danger_level(self, user_id: int) -> int:
        await self.ensure_user_stats_row(user_id)
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute('SELECT danger_level FROM user_stats WHERE user_id = %s', (user_id,))
                row = await cur.fetchone()
        if not row:
            return DANGER_LEVEL_DEFAULT
        return normalize_danger_level(row[0])

    async def get_all_user_danger_levels_map(self) -> dict[int, int]:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute('SELECT user_id, danger_level FROM user_stats')
                rows = await cur.fetchall()
        return {int(user_id): normalize_danger_level(level) for user_id, level in rows}

    async def get_user_total_wealth(self, user_id: int) -> dict:
        from utils.settings import DEFAULT_USER_COINS
        await self.ensure_user_stats_row(user_id)
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute('SELECT coins, danger_level FROM user_stats WHERE user_id = %s', (user_id,))
                row = await cur.fetchone()
                await cur.execute('\n                    SELECT COALESCE(SUM(sell_price), 0)\n                    FROM user_inventory\n                    WHERE user_id = %s\n                    ', (user_id,))
                inv_row = await cur.fetchone()
        coins = DEFAULT_USER_COINS
        danger_level = DANGER_LEVEL_DEFAULT
        if row:
            coins = max(0, int(row[0] if row[0] is not None else DEFAULT_USER_COINS))
            danger_level = normalize_danger_level(row[1])
        inventory_value = max(0, int(inv_row[0] if inv_row else 0))
        return {'coins': coins, 'inventory_value': inventory_value, 'total_wealth': coins + inventory_value, 'danger_level': danger_level}

    async def try_danger_levelup(self, user_id: int) -> dict | None:
        await self.ensure_user_stats_row(user_id)
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            await conn.autocommit(False)
            try:
                async with conn.cursor(aiomysql.DictCursor) as cur:
                    await cur.execute('\n                        SELECT coins, danger_level\n                        FROM user_stats\n                        WHERE user_id = %s\n                        FOR UPDATE\n                        ', (user_id,))
                    stats = await cur.fetchone()
                    if not stats:
                        await conn.rollback()
                        return None
                    current = normalize_danger_level(stats.get('danger_level'))
                    coins = max(0, int(stats.get('coins') or 0))
                    target = current + 1
                    cost = danger_levelup_cost(target)
                    await cur.execute('\n                        SELECT COALESCE(SUM(sell_price), 0) AS inventory_value\n                        FROM user_inventory\n                        WHERE user_id = %s\n                        ', (user_id,))
                    inv = await cur.fetchone()
                    inventory_value = max(0, int((inv or {}).get('inventory_value') or 0))
                    if coins + inventory_value < cost:
                        await conn.rollback()
                        return None
                    await cur.execute('DELETE FROM user_inventory WHERE user_id = %s', (user_id,))
                    await cur.execute('\n                        UPDATE user_stats\n                        SET coins = 0,\n                            danger_level = %s,\n                            danger_ready_notified_for = 0\n                        WHERE user_id = %s\n                        ', (target, user_id))
                    legendary_n, chromatic_n = danger_levelup_reward_counts(target)
                    reward_rows: list[tuple[str, int]] = []
                    for _ in range(legendary_n):
                        item, price, _name = roll_item_of_rarity('legendary')
                        reward_rows.append((item.item_id, int(price)))
                    for _ in range(chromatic_n):
                        item, price, _name = roll_item_of_rarity('chromatic')
                        reward_rows.append((item.item_id, int(price)))
                    if reward_rows:
                        await cur.executemany('\n                            INSERT INTO user_inventory\n                                (user_id, item_id, sell_price, obtained_at)\n                            VALUES (%s, %s, %s, UTC_TIMESTAMP())\n                            ', [(user_id, item_id, price) for item_id, price in reward_rows])
                    await conn.commit()
                    return {'previous_level': current, 'new_level': target, 'cost': cost, 'spent_coins': coins, 'spent_inventory': inventory_value, 'legendary_count': legendary_n, 'chromatic_count': chromatic_n, 'rewards': reward_rows}
            except Exception:
                await conn.rollback()
                raise
            finally:
                await conn.autocommit(True)

    async def claim_danger_ready_notify(self, user_id: int, target_level: int) -> bool:
        target = max(1, int(target_level))
        await self.ensure_user_stats_row(user_id)
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute('\n                    UPDATE user_stats\n                    SET danger_ready_notified_for = %s\n                    WHERE user_id = %s\n                      AND danger_ready_notified_for < %s\n                    ', (target, user_id, target))
                return cur.rowcount > 0
