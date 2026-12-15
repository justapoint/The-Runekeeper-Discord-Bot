# Performs those message operations, because editing, deleting, and resending panel messages hit Discord rate limits and need retries in one place.

"""Low-level panel sync operations."""

from __future__ import annotations
import asyncio
from pathlib import Path
from typing import Any, Literal
import discord
from utils.settings import DISCORD_MESSAGE_CONTENT_LIMIT, PANEL_HISTORY_SCAN_LIMIT, PANEL_INTERNAL_DELAY_SECONDS
from .spec import PanelMessageSpec
MessageStatus = Literal['ok', 'missing', 'unknown']


def _retry_after_seconds(exc: BaseException, attempt: int) -> float:
    retry = getattr(exc, 'retry_after', None)
    if retry is not None:
        try:
            return max(0.5, float(retry))
        except (TypeError, ValueError):
            pass
    return min(8.0, 0.5 * (2 ** attempt))


def _is_transient_http(exc: discord.HTTPException) -> bool:
    status = getattr(exc, 'status', None)
    return status == 429 or (isinstance(status, int) and status >= 500)


async def _fetch_message_with_retry(
    channel: discord.TextChannel,
    message_id: int,
    *,
    attempts: int = 4,
) -> discord.Message:
    last_exc: BaseException | None = None
    for attempt in range(attempts):
        try:
            return await channel.fetch_message(message_id)
        except discord.NotFound:
            raise
        except discord.Forbidden:
            raise
        except discord.HTTPException as exc:
            last_exc = exc
            if _is_transient_http(exc) and attempt + 1 < attempts:
                await asyncio.sleep(_retry_after_seconds(exc, attempt))
                continue
            raise
    assert last_exc is not None
    raise last_exc

def _spec_has_payload(spec: PanelMessageSpec) -> bool:
    if spec.content and spec.content.strip():
        return True
    if spec.embed is not None:
        return True
    if spec.file_path is not None and Path(spec.file_path).is_file():
        return True
    return bool(spec.view is not None and spec.view.children)


def _register_views(bot: discord.Client, specs: list[PanelMessageSpec]) -> None:
    for spec in specs:
        if spec.view is not None:
            bot.add_view(spec.view)

def _validate_specs(specs: list[PanelMessageSpec], label: str) -> None:
    """Raises before a wipe when the content is too long for Discord to accept."""
    for index, spec in enumerate(specs):
        if spec.content is not None and len(spec.content) > DISCORD_MESSAGE_CONTENT_LIMIT:
            raise ValueError(f'{label}:  #{index}   Discord ({len(spec.content)} > {DISCORD_MESSAGE_CONTENT_LIMIT})')

async def _messages_status(channel: discord.TextChannel, message_ids: list[int]) -> MessageStatus:
    """Returns ok when every message is there, missing when one is gone, and unknown on a 429 or a network error so the wipe waits."""
    if not message_ids:
        return 'missing'
    for mid in message_ids:
        try:
            await _fetch_message_with_retry(channel, mid)
        except discord.NotFound:
            return 'missing'
        except discord.Forbidden:
            return 'missing'
        except discord.HTTPException:
            return 'unknown'
    return 'ok'

async def _edit_text_parts_if_possible(channel: discord.TextChannel, message_ids: list[int], specs: list[PanelMessageSpec]) -> bool:
    """Edits text and embed messages in place. A message with a file needs a full refresh. Returns True when every edit worked."""
    if len(message_ids) != len(specs):
        return False
    if any((spec.file_path is not None for spec in specs)):
        return False
    delay = PANEL_INTERNAL_DELAY_SECONDS
    for mid, spec in zip(message_ids, specs):
        try:
            msg = await _fetch_message_with_retry(channel, mid)
        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
            return False
        kwargs: dict[str, Any] = {}
        if spec.content is not None and msg.content != spec.content:
            kwargs['content'] = spec.content
        if spec.embed is not None:
            current_embed = msg.embeds[0].to_dict() if msg.embeds else None
            if current_embed != spec.embed.to_dict():
                kwargs['embed'] = spec.embed
        if spec.view is not None:
            kwargs['view'] = spec.view
        if spec.allowed_mentions is not None and kwargs:
            kwargs['allowed_mentions'] = spec.allowed_mentions
        if not kwargs:
            if delay > 0:
                await asyncio.sleep(delay)
            continue
        edited = False
        for attempt in range(4):
            try:
                await msg.edit(**kwargs)
                edited = True
                break
            except discord.HTTPException as exc:
                if _is_transient_http(exc) and attempt < 3:
                    await asyncio.sleep(_retry_after_seconds(exc, attempt))
                    continue
                return False
            except discord.Forbidden:
                return False
        if not edited:
            return False
        if delay > 0:
            await asyncio.sleep(delay)
    return True

async def _delete_message_ids(channel: discord.TextChannel, message_ids: list[int], *, delay: float) -> int:
    deleted = 0
    for mid in message_ids:
        try:
            msg = await _fetch_message_with_retry(channel, mid, attempts=3)
            await msg.delete()
            deleted += 1
        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
            pass
        if delay > 0:
            await asyncio.sleep(delay)
    return deleted

async def _cleanup_bot_messages(bot: discord.Client, channel: discord.TextChannel, *, keep_ids: set[int] | None=None, limit: int=PANEL_HISTORY_SCAN_LIMIT, delay: float=PANEL_INTERNAL_DELAY_SECONDS) -> int:
    """Deletes the bot's messages in the channel except keep_ids, trying a bulk purge first and then one message at a time."""
    keep = keep_ids or set()

    def _should_delete(message: discord.Message) -> bool:
        return message.author == bot.user and message.id not in keep
    try:
        purged = await channel.purge(limit=limit, check=_should_delete, bulk=True)
        return len(purged)
    except (discord.Forbidden, discord.HTTPException):
        pass
    deleted = 0
    try:
        async for message in channel.history(limit=limit):
            if not _should_delete(message):
                continue
            try:
                await message.delete()
                deleted += 1
            except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                pass
            if delay > 0:
                await asyncio.sleep(delay)
    except (discord.Forbidden, discord.HTTPException):
        pass
    return deleted

async def _send_spec(channel: discord.TextChannel, spec: PanelMessageSpec) -> discord.Message:
    kwargs: dict[str, Any] = {}
    if spec.content is not None and spec.content.strip():
        kwargs['content'] = spec.content
    if spec.embed is not None:
        kwargs['embed'] = spec.embed
    if spec.view is not None:
        kwargs['view'] = spec.view
    if spec.allowed_mentions is not None:
        kwargs['allowed_mentions'] = spec.allowed_mentions
    if spec.file_path is not None:
        path = Path(spec.file_path)
        if path.is_file():
            kwargs['file'] = discord.File(path, filename=path.name)
    return await channel.send(**kwargs)
