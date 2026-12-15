# Implements !wordgc and !dbgc for that cleanup, because old word rows and stale stats grow forever unless a moderator can clean them.

from __future__ import annotations

from discord.ext import commands

from utils.commands_registry import can_use_command
from utils.keyboard_layout import command_aliases
from utils.messages import (
    DBGC_NEXT_RUN,
    DBGC_NO_GUILD,
    DBGC_NOT_MODERATOR,
    WORDGC_NEXT_RUN,
    WORDGC_NO_GUILD,
    WORDGC_NOT_MODERATOR,
)
from utils.settings import (
    USER_ORPHAN_GC_BATCH_DELAY_SECONDS,
    USER_ORPHAN_GC_BATCH_SIZE,
    USER_STATS_FLUSH_INTERVAL_MINUTES,
    USER_STATS_FLUSH_WORD_THRESHOLD,
    USER_WORDS_GC_MIN_COUNT,
)
from utils.temp_messages import send_temp_message
from utils.user_stats_service import user_stats_service


class ModeratorGcCommandsMixin:
    @commands.command(name='wordgc', aliases=command_aliases('wordgc', 'wgc', 'словочистка', exclude='wordgc'))
    async def wordgc_command(self, ctx):
        if not ctx.guild:
            await send_temp_message(ctx, WORDGC_NO_GUILD)
            return
        if not can_use_command(ctx.author, 'wordgc'):
            await send_temp_message(ctx, WORDGC_NOT_MODERATOR)
            return

        next_gc = self._next_gc_at
        remaining = user_stats_service.format_duration_until(next_gc)
        buffer_words = user_stats_service.get_pending_word_tokens()
        await send_temp_message(
            ctx,
            WORDGC_NEXT_RUN.format(
                remaining=remaining,
                min_count=USER_WORDS_GC_MIN_COUNT,
                buffer_words=buffer_words,
                flush_minutes=USER_STATS_FLUSH_INTERVAL_MINUTES,
                flush_threshold=USER_STATS_FLUSH_WORD_THRESHOLD,
            ),
        )

    @commands.command(name='dbgc', aliases=command_aliases('dbgc', 'dbg', 'чисткабазы', exclude='dbgc'))
    async def dbgc_command(self, ctx):
        if not ctx.guild:
            await send_temp_message(ctx, DBGC_NO_GUILD)
            return
        if not can_use_command(ctx.author, 'dbgc'):
            await send_temp_message(ctx, DBGC_NOT_MODERATOR)
            return

        next_gc = self._next_gc_at
        remaining = user_stats_service.format_duration_until(next_gc)
        await send_temp_message(
            ctx,
            DBGC_NEXT_RUN.format(
                remaining=remaining,
                batch_size=USER_ORPHAN_GC_BATCH_SIZE,
                batch_delay=USER_ORPHAN_GC_BATCH_DELAY_SECONDS,
            ),
        )
