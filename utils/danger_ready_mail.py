# Sends that notice once the coin balance is high enough, because members should hear in the level channel when they can afford the next danger level.

"""Posts in the level channel once wealth covers the next level-up."""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING

import aiomysql
import discord

from ids import CHANNEL_LEVEL_UP_ID
from utils.danger_level import danger_levelup_cost, to_roman
from utils.messages import LEVELUP_READY_MAIL

if TYPE_CHECKING:
    from discord.ext import commands

_bot: commands.Bot | None = None
_pending: set[int] = set()
_dirty: set[int] = set()
_lock = asyncio.Lock()
_DEBOUNCE_SECONDS = 0.15


def bind_danger_ready_bot(bot: commands.Bot) -> None:
    global _bot
    _bot = bot


def schedule_danger_ready_check(user_id: int) -> None:
    """Queues a background check after coins or items grow."""
    uid = int(user_id)
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return
    loop.create_task(_run_check_safe(uid))


async def _run_check_safe(user_id: int) -> None:
    """Waits out a burst of gains, then counts wealth once. Another schedule during the run marks the user dirty and runs again."""
    async with _lock:
        _dirty.add(user_id)
        if user_id in _pending:
            return
        _pending.add(user_id)

    try:
        while True:
            async with _lock:
                _dirty.discard(user_id)
            await asyncio.sleep(_DEBOUNCE_SECONDS)
            async with _lock:
                if user_id in _dirty:
                    # Wealth changed during the wait, so the loop waits again.
                    continue
            try:
                await maybe_notify_danger_ready(user_id)
            except Exception:
                pass
            async with _lock:
                if user_id not in _dirty:
                    _pending.discard(user_id)
                    return
    except Exception:
        async with _lock:
            _pending.discard(user_id)
            _dirty.discard(user_id)
        raise


async def maybe_notify_danger_ready(user_id: int) -> bool:
    """Writes to the level channel and marks the notice when total wealth covers the next tier and that notice has not been sent yet."""
    from utils.database import db

    if not CHANNEL_LEVEL_UP_ID or _bot is None:
        return False

    try:
        wealth = await db.get_user_total_wealth(user_id)
    except aiomysql.Error as exc:
        return False

    current = int(wealth['danger_level'])
    target = current + 1
    cost = danger_levelup_cost(target)
    if int(wealth['total_wealth']) < cost:
        return False

    try:
        claimed = await db.claim_danger_ready_notify(user_id, target)
    except aiomysql.Error as exc:
        return False
    if not claimed:
        return False

    channel = _bot.get_channel(int(CHANNEL_LEVEL_UP_ID))
    if channel is None:
        try:
            channel = await _bot.fetch_channel(int(CHANNEL_LEVEL_UP_ID))
        except discord.HTTPException as exc:
            return False
    if not isinstance(channel, discord.TextChannel):
        return False

    text = LEVELUP_READY_MAIL.format(
        user=f'<@{user_id}>',
        next_roman=to_roman(target),
        cost=cost,
    )
    try:
        await channel.send(text)
        return True
    except discord.HTTPException as exc:
        return False
