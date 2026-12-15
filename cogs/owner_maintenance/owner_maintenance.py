# This is that cog. Each dangerous action is a mixin beside this file, because role sync, the economy wipe, and the member purge are owner-only and belong in one cog.

"""Owner cog for level-role sync, the member purge, and the economy wipe."""

from __future__ import annotations

import discord
from discord.ext import commands

from config import (
    COMMAND_PREFIX,
    GLOBAL_DUELS_LOCK_COMMAND_WORDS,
    GLOBAL_ECONOMY_WIPE_COMMAND_WORDS,
    GLOBAL_PURGE_COMMAND_WORDS,
)

from .confirm_flow import ConfirmFlowMixin
from .duels_lock import DuelsLockMixin
from .global_ops import GlobalOpsMixin
from .sync_roles import SyncRolesMixin


class OwnerMaintenance(SyncRolesMixin, GlobalOpsMixin, DuelsLockMixin, ConfirmFlowMixin, commands.Cog):
    """Level-role sync, the global member purge, and the economy wipe."""

    def __init__(self, bot):
        """Stores the bot, those phrases, and the running flags, because the purge, the wipe, and the duel lock are phrases, and only one of each may run at a time."""
        self.bot = bot
        self._purge_running = False
        self._economy_wipe_running = False
        self._duels_lock_running = False
        self._purge_invoke = f"{COMMAND_PREFIX}{' '.join(GLOBAL_PURGE_COMMAND_WORDS)}".lower()
        self._economy_wipe_invoke = (
            f"{COMMAND_PREFIX}{' '.join(GLOBAL_ECONOMY_WIPE_COMMAND_WORDS)}".lower()
        )
        self._duels_lock_invoke = (
            f"{COMMAND_PREFIX}{' '.join(GLOBAL_DUELS_LOCK_COMMAND_WORDS)}".lower()
        )

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        """Starts the purge, the wipe, or the duel lock when the message is that phrase, because those owner phrases are not ordinary commands, so this listener catches them."""
        if message.author.bot or not message.guild:
            return
        content = message.content.strip().lower()
        if content == self._purge_invoke:
            ctx = await self.bot.get_context(message)
            await self._handle_global_purge(ctx)
            return
        if content == self._economy_wipe_invoke:
            ctx = await self.bot.get_context(message)
            await self._handle_economy_wipe(ctx)
            return
        if content == self._duels_lock_invoke:
            ctx = await self.bot.get_context(message)
            await self._handle_duels_lock(ctx)


async def setup(bot):
    """Adds the OwnerMaintenance cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(OwnerMaintenance(bot))
