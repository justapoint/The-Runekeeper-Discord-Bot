# Reads and writes item counts per member, because item stacks are their own table, because loot, duels, and gifts all change them.

import aiomysql


class InventoryMixin:
    async def add_inventory_item(self, user_id: int, item_id: str, sell_price: int) -> int:
        from utils.danger_ready_mail import schedule_danger_ready_check

        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """
                    INSERT INTO user_inventory (user_id, item_id, sell_price, obtained_at)
                    VALUES (%s, %s, %s, UTC_TIMESTAMP())
                    """,
                    (user_id, item_id, int(sell_price)),
                )
                row_id = int(cur.lastrowid)
        schedule_danger_ready_check(user_id)
        return row_id

    async def add_inventory_items(self, user_id: int, items: list[tuple[str, int]]) -> int:
        if not items:
            return 0
        from utils.danger_ready_mail import schedule_danger_ready_check

        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.executemany(
                    """
                    INSERT INTO user_inventory (user_id, item_id, sell_price, obtained_at)
                    VALUES (%s, %s, %s, UTC_TIMESTAMP())
                    """,
                    [(user_id, item_id, int(price)) for item_id, price in items],
                )
                added = len(items)
        schedule_danger_ready_check(user_id)
        return added

    async def delete_inventory_by_row_ids(self, user_id: int, row_ids: list[int]) -> int:
        if not row_ids:
            return 0
        clean_ids = [int(row_id) for row_id in row_ids]
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                placeholders = ','.join(['%s'] * len(clean_ids))
                await cur.execute(
                    f"DELETE FROM user_inventory WHERE user_id = %s AND id IN ({placeholders})",
                    (user_id, *clean_ids),
                )
                return int(cur.rowcount)

    async def get_user_inventory(self, user_id: int) -> list[dict]:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    """
                    SELECT id, user_id, item_id, sell_price, obtained_at
                    FROM user_inventory
                    WHERE user_id = %s
                    ORDER BY obtained_at DESC, id DESC
                    """,
                    (user_id,),
                )
                rows = await cur.fetchall()
        await self._sanitize_inventory_rows(user_id, rows)
        return rows

    async def _sanitize_inventory_rows(self, user_id: int, rows: list[dict]) -> None:
        from utils.items.catalog import get_item, infer_item_rarity, replacement_item_id

        if not rows:
            return
        updates: list[tuple[int, str]] = []
        for row in rows:
            old_id = str(row['item_id'])
            if get_item(old_id) is not None:
                continue
            rarity = infer_item_rarity(old_id)
            new_id = replacement_item_id(old_id) if rarity not in ('legendary', 'chromatic') else replacement_item_id(old_id)
            if new_id == old_id:
                continue
            updates.append((int(row['id']), new_id))
            row['item_id'] = new_id
        if not updates:
            return
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.executemany(
                    'UPDATE user_inventory SET item_id = %s WHERE id = %s AND user_id = %s',
                    [(new_id, row_id, user_id) for row_id, new_id in updates],
                )

    async def sanitize_unknown_inventory_items(self, user_id: int | None = None) -> None:
        from utils.items.catalog import get_item

        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                if user_id is None:
                    await cur.execute(
                        'SELECT id, user_id, item_id FROM user_inventory'
                    )
                else:
                    await cur.execute(
                        'SELECT id, user_id, item_id FROM user_inventory WHERE user_id = %s',
                        (user_id,),
                    )
                rows = await cur.fetchall()
        by_user: dict[int, list[dict]] = {}
        for row in rows:
            if get_item(str(row['item_id'])) is not None:
                continue
            by_user.setdefault(int(row['user_id']), []).append(row)
        for uid, group in by_user.items():
            await self._sanitize_inventory_rows(uid, group)

    async def get_user_item_counts(self, user_id: int) -> dict[str, int]:
        await self.sanitize_unknown_inventory_items(user_id)
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """
                    SELECT item_id, COUNT(*) AS cnt
                    FROM user_inventory
                    WHERE user_id = %s
                    GROUP BY item_id
                    """,
                    (user_id,),
                )
                return {str(item_id): int(cnt) for item_id, cnt in await cur.fetchall()}

    async def get_user_ids_with_item_ids(self, item_ids: list[str]) -> set[int]:
        if not item_ids:
            return set()
        self._ensure_pool()
        placeholders = ', '.join(['%s'] * len(item_ids))
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    f"SELECT DISTINCT user_id FROM user_inventory WHERE item_id IN ({placeholders})",
                    tuple(item_ids),
                )
                return {int(row[0]) for row in await cur.fetchall()}

    async def count_inventory_by_item_ids(
        self, user_id: int, item_ids: list[str]
    ) -> int:
        if not item_ids:
            return 0
        await self.sanitize_unknown_inventory_items(user_id)
        self._ensure_pool()
        placeholders = ','.join(['%s'] * len(item_ids))
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    f"SELECT COUNT(*) FROM user_inventory WHERE user_id = %s "
                    f"AND item_id IN ({placeholders})",
                    (user_id, *item_ids),
                )
                row = await cur.fetchone()
                return int(row[0]) if row else 0

    async def sell_inventory_items(self, user_id: int, item_id: str, quantity: int) -> tuple[int, int] | None:
        if quantity <= 0:
            return None
        await self.sanitize_unknown_inventory_items(user_id)
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            await conn.autocommit(False)
            try:
                async with conn.cursor(aiomysql.DictCursor) as cur:
                    await cur.execute('\n                        SELECT id, sell_price FROM user_inventory\n                        WHERE user_id = %s AND item_id = %s\n                        ORDER BY sell_price DESC, id DESC\n                        LIMIT %s\n                        FOR UPDATE\n                        ', (user_id, item_id, quantity))
                    rows = await cur.fetchall()
                    if len(rows) < quantity:
                        await conn.rollback()
                        return None
                    ids = [int(row['id']) for row in rows]
                    total_price = sum((int(row['sell_price']) for row in rows))
                    placeholders = ','.join(['%s'] * len(ids))
                    await cur.execute(f'DELETE FROM user_inventory WHERE id IN ({placeholders})', tuple(ids))
                    await conn.commit()
                    return (quantity, total_price)
            except Exception:
                await conn.rollback()
                raise
            finally:
                await conn.autocommit(True)

    async def transfer_cheapest_inventory_item(self, from_user_id: int, to_user_id: int, item_id: str) -> dict | None:
        if int(from_user_id) == int(to_user_id):
            return None
        await self.sanitize_unknown_inventory_items(from_user_id)
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            await conn.autocommit(False)
            try:
                async with conn.cursor(aiomysql.DictCursor) as cur:
                    await cur.execute('\n                        SELECT id, item_id, sell_price FROM user_inventory\n                        WHERE user_id = %s AND item_id = %s\n                        ORDER BY sell_price ASC, id ASC\n                        LIMIT 1\n                        FOR UPDATE\n                        ', (from_user_id, item_id))
                    row = await cur.fetchone()
                    if not row:
                        await conn.rollback()
                        return None
                    row_id = int(row['id'])
                    sell_price = int(row['sell_price'])
                    transferred_item_id = str(row['item_id'])
                    await cur.execute('DELETE FROM user_inventory WHERE id = %s AND user_id = %s', (row_id, from_user_id))
                    if cur.rowcount <= 0:
                        await conn.rollback()
                        return None
                    await cur.execute('\n                        INSERT INTO user_inventory (user_id, item_id, sell_price, obtained_at)\n                        VALUES (%s, %s, %s, UTC_TIMESTAMP())\n                        ', (to_user_id, transferred_item_id, sell_price))
                    await conn.commit()
                    from utils.danger_ready_mail import schedule_danger_ready_check
                    schedule_danger_ready_check(to_user_id)
                    return {'item_id': transferred_item_id, 'sell_price': sell_price}
            except Exception:
                await conn.rollback()
                raise
            finally:
                await conn.autocommit(True)

    async def sell_inventory_by_item_ids(self, user_id: int, item_ids: list[str]) -> tuple[int, int] | None:
        if not item_ids:
            return None
        await self.sanitize_unknown_inventory_items(user_id)
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            await conn.autocommit(False)
            try:
                async with conn.cursor(aiomysql.DictCursor) as cur:
                    placeholders = ','.join(['%s'] * len(item_ids))
                    await cur.execute(f'\n                        SELECT id, sell_price FROM user_inventory\n                        WHERE user_id = %s AND item_id IN ({placeholders})\n                        FOR UPDATE\n                        ', (user_id, *item_ids))
                    rows = await cur.fetchall()
                    if not rows:
                        await conn.rollback()
                        return None
                    ids = [int(row['id']) for row in rows]
                    total_price = sum((int(row['sell_price']) for row in rows))
                    id_placeholders = ','.join(['%s'] * len(ids))
                    await cur.execute(f'DELETE FROM user_inventory WHERE id IN ({id_placeholders})', tuple(ids))
                    await conn.commit()
                    return (len(ids), total_price)
            except Exception:
                await conn.rollback()
                raise
            finally:
                await conn.autocommit(True)

    async def consume_inventory_by_item_ids(self, user_id: int, item_ids: list[str], quantity: int) -> int | None:
        if quantity <= 0 or not item_ids:
            return None
        await self.sanitize_unknown_inventory_items(user_id)
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            await conn.autocommit(False)
            try:
                async with conn.cursor(aiomysql.DictCursor) as cur:
                    placeholders = ','.join(['%s'] * len(item_ids))
                    await cur.execute(f'\n                        SELECT id FROM user_inventory\n                        WHERE user_id = %s AND item_id IN ({placeholders})\n                        ORDER BY id ASC\n                        LIMIT %s\n                        FOR UPDATE\n                        ', (user_id, *item_ids, quantity))
                    rows = await cur.fetchall()
                    if len(rows) < quantity:
                        await conn.rollback()
                        return None
                    ids = [int(row['id']) for row in rows]
                    id_placeholders = ','.join(['%s'] * len(ids))
                    await cur.execute(f'DELETE FROM user_inventory WHERE id IN ({id_placeholders})', tuple(ids))
                    await conn.commit()
                    return quantity
            except Exception:
                await conn.rollback()
                raise
            finally:
                await conn.autocommit(True)
