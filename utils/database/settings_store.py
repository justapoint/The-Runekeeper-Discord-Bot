# Stores those settings as rows, because duels lock, automod, panel message ids, and the slash-command hash must survive a restart.

import json

import aiomysql


class SettingsMixin:
    async def get_automod_enabled(self) -> bool:
        if self._automod_enabled_cache is not None:
            return self._automod_enabled_cache
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "SELECT automod_enabled FROM bot_settings WHERE id = 1"
                )
                row = await cur.fetchone()
                enabled = bool(row[0]) if row else False
                self._automod_enabled_cache = enabled
                return enabled

    async def get_duels_enabled(self) -> bool:
        if self._duels_enabled_cache is not None:
            return self._duels_enabled_cache
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "SELECT duels_enabled FROM bot_settings WHERE id = 1"
                )
                row = await cur.fetchone()
                enabled = True if not row else bool(row[0])
                self._duels_enabled_cache = enabled
                return enabled

    async def set_duels_enabled(self, enabled: bool) -> None:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """
                    INSERT INTO bot_settings (id, automod_enabled, duels_enabled)
                    VALUES (1, 0, %s) AS new_row
                    ON DUPLICATE KEY UPDATE duels_enabled = new_row.duels_enabled
                    """,
                    (1 if enabled else 0,),
                )
        self._duels_enabled_cache = bool(enabled)

    async def set_automod_enabled(self, enabled: bool):
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """
                    INSERT INTO bot_settings (id, automod_enabled) VALUES (1, %s)
                    ON DUPLICATE KEY UPDATE automod_enabled = %s
                    """,
                    (1 if enabled else 0, 1 if enabled else 0),
                )
        self._automod_enabled_cache = bool(enabled)

    async def get_channel_panel(self, panel_key: str) -> dict | None:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    """
                    SELECT channel_id, content_hash, message_ids_json
                    FROM channel_panels
                    WHERE panel_key = %s
                    """,
                    (panel_key,),
                )
                row = await cur.fetchone()
        if not row:
            return None
        try:
            message_ids = json.loads(row['message_ids_json'] or '[]')
        except (TypeError, json.JSONDecodeError):
            message_ids = []
        if not isinstance(message_ids, list):
            message_ids = []
        return {
            'channel_id': int(row['channel_id']),
            'content_hash': str(row['content_hash'] or ''),
            'message_ids': [int(mid) for mid in message_ids],
        }

    async def set_channel_panel(
        self,
        panel_key: str,
        *,
        channel_id: int,
        content_hash: str,
        message_ids: list[int],
    ) -> None:
        self._ensure_pool()
        payload = json.dumps([int(mid) for mid in message_ids], ensure_ascii=False)
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """
                    INSERT INTO channel_panels
                        (panel_key, channel_id, content_hash, message_ids_json)
                    VALUES (%s, %s, %s, %s) AS new_row
                    ON DUPLICATE KEY UPDATE
                        channel_id = new_row.channel_id,
                        content_hash = new_row.content_hash,
                        message_ids_json = new_row.message_ids_json
                    """,
                    (panel_key, int(channel_id), str(content_hash), payload),
                )

    async def delete_channel_panel(self, panel_key: str) -> None:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "DELETE FROM channel_panels WHERE panel_key = %s",
                    (panel_key,),
                )

    async def get_slash_tree_hash(self) -> str | None:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "SELECT slash_tree_hash FROM bot_settings WHERE id = 1"
                )
                row = await cur.fetchone()
        if not row or not row[0]:
            return None
        return str(row[0])

    async def set_slash_tree_hash(self, tree_hash: str) -> None:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """
                    INSERT INTO bot_settings (id, automod_enabled, slash_tree_hash)
                    VALUES (1, 0, %s) AS new_row
                    ON DUPLICATE KEY UPDATE slash_tree_hash = new_row.slash_tree_hash
                    """,
                    (str(tree_hash),),
                )

    async def get_user_setting(self, user_id: int, setting_key: str, default: str | None = None):
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """SELECT setting_value FROM user_profile_settings
                       WHERE user_id = %s AND setting_key = %s""",
                    (user_id, setting_key),
                )
                row = await cur.fetchone()
                if not row:
                    return default
                return row[0]

    async def set_user_setting(self, user_id: int, setting_key: str, setting_value: str):
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """INSERT INTO user_profile_settings (user_id, setting_key, setting_value)
                       VALUES (%s, %s, %s)
                       ON DUPLICATE KEY UPDATE setting_value = %s""",
                    (user_id, setting_key, setting_value, setting_value),
                )
