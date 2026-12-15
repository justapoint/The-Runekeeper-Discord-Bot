# Builds the buttons for rename, limit, privacy, and kick, because the text channel needs a persistent panel of room controls, separate from the moment a room is created.

from datetime import datetime

import discord

from ids import AUDIT_VOICE_ID, MODERATOR_ROLE_ID, OWNER_ID
from utils.messages import (
    VOICE_CHANNEL_ERROR_LIMIT_REQUIRES_VOICE,
    VOICE_CHANNEL_ERROR_NO_PERMISSIONS_CHANNEL,
    VOICE_CHANNEL_ERROR_ONLY_CREATOR,
    VOICE_CHANNEL_ERROR_ONLY_CREATOR_RENAME,
    VOICE_CHANNEL_ERROR_RENAME_REQUIRES_VOICE,
    VOICE_CHANNEL_ERROR_SETTINGS_UPDATE,
    VOICE_CHANNEL_ERROR_UNKICK_FAILED,
    VOICE_CHANNEL_PRIVATE_SUCCESS,
    VOICE_CHANNEL_UNPRIVATE_SUCCESS,
)
from utils.temp_messages import send_temp_message

from .access_selects import AccessControlView
from .modals import LimitModal, RenameModal
from .runtime import _send_voice_audit, is_privileged, user_can_manage_channel


class MainChannelView(discord.ui.View):
    def __init__(self, bot):
        super().__init__(timeout=None)
        self.bot = bot

    def get_user_channel(self, user):
        if not isinstance(user, discord.Member) or not user.voice or not user.voice.channel:
            return None
        return user.voice.channel

    @staticmethod
    async def set_channel_private(channel: discord.VoiceChannel):
        everyone_role = channel.guild.default_role
        await channel.set_permissions(everyone_role, connect=False)
        if MODERATOR_ROLE_ID:
            mod_role = channel.guild.get_role(MODERATOR_ROLE_ID)
            if mod_role:
                await channel.set_permissions(mod_role, connect=True)
        if OWNER_ID:
            owner_member = channel.guild.get_member(OWNER_ID)
            if owner_member:
                await channel.set_permissions(owner_member, connect=True)

    @discord.ui.button(emoji='👥', style=discord.ButtonStyle.blurple, custom_id='set_limit')
    async def set_limit(self, interaction: discord.Interaction, button: discord.ui.Button):
        user = interaction.user
        channel = self.get_user_channel(user)
        if not channel:
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_LIMIT_REQUIRES_VOICE)
            return
        if not isinstance(user, discord.Member) or not user_can_manage_channel(self.bot, user, channel):
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_ONLY_CREATOR)
            return
        await interaction.response.send_modal(LimitModal(self.bot, channel))

    @discord.ui.button(emoji='✏️', style=discord.ButtonStyle.blurple, custom_id='rename_channel')
    async def rename_channel(self, interaction: discord.Interaction, button: discord.ui.Button):
        user = interaction.user
        channel = self.get_user_channel(user)
        if not channel:
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_RENAME_REQUIRES_VOICE)
            return
        if not isinstance(user, discord.Member) or not user_can_manage_channel(self.bot, user, channel):
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_ONLY_CREATOR_RENAME)
            return
        await interaction.response.send_modal(RenameModal(self.bot, channel))

    @discord.ui.button(emoji='🔒', style=discord.ButtonStyle.blurple, custom_id='private_channel')
    async def private_channel(self, interaction: discord.Interaction, button: discord.ui.Button):
        user = interaction.user
        channel = self.get_user_channel(user)
        if not channel:
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_LIMIT_REQUIRES_VOICE)
            return
        if not isinstance(user, discord.Member) or not user_can_manage_channel(self.bot, user, channel):
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_ONLY_CREATOR)
            return
        if AUDIT_VOICE_ID:
            everyone_role = channel.guild.default_role
            is_private_now = channel.overwrites_for(everyone_role).connect is False
            change_text = "" if is_private_now else ""
            embed = discord.Embed(title="", color=discord.Color.blue(), timestamp=datetime.utcnow())
            embed.add_field(name="", value=f'{channel.name} ({channel.id})', inline=False)
            embed.add_field(name="", value=change_text, inline=False)
            _send_voice_audit(self.bot, embed)
        try:
            everyone_role = channel.guild.default_role
            is_private = channel.overwrites_for(everyone_role).connect is False
            if not is_private:
                await self.set_channel_private(channel)
                await send_temp_message(interaction, VOICE_CHANNEL_PRIVATE_SUCCESS)
            else:
                await channel.set_permissions(everyone_role, overwrite=None)
                if MODERATOR_ROLE_ID:
                    mod_role = channel.guild.get_role(MODERATOR_ROLE_ID)
                    if mod_role:
                        await channel.set_permissions(mod_role, overwrite=None)
                if OWNER_ID:
                    owner_member = channel.guild.get_member(OWNER_ID)
                    if owner_member:
                        await channel.set_permissions(owner_member, overwrite=None)
                await send_temp_message(interaction, VOICE_CHANNEL_UNPRIVATE_SUCCESS)
        except discord.Forbidden:
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_NO_PERMISSIONS_CHANNEL)
        except discord.HTTPException as e:
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_SETTINGS_UPDATE.format(error=e))

    @discord.ui.button(emoji='⚙️', style=discord.ButtonStyle.blurple, custom_id='manage_voice_access')
    async def manage_voice_access(self, interaction: discord.Interaction, button: discord.ui.Button):
        user = interaction.user
        channel = self.get_user_channel(user)
        if not channel:
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_LIMIT_REQUIRES_VOICE)
            return
        if not isinstance(user, discord.Member) or not user_can_manage_channel(self.bot, user, channel):
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_ONLY_CREATOR)
            return
        kick_candidates = [m for m in channel.members if isinstance(m, discord.Member) and not m.bot and m.id != user.id and not is_privileged(m)]
        cog = self.bot.get_cog('VoiceChannels')
        if not cog:
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_UNKICK_FAILED)
            return
        banned_ids = sorted(cog.channel_banned_users.get(channel.id, set()))
        view = AccessControlView(self.bot, user, channel, kick_candidates, banned_ids)
        await interaction.response.send_message("", view=view, ephemeral=True)
