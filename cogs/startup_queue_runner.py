# Starts that queue after login and blocks commands until the queue has drained, because startup posts many messages at once, and Discord rate-limits that unless the sends are queued and commands wait.

# Starts the Discord queues after on_ready. This cog is loaded last in main.py.

import asyncio

import discord
from discord import app_commands
from discord.ext import commands

from utils.startup_queue import StartupCommandsBlocked, background_queue, startup_queue


class StartupQueueRunner(commands.Cog):
    """After on_ready, starts the startup queue and the background Discord queue."""

    def __init__(self, bot):
        """Installs the prefix check and the slash check that enforce that wait, because ordinary commands wait until the startup posts have drained."""
        self.bot = bot
        bot.add_check(self._prefix_startup_check)
        self._previous_interaction_check = bot.tree.interaction_check
        bot.tree.interaction_check = self._slash_startup_check

    def cog_unload(self):
        """Removes the startup checks, because a reload must put the previous slash check back."""
        self.bot.remove_check(self._prefix_startup_check)
        self.bot.tree.interaction_check = self._previous_interaction_check

    async def _prefix_startup_check(self, ctx: commands.Context) -> bool:
        """Allows the command when the queue says this member may run it, because prefix commands from ordinary members are blocked while startup posts are still going out."""
        if startup_queue.can_run_commands(ctx.author, ctx.guild):
            return True
        raise StartupCommandsBlocked()

    async def _slash_startup_check(self, interaction: discord.Interaction) -> bool:
        """Refuses the interaction during startup, and otherwise calls the previous check, because slash commands follow the same startup gate as prefix commands."""
        if not startup_queue.can_run_commands(interaction.user, interaction.guild):
            return False
        if self._previous_interaction_check is not None:
            return await discord.utils.maybe_coroutine(
                self._previous_interaction_check,
                interaction,
            )
        return True

    @commands.Cog.listener()
    async def on_ready(self):
        # The wait after ready lives inside startup_queue.run_queue.
        """Runs the startup queue and the background queue together, because the queued Discord calls start once the bot is ready, and this cog loads last."""
        await asyncio.gather(
            startup_queue.run_queue(),
            background_queue.run_queue(),
        )

    @commands.Cog.listener()
    async def on_app_command_error(
        self,
        interaction: discord.Interaction,
        error: app_commands.AppCommandError,
    ):
        """Acknowledges the interaction and stays quiet until startup is done, because a slash command blocked during startup should not post an error in the channel."""
        if startup_queue.is_initial_startup_done():
            return
        if not isinstance(error, app_commands.CheckFailure):
            return
        # During startup a blocked slash command is acknowledged quietly, with no chat reply.
        try:
            if not interaction.response.is_done():
                await interaction.response.defer(ephemeral=True)
        except (discord.HTTPException, discord.InteractionResponded):
            pass


async def setup(bot):
    """Adds the StartupQueueRunner cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(StartupQueueRunner(bot))
