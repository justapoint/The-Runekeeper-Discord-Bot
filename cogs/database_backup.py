# Dumps the database, compresses it, and posts the file into the backup channel, because the MySQL data should survive a disk failure, so a copy has to leave the machine on a schedule.

from datetime import datetime, timedelta, timezone
import gzip
import io
import json

import aiomysql
import discord
from discord.ext import commands, tasks

from ids import CHANNEL_DB_BACKUP_ID
from utils.commands_registry import can_use_command
from utils.database import db
from utils.keyboard_layout import command_aliases
from utils.messages import (
    BACKUP_CHANNEL_MISSING,
    BACKUP_FORCE_FAILED,
    BACKUP_FORCE_SENT,
    BACKUP_NEVER_SENT,
    BACKUP_TIME_UNTIL,
    BACKUP_TOO_LARGE,
    ERROR_NOT_MODERATOR,
)
from utils.settings import DB_BACKUP_DISCORD_MAX_BYTES, DB_BACKUP_INTERVAL_HOURS
from utils.temp_messages import send_temp_message


class BackupCycleMixin:
    @tasks.loop(hours=1)
    async def backup_loop(self):
        """Runs one backup cycle when the interval has passed, because the database copy has to leave on a schedule without a person starting it."""
        try:
            if await self._is_due():
                await self._run_backup_cycle()
        except (discord.HTTPException, OSError, aiomysql.Error):
            pass

    @backup_loop.before_loop
    async def _before_backup_loop(self):
        """Waits until the bot is ready, because the loop must wait until Discord is connected before it looks up the backup channel."""
        await self.bot.wait_until_ready()

    @staticmethod
    def _parse_last_sent(meta: dict | None) -> datetime | None:
        """Returns that time in UTC, or None when no backup has been sent, because the next backup is measured from the last successful send."""
        if not meta or (raw := meta.get("last_sent_at")) is None:
            return None
        if isinstance(raw, datetime):
            return raw.replace(tzinfo=timezone.utc) if raw.tzinfo is None else raw.astimezone(timezone.utc)
        return None

    async def _is_due(self) -> bool:
        """Returns True when nothing has been sent yet or the interval has elapsed, because a backup should go out only after the configured hours have passed."""
        last_sent = self._parse_last_sent(await db.get_backup_meta())
        return last_sent is None or datetime.now(timezone.utc) - last_sent >= timedelta(hours=DB_BACKUP_INTERVAL_HOURS)

    async def seconds_until_next_backup(self) -> int | None:
        """Returns the remaining seconds, or None when no backup has been sent, because the backuptime command needs the wait until the next copy."""
        last_sent = self._parse_last_sent(await db.get_backup_meta())
        if last_sent is None:
            return None
        return max(0, int((last_sent + timedelta(hours=DB_BACKUP_INTERVAL_HOURS) - datetime.now(timezone.utc)).total_seconds()))

    async def _run_backup_cycle(self) -> str:
        """Builds the snapshot, sends it to the backup channel, and returns sent, channel_missing, or error, because a scheduled run and the manual command share one send path."""
        snapshot = await self._build_snapshot()
        if snapshot is None:
            return "error"
        channel = self.bot.get_channel(CHANNEL_DB_BACKUP_ID)
        if channel is None:
            try:
                channel = await self.bot.fetch_channel(CHANNEL_DB_BACKUP_ID)
            except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                return "channel_missing"
        now = datetime.now(timezone.utc)
        try:
            await self._send_snapshot(
                channel,
                snapshot=snapshot,
                saved_at=now.isoformat(timespec="seconds"),
                stamp=now.strftime("%Y%m%d_%H%M%S"),
            )
        except (discord.Forbidden, discord.HTTPException, RuntimeError):
            return "error"
        await db.set_backup_meta()
        print("[DB BACKUP] Backup sent to Discord.")
        return "sent"


class BackupFormattersMixin:
    @staticmethod
    def _people_count(snapshot: dict) -> int:
        """Returns the user_levels count from the snapshot, because the backup message says how many people are in the copy."""
        return int(snapshot.get("counts", {}).get("user_levels", 0))

    @staticmethod
    def _format_duration(seconds: int) -> str:
        """Returns that duration as text, because the wait until the next backup is shown as hours, minutes, and seconds."""
        hours, rem = divmod(seconds, 3600)
        minutes, secs = divmod(rem, 60)
        parts = []
        if hours:
            parts.append(f"{hours} ")
        if minutes or hours:
            parts.append(f"{minutes} ")
        if not hours:
            parts.append(f"{secs} ")
        return " ".join(parts)

    @staticmethod
    def _format_bytes(size: int) -> str:
        """Returns the size in bytes, kilobytes, or megabytes, because the backup message says how big the file is."""
        if size < 1024:
            return f"{size} "
        kb = size / 1024
        if kb < 1024:
            return f"{f'{kb:.1f}'.rstrip('0').rstrip('.')} "
        return f"{f'{kb / 1024:.1f}'.rstrip('0').rstrip('.')} "

    def _compress_snapshot(self, snapshot: dict, *, saved_at: str, part: int | None = None, parts_total: int | None = None) -> bytes:
        """Returns the gzip bytes, with a part number when the copy is split, because discord accepts a file more readily when the snapshot is gzipped."""
        payload = {"saved_at": saved_at, "snapshot": snapshot}
        if part is not None and parts_total is not None:
            payload["part"] = part
            payload["parts_total"] = parts_total
        raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), default=str).encode("utf-8")
        return gzip.compress(raw, compresslevel=9)

    def _split_snapshot(self, snapshot: dict) -> tuple[dict, dict]:
        """Splits the users in half and returns the two parts, because a snapshot past Discord's size limit has to go out as two files."""
        user_ids = sorted(int(row["user_id"]) for row in snapshot.get("tables", {}).get("user_levels", []))
        midpoint = (len(user_ids) + 1) // 2
        first_ids, second_ids = set(user_ids[:midpoint]), set(user_ids[midpoint:])

        def build_part(ids: set[int], include_global: bool) -> dict:
            """Returns the tables whose rows match this set of user ids, because each half needs its own tables, and the global tables belong on one part."""
            tables, counts, total_rows = {}, {}, 0
            for table_name, rows in snapshot.get("tables", {}).items():
                if table_name in self.GLOBAL_TABLES:
                    part_rows = list(rows) if include_global else []
                elif table_name in self.USER_SCOPED_TABLES:
                    part_rows = [row for row in rows if int(row["user_id"]) in ids]
                else:
                    part_rows = list(rows) if include_global else []
                tables[table_name] = part_rows
                counts[table_name] = len(part_rows)
                total_rows += len(part_rows)
            return {"tables": tables, "counts": counts, "total_rows": total_rows}

        return build_part(first_ids, True), build_part(second_ids, False)


class BackupSendMixin:
    async def _send_backup_file(self, channel, *, compressed: bytes, filename: str, people: int, part_label: str | None = None):
        """Sends that message and the gzip file, because the channel should receive the file with the people count and the size."""
        title = f"  `{filename}`"
        if part_label:
            title = f"{title} ({part_label})"
        await channel.send(
            content=f"{title}\n: **{people}**\n: **{self._format_bytes(len(compressed))}**",
            file=discord.File(io.BytesIO(compressed), filename=filename),
        )

    async def _send_split_backup(self, channel, *, snapshot: dict, saved_at: str, stamp: str):
        """Sends the two halves, and stops if a half is still over the limit, because when one file is too big, the copy still has to arrive."""
        for index, part in enumerate(self._split_snapshot(snapshot), start=1):
            part_bytes = self._compress_snapshot(part, saved_at=saved_at, part=index, parts_total=2)
            if len(part_bytes) > DB_BACKUP_DISCORD_MAX_BYTES:
                await channel.send(f" **{index}/2**     ({self._format_bytes(len(part_bytes))}).  .")
                raise RuntimeError(f"backup part {index} exceeds Discord limit")
            await self._send_backup_file(
                channel,
                compressed=part_bytes,
                filename=f"backup_{stamp}_part{index}of2.json.gz",
                people=self._people_count(part),
                part_label=f" {index}/2",
            )

    async def _send_snapshot(self, channel, *, snapshot: dict, saved_at: str, stamp: str):
        """Sends the snapshot as one file, or splits it when Discord would reject the size, because the usual case is one file, and the large case is two."""
        compressed = self._compress_snapshot(snapshot, saved_at=saved_at)
        if len(compressed) <= DB_BACKUP_DISCORD_MAX_BYTES:
            try:
                await self._send_backup_file(channel, compressed=compressed, filename=f"backup_{stamp}.json.gz", people=self._people_count(snapshot))
                return
            except discord.HTTPException as error:
                if getattr(error, "status", None) != 413 and "Payload Too Large" not in str(error):
                    raise
        await channel.send(BACKUP_TOO_LARGE)
        await self._send_split_backup(channel, snapshot=snapshot, saved_at=saved_at, stamp=stamp)


class BackupSnapshotMixin:
    TABLES = (
        ("user_levels", "ORDER BY user_id"),
        ("bot_settings", "ORDER BY id"),
        ("user_profile_settings", "ORDER BY user_id, setting_key"),
        ("user_stats", "ORDER BY user_id"),
        ("user_words", "ORDER BY user_id, word"),
        ("user_inventory", "ORDER BY user_id, id"),
        ("youtube_seen_videos", "ORDER BY channel_id, video_id"),
        ("free_games_seen", "ORDER BY store_key, giveaway_id"),
        ("voice_channel_owners", "ORDER BY user_id"),
    )
    USER_SCOPED_TABLES = frozenset({
        "user_levels", "user_profile_settings", "user_stats", "user_words",
        "user_inventory", "voice_channel_owners",
    })
    GLOBAL_TABLES = frozenset({"bot_settings", "youtube_seen_videos", "free_games_seen"})

    async def _build_snapshot(self):
        """Reads every configured table and returns the rows and the counts, because the backup is a copy of the tables, taken at one moment."""
        db._ensure_pool()
        snapshot = {"tables": {}, "counts": {}, "total_rows": 0}
        async with db.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                for table_name, order_clause in self.TABLES:
                    await cur.execute(f"SELECT * FROM {table_name} {order_clause}")
                    rows_list = [dict(row) for row in await cur.fetchall()]
                    snapshot["tables"][table_name] = rows_list
                    snapshot["counts"][table_name] = len(rows_list)
                    snapshot["total_rows"] += len(rows_list)
        return snapshot


class DatabaseBackup(
    BackupCycleMixin,
    BackupSnapshotMixin,
    BackupFormattersMixin,
    BackupSendMixin,
    commands.Cog,
):
    def __init__(self, bot):
        """Stores the bot and starts the backup loop, because the backup timer starts when the cog loads."""
        self.bot = bot
        self.backup_loop.start()

    def cog_unload(self):
        """Cancels the backup loop, because a reload must stop the timer or two loops would send backups."""
        self.backup_loop.cancel()

    @commands.command(
        name="backuptime",
        aliases=command_aliases("backuptime", "bkt", "бекапвремя", exclude="backuptime"),
    )
    async def backuptime_command(self, ctx):
        """Replies with that wait, or says a backup has never been sent, because staff ask how long remains until the next automatic copy."""
        if not can_use_command(ctx.author, "backuptime"):
            await send_temp_message(ctx, ERROR_NOT_MODERATOR)
            return
        remaining = await self.seconds_until_next_backup()
        if remaining is None:
            await send_temp_message(ctx, BACKUP_NEVER_SENT)
            return
        await send_temp_message(ctx, BACKUP_TIME_UNTIL.format(duration=self._format_duration(remaining)))

    @commands.command(
        name="backupnow",
        aliases=command_aliases("backupnow", "bkn", "бекапсейчас", exclude="backupnow"),
    )
    async def backupnow_command(self, ctx):
        """Runs one cycle and reports sent, a missing channel, or a failure, because staff can send a copy without waiting for the interval."""
        if not can_use_command(ctx.author, "backupnow"):
            await send_temp_message(ctx, ERROR_NOT_MODERATOR)
            return
        result = await self._run_backup_cycle()
        if result == "sent":
            await send_temp_message(ctx, BACKUP_FORCE_SENT)
        elif result == "channel_missing":
            await send_temp_message(ctx, BACKUP_CHANNEL_MISSING)
        else:
            await send_temp_message(ctx, BACKUP_FORCE_FAILED)


async def setup(bot):
    """Adds the DatabaseBackup cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(DatabaseBackup(bot))
