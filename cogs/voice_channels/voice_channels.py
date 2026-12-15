# This is that cog. Creating rooms and the buttons live in the files beside it, because joining a lobby, the control panel, and cleanup are one feature main.py should load by one name.

import asyncio

from discord.ext import commands

from .runtime import (
    VoiceChannelCleanupMixin,
    VoiceChannelCreateMixin,
    VoiceChannelRestoreMixin,
    VoiceChannelStateMixin,
)


class VoiceChannels(
    VoiceChannelRestoreMixin,
    VoiceChannelCleanupMixin,
    VoiceChannelCreateMixin,
    VoiceChannelStateMixin,
    commands.Cog,
):
    def __init__(self, bot):
        self.bot = bot
        self.created_channels = {}
        self.user_channels = {}
        self.channel_banned_users = {}
        self.channel_creation_lock = asyncio.Lock()

    @commands.Cog.listener()
    async def on_ready(self):
        restored, stale_removed = await self._restore_channel_owners()
        if not await self._ensure_voice_panel():
            if restored or stale_removed:
                print(f'Voice:   {restored},   {stale_removed}')
            return
        print(
            f'Voice:   {restored}, '
            f'  {stale_removed}'
        )
        self.bot.loop.create_task(self.periodic_cleanup())


async def setup(bot):
    await bot.add_cog(VoiceChannels(bot))
