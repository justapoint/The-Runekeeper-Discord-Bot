# This is the cog. Commands and the profile embed sit in the files beside it, because profile data is collected on a timer and shown on command, so the cog ties those pieces together.

import asyncio
import calendar
from datetime import datetime, timezone

from discord import app_commands
from discord.ext import commands, tasks

from utils.settings import USER_STATS_FLUSH_INTERVAL_MINUTES
from utils.user_stats_service import user_stats_service


def _plural_ru(n: int, one: str, few: str, many: str) -> str:
    n_abs = abs(n) % 100
    n1 = n_abs % 10
    if 11 <= n_abs <= 14:
        return many
    if n1 == 1:
        return one
    if 2 <= n1 <= 4:
        return few
    return many


def _format_membership_duration(joined_at: datetime) -> str:
    now = datetime.now(timezone.utc)
    if joined_at.tzinfo is None:
        joined_at = joined_at.replace(tzinfo=timezone.utc)

    years = now.year - joined_at.year
    months = now.month - joined_at.month
    days = now.day - joined_at.day

    if days < 0:
        months -= 1
        prev_month = 12 if now.month == 1 else now.month - 1
        prev_year = now.year - 1 if now.month == 1 else now.year
        days += calendar.monthrange(prev_year, prev_month)[1]
    if months < 0:
        years -= 1
        months += 12

    weeks, days = divmod(max(0, days), 7)

    parts = []
    if years:
        year_word = _plural_ru(years, 'год', 'года', 'лет')
        parts.append(f'{years} {year_word}')
    if months:
        month_word = _plural_ru(months, 'месяц', 'месяца', 'месяцев')
        parts.append(f'{months} {month_word}')
    if weeks:
        week_word = _plural_ru(weeks, 'неделя', 'недели', 'недель')
        parts.append(f'{weeks} {week_word}')
    if days or not parts:
        day_word = _plural_ru(days, 'день', 'дня', 'дней')
        parts.append(f'{days} {day_word}')
    return ' '.join(parts)


def format_coins_thousands(amount: int) -> str:
    """Turns 50000 into 50 with a thousands mark. A value under one thousand stays as written."""
    value = max(0, int(amount))
    if value >= 1000:
        return f'{value // 1000}к'
    return str(value)


class FlushGcMixin:
    @tasks.loop(minutes=USER_STATS_FLUSH_INTERVAL_MINUTES)
    async def flush_loop(self):
        await self._run_flush_cycle()

    @flush_loop.before_loop
    async def _before_flush_loop(self):
        await self.bot.wait_until_ready()
        await asyncio.sleep(60)

    @tasks.loop(minutes=1)
    async def garbage_collect_loop(self):
        now = datetime.now(timezone.utc)
        if now < self._next_gc_at:
            return
        try:
            deleted = await user_stats_service.run_garbage_collection()
            print(f'[USER STATS] Word garbage collection done. Removed rows: {deleted}')
            present_ids = {
                member.id
                for guild in self.bot.guilds
                for member in guild.members
            }
            orphan_result = await user_stats_service.run_orphan_user_cleanup(present_ids)
            print(
                '[USER STATS] Orphan user cleanup done. '
                f'Found: {orphan_result["found"]}, '
                f'deleted users: {orphan_result["deleted_users"]}, '
                f'deleted levels: {orphan_result["deleted_levels"]}'
            )
        except Exception:
            pass
        finally:
            self._next_gc_at = user_stats_service.next_gc_at(now)

    @garbage_collect_loop.before_loop
    async def _before_gc_loop(self):
        await self.bot.wait_until_ready()

    async def _run_flush_cycle(self):
        if not user_stats_service.has_pending_data():
            return
        await user_stats_service.flush()


from .cmd_mod_gc import ModeratorGcCommandsMixin
from .cmd_stats import StatsCommandsMixin


class UserStats(
    FlushGcMixin,
    StatsCommandsMixin,
    ModeratorGcCommandsMixin,
    commands.Cog,
):
    def __init__(self, bot):
        self.bot = bot
        self._next_gc_at = user_stats_service.next_gc_at()
        self.flush_loop.start()
        self.garbage_collect_loop.start()
        # Slash names that all open the same profile card. Write each description="".
        # Keep the names unless you want people to type a different word.
        self.bot.tree.add_command(app_commands.Command(
            name='profile',
            description="",
            callback=self._stats_slash,
        ))
        self.bot.tree.add_command(app_commands.Command(
            name='stats',
            description="",
            callback=self._stats_slash,
        ))
        self.bot.tree.add_command(app_commands.Command(
            name='rank',
            description="",
            callback=self._stats_slash,
        ))
        self.bot.tree.add_command(app_commands.Command(
            name='ранг',
            description="",
            callback=self._stats_slash,
        ))
        self.bot.tree.add_command(app_commands.Command(
            name='уровень',
            description="",
            callback=self._stats_slash,
        ))

    def cog_unload(self):
        self.flush_loop.cancel()
        self.garbage_collect_loop.cancel()
        asyncio.create_task(user_stats_service.flush())


async def setup(bot):
    await bot.add_cog(UserStats(bot))
