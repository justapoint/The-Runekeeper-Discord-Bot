# Stores that state and runs one refresh, because several panels refresh at startup, and their message ids have to be saved for the next boot.

from __future__ import annotations

import asyncio

import discord

from typing import Any

from utils.database import db
from utils.settings import PANEL_HISTORY_SCAN_LIMIT, PANEL_INTERNAL_DELAY_SECONDS

from .ops import (
    _cleanup_bot_messages,
    _delete_message_ids,
    _register_views,
    _send_spec,
    _validate_specs,
)
from .spec import PanelMessageSpec, content_hash


class PanelStore:
    """Reads and writes panel state through the database."""

    async def get(self, panel_key: str) -> dict[str, Any] | None:
        return await db.get_channel_panel(panel_key)

    async def set(
        self,
        panel_key: str,
        *,
        channel_id: int,
        content_hash: str,
        message_ids: list[int],
    ) -> None:
        await db.set_channel_panel(
            panel_key,
            channel_id=channel_id,
            content_hash=content_hash,
            message_ids=message_ids,
        )

    async def clear(self, panel_key: str) -> None:
        await db.delete_channel_panel(panel_key)


panel_store = PanelStore()


async def _persist_panel_state(
    panel_key: str,
    *,
    channel_id: int,
    digest: str,
    message_ids: list[int],
    label: str,
) -> None:
    try:
        await panel_store.set(
            panel_key,
            channel_id=channel_id,
            content_hash=digest,
            message_ids=message_ids,
        )
    except Exception as e:
        print(f'{label}:       : {e}')
        raise


async def _refresh_panel(
    bot: discord.Client,
    panel_key: str,
    channel: discord.TextChannel,
    specs: list[PanelMessageSpec],
    *,
    old_message_ids: list[int],
    label: str,
) -> None:
    """Sends the new messages before deleting the old ones, so a failed send leaves the old panel in the channel."""
    delay = PANEL_INTERNAL_DELAY_SECONDS
    _validate_specs(specs, label)
    digest = content_hash(specs)

    new_ids: list[int] = []
    try:
        for spec in specs:
            msg = await _send_spec(channel, spec)
            new_ids.append(msg.id)
            if delay > 0:
                await asyncio.sleep(delay)
    except Exception as e:
        # Rolls back new messages that already went out. The old messages stay.
        if new_ids:
            await _delete_message_ids(channel, new_ids, delay=delay)
        raise

    # Writes the database at once, so a later cleanup failure still leaves the next restart with the new ids.
    await _persist_panel_state(
        panel_key,
        channel_id=channel.id,
        digest=digest,
        message_ids=new_ids,
        label=label,
    )
    _register_views(bot, specs)

    stale = [mid for mid in old_message_ids if mid not in new_ids]
    if stale:
        await _delete_message_ids(channel, stale, delay=delay)
    await _cleanup_bot_messages(
        bot,
        channel,
        keep_ids=set(new_ids),
        limit=PANEL_HISTORY_SCAN_LIMIT,
        delay=delay,
    )

    print(f'{label}:   ({len(new_ids)} .)')
