# Creates the tables and reads or writes those shared rows, because tables, coins, voice-room owners, backups, and integration cursors are storage that several features share.

from datetime import datetime

import aiomysql


class SchemaMixin:
    async def init_tables(self):
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute('SET SESSION sql_notes = 0')
                merged_levels = await self._migrate_legacy_schema(cur)
                await cur.execute('\n                    CREATE TABLE IF NOT EXISTS user_levels (\n                        user_id BIGINT NOT NULL PRIMARY KEY,\n                        xp BIGINT DEFAULT 0,\n                        level INT DEFAULT 1\n                    )\n                ')
                for user_id, (xp, level) in merged_levels.items():
                    await cur.execute('INSERT INTO user_levels (user_id, xp, level) VALUES (%s, %s, %s)', (user_id, xp, level))
                await cur.execute('\n                    CREATE TABLE IF NOT EXISTS bot_settings (\n                        id TINYINT NOT NULL PRIMARY KEY,\n                        automod_enabled TINYINT DEFAULT 0\n                    )\n                ')
                if not await self._column_exists(cur, 'bot_settings', 'slash_tree_hash'):
                    await cur.execute('ALTER TABLE bot_settings ADD COLUMN slash_tree_hash VARCHAR(64) NULL')
                if not await self._column_exists(cur, 'bot_settings', 'duels_enabled'):
                    await cur.execute(
                        'ALTER TABLE bot_settings ADD COLUMN duels_enabled TINYINT NOT NULL DEFAULT 1'
                    )
                await cur.execute('\n                    INSERT INTO bot_settings (id, automod_enabled)\n                    SELECT 1, 0 FROM DUAL\n                    WHERE NOT EXISTS (SELECT 1 FROM bot_settings WHERE id = 1)\n                    ')
                await cur.execute('\n                    CREATE TABLE IF NOT EXISTS channel_panels (\n                        panel_key VARCHAR(64) NOT NULL PRIMARY KEY,\n                        channel_id BIGINT NOT NULL,\n                        content_hash VARCHAR(64) NOT NULL,\n                        message_ids_json TEXT NOT NULL,\n                        updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP\n                            ON UPDATE CURRENT_TIMESTAMP\n                    )\n                ')
                await cur.execute('\n                    CREATE TABLE IF NOT EXISTS user_profile_settings (\n                        user_id BIGINT NOT NULL,\n                        setting_key VARCHAR(64) NOT NULL,\n                        setting_value VARCHAR(255) NOT NULL,\n                        PRIMARY KEY (user_id, setting_key)\n                    )\n                ')
                await cur.execute('\n                    CREATE TABLE IF NOT EXISTS user_stats (\n                        user_id BIGINT NOT NULL PRIMARY KEY,\n                        messages_total BIGINT DEFAULT 0,\n                        messages_xp BIGINT DEFAULT 0,\n                        voice_ticks BIGINT DEFAULT 0,\n                        duel_wins BIGINT NOT NULL DEFAULT 0,\n                        duel_boss_wins BIGINT NOT NULL DEFAULT 0,\n                        duel_defenses BIGINT NOT NULL DEFAULT 0,\n                        coins BIGINT NOT NULL DEFAULT 300,\n                        danger_level INT NOT NULL DEFAULT 1,\n                        last_active_at DATETIME NULL\n                    )\n                ')
                if not await self._column_exists(cur, 'user_stats', 'duel_wins'):
                    await cur.execute('ALTER TABLE user_stats ADD COLUMN duel_wins BIGINT NOT NULL DEFAULT 0')
                if not await self._column_exists(cur, 'user_stats', 'duel_boss_wins'):
                    await cur.execute('ALTER TABLE user_stats ADD COLUMN duel_boss_wins BIGINT NOT NULL DEFAULT 0')
                if not await self._column_exists(cur, 'user_stats', 'duel_defenses'):
                    await cur.execute('ALTER TABLE user_stats ADD COLUMN duel_defenses BIGINT NOT NULL DEFAULT 0')
                if not await self._column_exists(cur, 'user_stats', 'coins'):
                    await cur.execute('ALTER TABLE user_stats ADD COLUMN coins BIGINT NOT NULL DEFAULT 300')
                if not await self._column_exists(cur, 'user_stats', 'danger_level'):
                    await cur.execute('ALTER TABLE user_stats ADD COLUMN danger_level INT NOT NULL DEFAULT 1')
                if not await self._column_exists(cur, 'user_stats', 'danger_ready_notified_for'):
                    await cur.execute('ALTER TABLE user_stats ADD COLUMN danger_ready_notified_for INT NOT NULL DEFAULT 0')
                if not await self._column_exists(cur, 'user_stats', 'last_status_at'):
                    await cur.execute('ALTER TABLE user_stats ADD COLUMN last_status_at DATETIME NULL')
                if not await self._column_exists(cur, 'user_stats', 'pending_pvp_losses'):
                    await cur.execute('ALTER TABLE user_stats ADD COLUMN pending_pvp_losses BIGINT NOT NULL DEFAULT 0')
                if not await self._column_exists(cur, 'user_stats', 'status_image_name'):
                    await cur.execute('ALTER TABLE user_stats ADD COLUMN status_image_name VARCHAR(32) NULL')
                if not await self._column_exists(cur, 'user_stats', 'last_status_image_at'):
                    await cur.execute('ALTER TABLE user_stats ADD COLUMN last_status_image_at DATETIME NULL')
                await cur.execute('\n                    CREATE TABLE IF NOT EXISTS duel_rival_stats (\n                        user_id BIGINT NOT NULL,\n                        opponent_id BIGINT NOT NULL,\n                        fights INT NOT NULL DEFAULT 0,\n                        PRIMARY KEY (user_id, opponent_id),\n                        INDEX idx_duel_rival_user_fights (user_id, fights)\n                    )\n                ')
                await cur.execute('UPDATE user_stats SET coins = 0 WHERE coins < 0')
                await cur.execute('\n                    UPDATE user_stats\n                    SET danger_level = 1\n                    WHERE danger_level IS NULL OR danger_level < 1\n                    ')
                await cur.execute('\n                    CREATE TABLE IF NOT EXISTS user_words (\n                        user_id BIGINT NOT NULL,\n                        word VARCHAR(64) NOT NULL,\n                        count INT NOT NULL DEFAULT 0,\n                        PRIMARY KEY (user_id, word),\n                        INDEX idx_user_words_user_count (user_id, count)\n                    )\n                ')
                await cur.execute('\n                    CREATE TABLE IF NOT EXISTS youtube_seen_videos (\n                        video_id VARCHAR(64) NOT NULL PRIMARY KEY,\n                        channel_id VARCHAR(64) NOT NULL\n                    )\n                ')
                if await self._primary_key_columns(cur, 'youtube_seen_videos') == ['channel_id']:
                    await cur.execute(
                        'ALTER TABLE youtube_seen_videos DROP PRIMARY KEY, ADD PRIMARY KEY (video_id)'
                    )
                await cur.execute('\n                    CREATE TABLE IF NOT EXISTS free_games_seen (\n                        store_key VARCHAR(64) NOT NULL,\n                        giveaway_id VARCHAR(64) NOT NULL,\n                        PRIMARY KEY (store_key, giveaway_id)\n                    )\n                ')
                await cur.execute('\n                    CREATE TABLE IF NOT EXISTS voice_channel_owners (\n                        user_id BIGINT NOT NULL PRIMARY KEY,\n                        channel_id BIGINT NOT NULL,\n                        UNIQUE KEY uq_voice_channel_owners_channel (channel_id)\n                    )\n                ')
                await cur.execute('\n                    CREATE TABLE IF NOT EXISTS backup_meta (\n                        id TINYINT NOT NULL PRIMARY KEY,\n                        snapshot_hash VARCHAR(64) NULL,\n                        total_rows INT NOT NULL DEFAULT 0,\n                        counts_json TEXT NULL,\n                        last_sent_at DATETIME NULL\n                    )\n                ')
                await cur.execute('\n                    INSERT INTO backup_meta (id, snapshot_hash, total_rows, counts_json, last_sent_at)\n                    SELECT 1, NULL, 0, NULL, NULL FROM DUAL\n                    WHERE NOT EXISTS (SELECT 1 FROM backup_meta WHERE id = 1)\n                    ')
                await cur.execute('\n                    CREATE TABLE IF NOT EXISTS user_inventory (\n                        id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,\n                        user_id BIGINT NOT NULL,\n                        item_id VARCHAR(64) NOT NULL,\n                        sell_price INT NOT NULL,\n                        obtained_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,\n                        INDEX idx_user_inventory_user (user_id),\n                        INDEX idx_user_inventory_user_item (user_id, item_id)\n                    )\n                ')
                await cur.execute('\n                    CREATE TABLE IF NOT EXISTS duel_battle_logs (\n                        id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,\n                        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,\n                        challenger_id BIGINT NOT NULL,\n                        defender_id BIGINT NULL,\n                        challenger_name VARCHAR(64) NOT NULL,\n                        defender_name VARCHAR(64) NOT NULL,\n                        challenger_won TINYINT NOT NULL,\n                        challenger_chance INT NOT NULL,\n                        is_boss TINYINT NOT NULL DEFAULT 0,\n                        challenger_coins_delta INT NOT NULL DEFAULT 0,\n                        defender_coins_delta INT NOT NULL DEFAULT 0,\n                        INDEX idx_duel_logs_defender_time (defender_id, created_at),\n                        INDEX idx_duel_logs_challenger_time (challenger_id, created_at),\n                        INDEX idx_duel_logs_created (created_at)\n                    )\n                ')
                await cur.execute('DROP TABLE IF EXISTS user_expeditions')
                await cur.execute('SET SESSION sql_notes = 1')


class VoiceMixin:
    async def get_all_voice_channel_owners(self) -> dict[int, int]:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute("SELECT user_id, channel_id FROM voice_channel_owners")
                rows = await cur.fetchall()
                return {int(user_id): int(channel_id) for user_id, channel_id in rows}

    async def set_voice_channel_owner(self, user_id: int, channel_id: int):
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "DELETE FROM voice_channel_owners WHERE channel_id = %s OR user_id = %s",
                    (channel_id, user_id),
                )
                await cur.execute(
                    """
                    INSERT INTO voice_channel_owners (user_id, channel_id)
                    VALUES (%s, %s)
                    """,
                    (user_id, channel_id),
                )

    async def clear_voice_channel_owner_by_user(self, user_id: int):
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "DELETE FROM voice_channel_owners WHERE user_id = %s",
                    (user_id,),
                )

    async def clear_voice_channel_owner_by_channel(self, channel_id: int):
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "DELETE FROM voice_channel_owners WHERE channel_id = %s",
                    (channel_id,),
                )


class IntegrationsMixin:
    async def get_youtube_seen_state(self) -> tuple[set[str], set[str]]:
        """Every video the bot has already seen, and every channel that already has a row."""
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute("SELECT video_id, channel_id FROM youtube_seen_videos")
                rows = await cur.fetchall()
        seen: set[str] = set()
        channels: set[str] = set()
        for video_id, channel_id in rows:
            seen.add(str(video_id))
            if channel_id:
                channels.add(str(channel_id))
        return seen, channels

    async def add_youtube_seen(self, channel_id: str, video_id: str):
        if not video_id:
            return
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """
                    INSERT IGNORE INTO youtube_seen_videos (video_id, channel_id)
                    VALUES (%s, %s)
                    """,
                    (video_id, channel_id or ''),
                )

    async def add_youtube_seen_many(self, video_ids: list[str], channel_id: str = ''):
        ids = [video_id for video_id in video_ids if video_id]
        if not ids:
            return
        rows = [(video_id, channel_id or '') for video_id in ids]
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.executemany(
                    """
                    INSERT IGNORE INTO youtube_seen_videos (video_id, channel_id)
                    VALUES (%s, %s)
                    """,
                    rows,
                )

    async def get_free_games_seen_ids(self, store_key: str) -> set[str]:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "SELECT giveaway_id FROM free_games_seen WHERE store_key = %s",
                    (store_key,),
                )
                rows = await cur.fetchall()
                return {str(row[0]) for row in rows}

    async def add_free_games_seen_ids(self, store_key: str, giveaway_ids: list[str]):
        if not giveaway_ids:
            return
        self._ensure_pool()
        rows = [(store_key, giveaway_id) for giveaway_id in giveaway_ids]
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.executemany(
                    """
                    INSERT IGNORE INTO free_games_seen (store_key, giveaway_id)
                    VALUES (%s, %s)
                    """,
                    rows,
                )


class BackupMixin:
    async def get_backup_meta(self) -> dict | None:
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    "SELECT last_sent_at FROM backup_meta WHERE id = 1"
                )
                return await cur.fetchone()

    async def set_backup_meta(self, last_sent_at: datetime | None = None):
        self._ensure_pool()
        sent_at = last_sent_at or datetime.utcnow()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """
                    INSERT INTO backup_meta (id, last_sent_at)
                    VALUES (1, %s) AS new_row
                    ON DUPLICATE KEY UPDATE
                        last_sent_at = new_row.last_sent_at
                    """,
                    (sent_at,),
                )


class CoinsMixin:
    async def wipe_economy_duel_data(self, coins: int) -> dict:
        target_coins = max(0, int(coins))
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute('SELECT COUNT(*) FROM user_inventory')
                inventory_deleted = int((await cur.fetchone())[0] or 0)
                await cur.execute('DELETE FROM user_inventory')
                await cur.execute('SELECT COUNT(*) FROM duel_battle_logs')
                logs_deleted = int((await cur.fetchone())[0] or 0)
                await cur.execute('DELETE FROM duel_battle_logs')
                if await self._table_exists(cur, 'user_expeditions'):
                    await cur.execute('DROP TABLE IF EXISTS user_expeditions')
                if await self._table_exists(cur, 'duel_rival_stats'):
                    await cur.execute('DELETE FROM duel_rival_stats')
                await cur.execute('\n                    UPDATE user_stats\n                    SET coins = %s,\n                        duel_wins = 0,\n                        duel_boss_wins = 0,\n                        duel_defenses = 0,\n                        danger_level = 1,\n                        danger_ready_notified_for = 0,\n                        pending_pvp_losses = 0,\n                        last_status_at = NULL,\n                        status_image_name = NULL,\n                        last_status_image_at = NULL\n                    ', (target_coins,))
                users_updated = cur.rowcount
        return {'users_updated': max(0, int(users_updated)), 'inventory_deleted': inventory_deleted, 'logs_deleted': logs_deleted, 'coins': target_coins}

    async def try_spend_coins(self, user_id: int, amount: int) -> bool:
        if amount <= 0:
            return True
        await self.ensure_user_stats_row(user_id)
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute('\n                    UPDATE user_stats\n                    SET coins = coins - %s\n                    WHERE user_id = %s AND coins >= %s\n                    ', (amount, user_id, amount))
                return cur.rowcount > 0

    async def add_coins(self, user_id: int, amount: int):
        if amount <= 0:
            return
        from utils.danger_ready_mail import schedule_danger_ready_check
        from utils.settings import DEFAULT_USER_COINS
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                start_coins = DEFAULT_USER_COINS + amount
                await cur.execute('\n                    INSERT INTO user_stats (\n                        user_id, messages_total, messages_xp, voice_ticks,\n                        duel_wins, coins, last_active_at\n                    )\n                    VALUES (%s, 0, 0, 0, 0, %s, UTC_TIMESTAMP())\n                    ON DUPLICATE KEY UPDATE coins = coins + %s\n                    ', (user_id, start_coins, amount))
        schedule_danger_ready_check(user_id)

    async def transfer_coins(self, from_user_id: int, to_user_id: int, amount: int) -> bool:
        if amount <= 0:
            return False
        if int(from_user_id) == int(to_user_id):
            return False
        from utils.danger_ready_mail import schedule_danger_ready_check
        from utils.settings import DEFAULT_USER_COINS
        await self.ensure_user_stats_row(from_user_id)
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            await conn.autocommit(False)
            try:
                async with conn.cursor() as cur:
                    await cur.execute('\n                        UPDATE user_stats\n                        SET coins = coins - %s\n                        WHERE user_id = %s AND coins >= %s\n                        ', (amount, from_user_id, amount))
                    if cur.rowcount <= 0:
                        await conn.rollback()
                        return False
                    start_coins = DEFAULT_USER_COINS + amount
                    await cur.execute('\n                        INSERT INTO user_stats (\n                            user_id, messages_total, messages_xp, voice_ticks,\n                            duel_wins, coins, last_active_at\n                        )\n                        VALUES (%s, 0, 0, 0, 0, %s, UTC_TIMESTAMP())\n                        ON DUPLICATE KEY UPDATE coins = coins + %s\n                        ', (to_user_id, start_coins, amount))
                    await conn.commit()
                    schedule_danger_ready_check(to_user_id)
                    return True
            except Exception:
                await conn.rollback()
                raise
            finally:
                await conn.autocommit(True)

    async def set_coins(self, user_id: int, amount: int):
        from utils.danger_ready_mail import schedule_danger_ready_check
        coins = max(0, int(amount))
        self._ensure_pool()
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute('\n                    INSERT INTO user_stats (\n                        user_id, messages_total, messages_xp, voice_ticks,\n                        duel_wins, coins, last_active_at\n                    )\n                    VALUES (%s, 0, 0, 0, 0, %s, UTC_TIMESTAMP())\n                    ON DUPLICATE KEY UPDATE coins = %s\n                    ', (user_id, coins, coins))
        schedule_danger_ready_check(user_id)
