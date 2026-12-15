# Sends a message and deletes it after a few seconds, because button replies and errors should vanish, or the channel fills with the bot talking to itself.

import asyncio

import discord

# Mentions of @everyone are off. Role mentions stay clickable.
DEFAULT_ALLOWED_MENTIONS = discord.AllowedMentions(everyone=False, users=True, roles=False)
_pending_deletes: set[asyncio.Task] = set()


async def _delete_message_after(message: discord.Message, delay: float):
    """Waits, then deletes the message, because a temporary reply has to leave after its delay."""
    if delay > 0:
        await asyncio.sleep(delay)
    try:
        await message.delete()
    except (discord.Forbidden, discord.HTTPException, discord.NotFound):
        pass


def _schedule_delete(message: discord.Message, delay: float) -> None:
    """Starts the delete task and keeps a reference so it is not dropped, because the delete should not block the command that just replied."""
    task = asyncio.create_task(_delete_message_after(message, delay))
    _pending_deletes.add(task)
    task.add_done_callback(_pending_deletes.discard)


async def send_temp_dm(user: discord.User | discord.Member, message: str, delay: int = 5) -> bool:
    """Sends that DM and returns False when DMs are closed, because a report confirmation goes to the member's DMs and then disappears."""
    try:
        dm = await user.send(message)
        if delay > 0:
            _schedule_delete(dm, float(delay))
        return True
    except (discord.Forbidden, discord.HTTPException):
        return False


async def send_temp_message(ctx_or_interaction, message: str, delay: int = 5, ephemeral: bool = True):
    """Sends the text and deletes it after the delay. An empty sentence is skipped, because errors and hints should vanish, on both prefix commands and slash commands."""
    if not (message or "").strip():
        if isinstance(ctx_or_interaction, discord.Interaction) and not ctx_or_interaction.response.is_done():
            try:
                await ctx_or_interaction.response.defer(ephemeral=ephemeral)
            except discord.HTTPException:
                pass
        return
    mention_kwargs = {'allowed_mentions': DEFAULT_ALLOWED_MENTIONS}
    if isinstance(ctx_or_interaction, discord.Interaction):
        if ctx_or_interaction.response.is_done():
            msg = await ctx_or_interaction.followup.send(
                message, ephemeral=ephemeral, **mention_kwargs,
            )
            if delay > 0 and msg is not None:
                _schedule_delete(msg, float(delay))
        else:
            await ctx_or_interaction.response.send_message(
                message, ephemeral=ephemeral, **mention_kwargs,
            )
            if delay > 0:
                async def _delete_original():
                    """Waits, then deletes that response, because a slash reply that was the original response is deleted through the interaction."""
                    await asyncio.sleep(delay)
                    try:
                        await ctx_or_interaction.delete_original_response()
                    except Exception:
                        pass

                task = asyncio.create_task(_delete_original())
                _pending_deletes.add(task)
                task.add_done_callback(_pending_deletes.discard)
    else:
        await ctx_or_interaction.send(message, delete_after=delay, **mention_kwargs)


async def send_deleting_message(
    ctx_or_interaction,
    content: str | None = None,
    *,
    embed: discord.Embed | None = None,
    embeds: list[discord.Embed] | None = None,
    view: discord.ui.View | None = None,
    file: discord.File | None = None,
    delay: int,
    ephemeral: bool = False,
    reply: bool = False,
) -> discord.Message | None:
    """Sends that payload and deletes it after the delay. An empty payload is skipped, because results can carry an embed, a view, or a file, and they still have to disappear."""
    if content is not None and not str(content).strip():
        content = None
    has_body = any((
        content,
        embed is not None,
        embeds,
        view is not None and getattr(view, "children", None),
        file is not None,
    ))
    if not has_body:
        if isinstance(ctx_or_interaction, discord.Interaction) and not ctx_or_interaction.response.is_done():
            try:
                await ctx_or_interaction.response.defer(ephemeral=ephemeral)
            except discord.HTTPException:
                pass
        return None
    kwargs: dict = {}
    if content is not None:
        kwargs['content'] = content
    if embeds is not None:
        kwargs['embeds'] = embeds
    elif embed is not None:
        kwargs['embed'] = embed
    if view is not None:
        kwargs['view'] = view
    if file is not None:
        kwargs['file'] = file
    kwargs['allowed_mentions'] = DEFAULT_ALLOWED_MENTIONS

    if isinstance(ctx_or_interaction, discord.Interaction):
        kwargs['ephemeral'] = ephemeral
        if ctx_or_interaction.response.is_done():
            msg = await ctx_or_interaction.followup.send(**kwargs, wait=True)
        else:
            await ctx_or_interaction.response.send_message(**kwargs)
            msg = await ctx_or_interaction.original_response()
        if delay > 0 and msg is not None:
            _schedule_delete(msg, float(delay))
        return msg

    kwargs['delete_after'] = delay if delay > 0 else None
    if reply and hasattr(ctx_or_interaction, 'reply'):
        return await ctx_or_interaction.reply(mention_author=False, **kwargs)
    return await ctx_or_interaction.send(**kwargs)


__all__ = [
    'DEFAULT_ALLOWED_MENTIONS',
    'send_temp_dm',
    'send_temp_message',
    'send_deleting_message',
]
