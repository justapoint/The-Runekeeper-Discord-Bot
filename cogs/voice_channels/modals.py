# Defines those two modals, because a new room name and a new user limit are typed text, so Discord needs modals for them.

from datetime import datetime

import discord

from ids import AUDIT_VOICE_ID
from utils.messages import (
    VOICE_CHANNEL_ERROR_LIMIT_INVALID,
    VOICE_CHANNEL_ERROR_LIMIT_NOT_NUMBER,
    VOICE_CHANNEL_ERROR_NAME_EMPTY,
    VOICE_CHANNEL_ERROR_NAME_FORBIDDEN,
    VOICE_CHANNEL_ERROR_NAME_RENAME,
    VOICE_CHANNEL_ERROR_NO_PERMISSIONS_CHANNEL,
    VOICE_CHANNEL_ERROR_ONLY_CREATOR,
    VOICE_CHANNEL_ERROR_ONLY_CREATOR_RENAME,
    VOICE_CHANNEL_MODAL_LIMIT_LABEL,
    VOICE_CHANNEL_MODAL_LIMIT_PLACEHOLDER,
    VOICE_CHANNEL_MODAL_LIMIT_TITLE,
    VOICE_CHANNEL_MODAL_RENAME_LABEL,
    VOICE_CHANNEL_MODAL_RENAME_PLACEHOLDER,
    VOICE_CHANNEL_MODAL_RENAME_TITLE,
)
from utils.temp_messages import send_temp_message
from utils.voice_name_filter import has_forbidden_fragment

from .runtime import _send_voice_audit, matches_room_prefix, user_can_manage_channel


class LimitModal(discord.ui.Modal):
    limit_input = discord.ui.TextInput(
        label=VOICE_CHANNEL_MODAL_LIMIT_LABEL,
        placeholder=VOICE_CHANNEL_MODAL_LIMIT_PLACEHOLDER,
        required=True,
        max_length=2,
    )

    def __init__(self, bot, channel):
        super().__init__(title=VOICE_CHANNEL_MODAL_LIMIT_TITLE)
        self.bot = bot
        self.channel = channel

    async def on_submit(self, interaction: discord.Interaction):
        if not isinstance(interaction.user, discord.Member) or not user_can_manage_channel(self.bot, interaction.user, self.channel):
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_ONLY_CREATOR)
            return
        try:
            limit = int(self.limit_input.value)
            if limit < 0 or limit > 99:
                await send_temp_message(interaction, VOICE_CHANNEL_ERROR_LIMIT_INVALID)
                return

            old_limit = self.channel.user_limit
            new_limit = limit if limit > 0 else None
            await self.channel.edit(user_limit=new_limit)

            if old_limit != new_limit and matches_room_prefix(self.channel.name) and AUDIT_VOICE_ID:
                embed = discord.Embed(
                    title="",
                    color=discord.Color.blue(),
                    timestamp=datetime.utcnow(),
                )
                embed.add_field(name="", value=f'{self.channel.name} ({self.channel.id})', inline=False)
                old_s = old_limit or ""
                new_s = new_limit or ""
                embed.add_field(name="", value=f'** :** {old_s} → {new_s}', inline=False)
                _send_voice_audit(self.bot, embed)

            await interaction.response.defer(ephemeral=True)
        except ValueError:
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_LIMIT_NOT_NUMBER)
        except discord.Forbidden:
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_NO_PERMISSIONS_CHANNEL)


class RenameModal(discord.ui.Modal):
    name_input = discord.ui.TextInput(
        label=VOICE_CHANNEL_MODAL_RENAME_LABEL,
        placeholder=VOICE_CHANNEL_MODAL_RENAME_PLACEHOLDER,
        required=True,
        max_length=100,
    )

    def __init__(self, bot, channel):
        super().__init__(title=VOICE_CHANNEL_MODAL_RENAME_TITLE)
        self.bot = bot
        self.channel = channel

    async def on_submit(self, interaction: discord.Interaction):
        if not isinstance(interaction.user, discord.Member) or not user_can_manage_channel(self.bot, interaction.user, self.channel):
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_ONLY_CREATOR_RENAME)
            return
        try:
            new_name = self.name_input.value.strip()
            if not new_name:
                await send_temp_message(interaction, VOICE_CHANNEL_ERROR_NAME_EMPTY)
                return
            has_forbidden, _ = has_forbidden_fragment(new_name)
            if has_forbidden:
                await send_temp_message(interaction, VOICE_CHANNEL_ERROR_NAME_FORBIDDEN)
                return

            old_name = self.channel.name
            await self.channel.edit(name=new_name)

            if old_name != new_name and matches_room_prefix(old_name) and AUDIT_VOICE_ID:
                embed = discord.Embed(
                    title="",
                    color=discord.Color.blue(),
                    timestamp=datetime.utcnow(),
                )
                embed.add_field(name="", value=f'{new_name} ({self.channel.id})', inline=False)
                embed.add_field(name="", value=f'**:** {old_name} → {new_name}', inline=False)
                _send_voice_audit(self.bot, embed)

            await interaction.response.defer(ephemeral=True)
        except discord.HTTPException as e:
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_NAME_RENAME.format(error=e))
        except discord.Forbidden:
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_NO_PERMISSIONS_CHANNEL)
