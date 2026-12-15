# Builds the kick and unban selects for the room owner, because kicking someone from a room means picking a member from a menu, which is its own view.

import discord

from utils.messages import (
    VOICE_CHANNEL_ERROR_KICK_FAILED,
    VOICE_CHANNEL_ERROR_KICK_INVALID_USER,
    VOICE_CHANNEL_ERROR_KICK_PROTECTED_USER,
    VOICE_CHANNEL_ERROR_KICK_USER_NOT_IN_CHANNEL,
    VOICE_CHANNEL_ERROR_ONLY_CREATOR,
    VOICE_CHANNEL_ERROR_UNKICK_FAILED,
    VOICE_CHANNEL_ERROR_UNKICK_PROTECTED_USER,
    VOICE_CHANNEL_KICK_SUCCESS,
    VOICE_CHANNEL_UNKICK_SUCCESS,
)
from utils.temp_messages import send_temp_message

from .runtime import is_privileged


class KickMemberSelect(discord.ui.Select):
    def __init__(self, bot, owner: discord.Member, channel: discord.VoiceChannel, candidates: list[discord.Member]):
        self.bot = bot
        self.owner = owner
        self.channel = channel
        options = [discord.SelectOption(label=member.display_name[:100], value=str(member.id)) for member in candidates]
        super().__init__(placeholder="", min_values=1, max_values=1, options=options[:25])

    async def callback(self, interaction: discord.Interaction):
        if not isinstance(interaction.user, discord.Member) or interaction.user.id != self.owner.id:
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_ONLY_CREATOR)
            return
        target_member = self.channel.guild.get_member(int(self.values[0]))
        if not isinstance(target_member, discord.Member):
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_KICK_INVALID_USER)
            return
        if is_privileged(target_member):
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_KICK_PROTECTED_USER)
            return
        if not target_member.voice or target_member.voice.channel != self.channel:
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_KICK_USER_NOT_IN_CHANNEL)
            return
        try:
            await target_member.move_to(None)
            await self.channel.set_permissions(target_member, connect=False)
            cog = self.bot.get_cog('VoiceChannels')
            if cog:
                banned = cog.channel_banned_users.setdefault(self.channel.id, set())
                banned.add(target_member.id)
            await send_temp_message(interaction, VOICE_CHANNEL_KICK_SUCCESS.format(user=target_member.mention))
        except (discord.Forbidden, discord.HTTPException):
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_KICK_FAILED)


class KickMemberSelectView(discord.ui.View):
    def __init__(self, bot, owner: discord.Member, channel: discord.VoiceChannel, candidates: list[discord.Member]):
        super().__init__(timeout=60)
        if candidates:
            self.add_item(KickMemberSelect(bot, owner, channel, candidates))
        else:
            self.add_item(discord.ui.Select(
                placeholder="",
                options=[discord.SelectOption(label="", value='none')],
                min_values=1,
                max_values=1,
                disabled=True,
            ))


class UnkickMemberSelect(discord.ui.Select):
    def __init__(self, bot, owner: discord.Member, channel: discord.VoiceChannel, banned_ids: list[int]):
        self.bot = bot
        self.owner = owner
        self.channel = channel
        options = []
        for member_id in banned_ids:
            if member_id == owner.id:
                continue
            member = channel.guild.get_member(member_id)
            label = member.display_name[:100] if isinstance(member, discord.Member) else f'ID {member_id}'
            options.append(discord.SelectOption(label=label, value=str(member_id)))
        super().__init__(placeholder="", min_values=1, max_values=1, options=options[:25])

    async def callback(self, interaction: discord.Interaction):
        if not isinstance(interaction.user, discord.Member) or interaction.user.id != self.owner.id:
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_ONLY_CREATOR)
            return
        target_id = int(self.values[0])
        target_member = self.channel.guild.get_member(target_id)
        if isinstance(target_member, discord.Member) and is_privileged(target_member):
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_UNKICK_PROTECTED_USER)
            return
        try:
            if isinstance(target_member, discord.Member):
                await self.channel.set_permissions(target_member, overwrite=None)
                success_user = target_member.mention
            else:
                await self.channel.set_permissions(discord.Object(id=target_id), overwrite=None)
                success_user = f'<@{target_id}>'
            cog = self.bot.get_cog('VoiceChannels')
            if cog:
                banned = cog.channel_banned_users.get(self.channel.id, set())
                banned.discard(target_id)
                if not banned:
                    cog.channel_banned_users.pop(self.channel.id, None)
            await send_temp_message(interaction, VOICE_CHANNEL_UNKICK_SUCCESS.format(user=success_user))
        except (discord.Forbidden, discord.HTTPException):
            await send_temp_message(interaction, VOICE_CHANNEL_ERROR_UNKICK_FAILED)


class UnkickMemberSelectView(discord.ui.View):
    def __init__(self, bot, owner: discord.Member, channel: discord.VoiceChannel, banned_ids: list[int]):
        super().__init__(timeout=60)
        if banned_ids:
            self.add_item(UnkickMemberSelect(bot, owner, channel, banned_ids))
        else:
            self.add_item(discord.ui.Select(
                placeholder="",
                options=[discord.SelectOption(label="", value='none')],
                min_values=1,
                max_values=1,
                disabled=True,
            ))


class AccessControlView(discord.ui.View):
    def __init__(self, bot, owner: discord.Member, channel: discord.VoiceChannel, kick_candidates: list[discord.Member], banned_ids: list[int]):
        super().__init__(timeout=60)
        self.add_item(KickMemberSelectView(bot, owner, channel, kick_candidates).children[0])
        self.add_item(UnkickMemberSelectView(bot, owner, channel, banned_ids).children[0])
