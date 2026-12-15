# Opens and closes the aiomysql pool, because a pool has to exist before any query, and reconnecting is a different job from the queries themselves.

import aiomysql
from config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME
from utils.settings import DB_POOL_MAXSIZE, DB_POOL_MINSIZE


class ConnectionMixin:
    def __init__(self):
        self.pool = None
        self._automod_enabled_cache: bool | None = None
        self._duels_enabled_cache: bool | None = None

    def _ensure_pool(self):
        if self.pool is None:
            raise RuntimeError('Database not connected. Call connect() first.')

    async def connect(self):
        self.pool = await aiomysql.create_pool(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            db=DB_NAME,
            autocommit=True,
            minsize=DB_POOL_MINSIZE,
            maxsize=DB_POOL_MAXSIZE,
        )
        await self.init_tables()

        try:
            await self.get_automod_enabled()
        except Exception:
            pass
        try:
            await self.get_duels_enabled()
        except Exception:
            pass

    async def close(self):
        if self.pool:
            self.pool.close()
            await self.pool.wait_closed()

    async def _table_exists(self, cur, table_name: str) -> bool:
        await cur.execute(
            """
            SELECT 1 FROM information_schema.TABLES
            WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
            """,
            (DB_NAME, table_name),
        )
        return await cur.fetchone() is not None

    async def _column_exists(self, cur, table_name: str, column_name: str) -> bool:
        await cur.execute(
            """
            SELECT 1 FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s AND COLUMN_NAME = %s
            """,
            (DB_NAME, table_name, column_name),
        )
        return await cur.fetchone() is not None

    async def _primary_key_columns(self, cur, table_name: str) -> list[str]:
        await cur.execute(
            """
            SELECT COLUMN_NAME
            FROM information_schema.KEY_COLUMN_USAGE
            WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s AND CONSTRAINT_NAME = 'PRIMARY'
            ORDER BY ORDINAL_POSITION
            """,
            (DB_NAME, table_name),
        )
        rows = await cur.fetchall()
        return [row[0] for row in rows]

    async def _migrate_legacy_schema(self, cur) -> dict[int, tuple[int, int]]:
        merged_levels: dict[int, tuple[int, int]] = {}
        if await self._table_exists(cur, 'user_levels') and await self._column_exists(cur, 'user_levels', 'guild_id'):
            await cur.execute("SELECT user_id, xp, level FROM user_levels")
            rows = await cur.fetchall()
            for user_id, xp, level in rows:
                current = merged_levels.get(user_id)
                if current is None or (level, xp) > (current[1], current[0]):
                    merged_levels[user_id] = (xp, level)
            await cur.execute("DROP TABLE user_levels")

        if await self._table_exists(cur, 'guild_settings'):
            await cur.execute("SELECT automod_enabled FROM guild_settings")
            guild_rows = await cur.fetchall()
            automod_enabled = int(any(row[0] for row in guild_rows))
            await cur.execute("DROP TABLE guild_settings")
            await cur.execute(
                """
                CREATE TABLE IF NOT EXISTS bot_settings (
                    id TINYINT NOT NULL PRIMARY KEY,
                    automod_enabled TINYINT DEFAULT 0
                )
                """
            )
            await cur.execute(
                "INSERT INTO bot_settings (id, automod_enabled) VALUES (1, %s) AS new_row "
                "ON DUPLICATE KEY UPDATE automod_enabled = GREATEST(automod_enabled, new_row.automod_enabled)",
                (automod_enabled,),
            )

        if (
            await self._table_exists(cur, 'user_profile_settings')
            and await self._column_exists(cur, 'user_profile_settings', 'guild_id')
        ):
            await cur.execute(
                "SELECT user_id, setting_key, setting_value FROM user_profile_settings"
            )
            rows = await cur.fetchall()
            merged_settings: dict[tuple[int, str], str] = {}
            for user_id, setting_key, setting_value in rows:
                merged_settings[(user_id, setting_key)] = setting_value
            await cur.execute("DROP TABLE user_profile_settings")
            await cur.execute(
                """
                CREATE TABLE IF NOT EXISTS user_profile_settings (
                    user_id BIGINT NOT NULL,
                    setting_key VARCHAR(64) NOT NULL,
                    setting_value VARCHAR(255) NOT NULL,
                    PRIMARY KEY (user_id, setting_key)
                )
                """
            )
            for (user_id, setting_key), setting_value in merged_settings.items():
                await cur.execute(
                    """
                    INSERT INTO user_profile_settings (user_id, setting_key, setting_value)
                    VALUES (%s, %s, %s)
                    """,
                    (user_id, setting_key, setting_value),
                )

        return merged_levels
