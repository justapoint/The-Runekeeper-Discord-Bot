# Implements those utility commands for the commands cog, because ping, clear, suggestions, and appeals are everyday tools and should stay out of the owner files.

"""Utilities: ping, clear, suggestion, and appeal."""

from __future__ import annotations

from typing import Literal

import discord
from discord.ext import commands

from ids import CHANNEL_RECOMMENDATIONS_ID
from utils.commands_registry import can_use_command
from utils.database import db
from utils.keyboard_layout import command_aliases
from utils.messages import (
    APPEAL_SAVED,
    APPEAL_USAGE,
    CLEAR_ERROR_LIMIT,
    CLEAR_ERROR_NO_MESSAGES,
    CLEAR_SUCCESS,
    ERROR_NOT_MODERATOR,
    MODERATION_REPORT_DM_DISABLED,
    PING_QUALITY_ACCEPTABLE,
    PING_QUALITY_EXCELLENT,
    PING_QUALITY_NORMAL,
    PING_RESPONSE,
    SUGGESTION_CONTEXT_MENU_NAME,
    SUGGESTION_EMBED_FIELD_ATTACHMENTS,
    SUGGESTION_EMBED_FIELD_AUTHOR,
    SUGGESTION_EMBED_FIELD_COMMENT,
    SUGGESTION_EMBED_FIELD_LINK,
    SUGGESTION_EMBED_FIELD_SOURCE_AUTHOR,
    SUGGESTION_EMBED_FIELD_TEXT,
    SUGGESTION_EMBED_TITLE,
    SUGGESTION_ERROR_CHANNEL_NOT_CONFIGURED,
    SUGGESTION_ERROR_EMPTY,
    SUGGESTION_SUCCESS,
)
from utils.profile_settings import (
    USER_SETTING_APPEAL_GENDER,
    get_appeal_gender_label,
    normalize_appeal_gender,
)
from utils.reply_message import resolve_replied_message
from utils.settings import PING_MS_EXCELLENT_MAX, PING_MS_NORMAL_MAX
from utils.temp_messages import send_temp_dm, send_temp_message


class UtilityCmdsMixin:
    """Shared member and moderator utilities."""

    @commands.command(name='ping', aliases=command_aliases('ping', 'png', 'пинг', exclude='ping'))
    async def ping_command(self, ctx):
        """Replies with the gateway latency and a quality word, because members check whether the bot is responding."""
        if not can_use_command(ctx.author, 'ping'):
            await send_temp_message(ctx, ERROR_NOT_MODERATOR)
            return
        latency = round(self.bot.latency * 1000)
        if latency <= PING_MS_EXCELLENT_MAX:
            quality = PING_QUALITY_EXCELLENT
        elif latency <= PING_MS_NORMAL_MAX:
            quality = PING_QUALITY_NORMAL
        else:
            quality = PING_QUALITY_ACCEPTABLE
        await send_temp_message(ctx, PING_RESPONSE.format(latency=latency, quality=quality))

    @commands.command(name='clear', aliases=command_aliases('clear', 'clr', 'очистить', exclude='clear'))
    async def clear_command(self, ctx, amount: int = 10):
        """Deletes up to the requested count and reports how many went, because moderators wipe recent messages in the channel they are in."""
        if not can_use_command(ctx.author, 'clear'):
            await send_temp_message(ctx, ERROR_NOT_MODERATOR)
            return

        if amount < 1 or amount > 100:
            await send_temp_message(ctx, CLEAR_ERROR_LIMIT)
            return

        try:
            deleted = await ctx.channel.purge(limit=amount + 1)
            count = len(deleted) - 1
            await send_temp_message(ctx, CLEAR_SUCCESS.format(count=count), delay=3)
        except discord.Forbidden:
            await send_temp_message(ctx, CLEAR_ERROR_NO_MESSAGES)
        except discord.HTTPException as e:
            from utils.messages import ERROR_GENERAL
            await send_temp_message(ctx, ERROR_GENERAL.format(error=e))

    @commands.command(name='suggestion', aliases=command_aliases('suggestion', 'sug', 'предложение', exclude='suggestion'))
    async def suggestion_command(self, ctx, *, text: str = None):
        """Submits that text and tells the author what happened, because a suggestion can be typed or taken from the message being replied to."""
        if not can_use_command(ctx.author, 'suggestion'):
            await send_temp_message(ctx, ERROR_NOT_MODERATOR)
            return
        source = await resolve_replied_message(ctx.message)
        comment = (text or '').strip() or None
        ok = await self._submit_suggestion(
            user=ctx.author,
            created_at=ctx.message.created_at,
            text=comment if source is None else None,
            comment=comment if source is not None else None,
            source_message=source,
        )
        if ok is None:
            await send_temp_message(ctx, SUGGESTION_ERROR_EMPTY)
            return
        if not ok:
            await send_temp_message(ctx, SUGGESTION_ERROR_CHANNEL_NOT_CONFIGURED)
            return
        sent = await send_temp_dm(ctx.author, SUGGESTION_SUCCESS, delay=5)
        if not sent:
            await send_temp_message(ctx, MODERATION_REPORT_DM_DISABLED, delay=5)

    async def _suggestion_slash(self, interaction: discord.Interaction, текст: str):
        """Submits the slash text and answers ephemerally, because suggestions are also a slash command."""
        if not can_use_command(interaction.user, 'suggestion'):
            await interaction.response.send_message(ERROR_NOT_MODERATOR, ephemeral=True)
            return
        ok = await self._submit_suggestion(
            user=interaction.user,
            created_at=discord.utils.utcnow(),
            text=(текст or '').strip() or None,
        )
        if ok is None:
            await interaction.response.send_message(SUGGESTION_ERROR_EMPTY, ephemeral=True)
            return
        if not ok:
            await interaction.response.send_message(
                SUGGESTION_ERROR_CHANNEL_NOT_CONFIGURED, ephemeral=True,
            )
            return
        await interaction.response.send_message(SUGGESTION_SUCCESS, ephemeral=True)

    async def _suggestion_context(self, interaction: discord.Interaction, message: discord.Message):
        """Submits that message and answers ephemerally, because a message can be sent to suggestions from the context menu."""
        if not can_use_command(interaction.user, 'suggestion'):
            await interaction.response.send_message(ERROR_NOT_MODERATOR, ephemeral=True)
            return
        ok = await self._submit_suggestion(
            user=interaction.user,
            created_at=discord.utils.utcnow(),
            source_message=message,
        )
        if ok is None:
            await interaction.response.send_message(SUGGESTION_ERROR_EMPTY, ephemeral=True)
            return
        if not ok:
            await interaction.response.send_message(
                SUGGESTION_ERROR_CHANNEL_NOT_CONFIGURED, ephemeral=True,
            )
            return
        await interaction.response.send_message(SUGGESTION_SUCCESS, ephemeral=True)

    async def _submit_suggestion(
        self,
        *,
        user: discord.abc.User,
        created_at,
        text: str | None = None,
        comment: str | None = None,
        source_message: discord.Message | None = None,
    ) -> bool | None:
        """Sends the text and any attachments there, and returns whether the channel was set, because prefix, slash, and the context menu all post to the same suggestions channel."""
        source_text = ''
        if source_message is not None and source_message.content:
            source_text = source_message.content.strip()
        body = (text or '').strip() or source_text
        has_files = bool(source_message and source_message.attachments)
        if not body and not has_files:
            return None
        if not CHANNEL_RECOMMENDATIONS_ID:
            return False
        channel = self.bot.get_channel(CHANNEL_RECOMMENDATIONS_ID)
        if not channel or not isinstance(channel, discord.TextChannel):
            return False
        embed = discord.Embed(
            title=SUGGESTION_EMBED_TITLE,
            color=discord.Color.green(),
            timestamp=created_at,
        )
        embed.add_field(
            name=SUGGESTION_EMBED_FIELD_AUTHOR,
            value=f'{user.mention} ({user.display_name})',
            inline=True,
        )
        if source_message is not None:
            embed.add_field(
                name=SUGGESTION_EMBED_FIELD_SOURCE_AUTHOR,
                value=(
                    f'{source_message.author.mention} '
                    f'({source_message.author.display_name})'
                ),
                inline=True,
            )
        if body:
            embed.add_field(
                name=SUGGESTION_EMBED_FIELD_TEXT,
                value=body[:1024],
                inline=False,
            )
        if comment and source_message is not None and comment != body:
            embed.add_field(
                name=SUGGESTION_EMBED_FIELD_COMMENT,
                value=comment[:1024],
                inline=False,
            )
        if source_message is not None:
            embed.add_field(
                name=SUGGESTION_EMBED_FIELD_LINK,
                value=f'[  ]({source_message.jump_url})',
                inline=False,
            )
            if source_message.attachments:
                embed.add_field(
                    name=SUGGESTION_EMBED_FIELD_ATTACHMENTS,
                    value=str(len(source_message.attachments)),
                    inline=False,
                )
                first = source_message.attachments[0]
                if first.content_type and first.content_type.startswith('image/'):
                    embed.set_image(url=first.proxy_url or first.url)
        try:
            await channel.send(embed=embed)
        except discord.HTTPException:
            return False
        if source_message is not None and source_message.attachments:
            start = 1 if embed.image else 0
            for attachment in source_message.attachments[start:]:
                try:
                    await channel.send(file=await attachment.to_file())
                except discord.HTTPException:
                    pass
        return True

    async def _save_appeal(self, target, user: discord.abc.User, value: str):
        """Stores male, female, or unknown and confirms the word that will be used, because the address word is a saved setting used by level-up text and the profile."""
        normalized_value = normalize_appeal_gender(value.strip().lower())
        await db.set_user_setting(user.id, USER_SETTING_APPEAL_GENDER, normalized_value)
        await send_temp_message(target, APPEAL_SAVED.format(value=get_appeal_gender_label(normalized_value)))

    @commands.command(name='appeal', aliases=command_aliases('appeal', 'apl', 'местоимение', exclude='appeal'))
    async def appeal_command(self, ctx, value: str = None):
        """Reads the prefix argument and saves that gender setting, because a member chooses how the bot addresses them."""
        if not can_use_command(ctx.author, 'appeal'):
            await send_temp_message(ctx, ERROR_NOT_MODERATOR)
            return
        if not value:
            await send_temp_message(ctx, APPEAL_USAGE)
            return
        await self._save_appeal(ctx, ctx.author, value)

    async def _appeal_slash(
        self,
        interaction: discord.Interaction,
        значение: Literal['male', 'female', 'unknown'],
    ):
        """Saves the chosen gender for the slash user, because the same choice is a slash command with a fixed list of values."""
        if not can_use_command(interaction.user, 'appeal'):
            await interaction.response.send_message(ERROR_NOT_MODERATOR, ephemeral=True)
            return
        await self._save_appeal(interaction, interaction.user, значение)
