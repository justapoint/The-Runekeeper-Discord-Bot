# Resolves the message the member replied to, because a report command often answers another message, and finding that message differs for prefix and slash commands.

"""Resolves the Discord message a member replied to."""

from __future__ import annotations

import discord


async def resolve_replied_message(message: discord.Message) -> discord.Message | None:
    """Returns that message from the reference, fetching it when Discord left it unresolved, because report commands act on the message a member replied to."""
    reference = message.reference
    if reference is None:
        return None
    resolved = reference.resolved
    if isinstance(resolved, discord.Message):
        return resolved
    message_id = reference.message_id
    channel = message.channel
    if message_id is None or not hasattr(channel, 'fetch_message'):
        return None
    try:
        return await channel.fetch_message(message_id)
    except (discord.NotFound, discord.Forbidden, discord.HTTPException):
        return None
