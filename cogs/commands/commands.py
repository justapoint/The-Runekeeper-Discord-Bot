# This is the cog class main.py loads. The command bodies sit in owner_levels, owner_items, and utility_cmds, because help, small utilities, and owner tools are one cog, assembled from the mixins next to this file.

"""Cog for help, utilities, and owner commands."""

from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from utils.keyboard_layout import command_aliases
from utils.messages import HELP_REPLY, SUGGESTION_CONTEXT_MENU_NAME
from utils.settings import HELP_DELETE_AFTER, OWNER_RESULT_DELETE_AFTER
from utils.temp_messages import send_deleting_message, send_temp_message

from .owner_items import OwnerItemsMixin
from .owner_levels import OwnerLevelsMixin
from .utility_cmds import UtilityCmdsMixin


class HelpCmdsMixin:
    """Prefix and slash help: a short pointer in the channel where it was asked."""

    async def _send_help_pointer(self, target, user: discord.User | discord.Member) -> None:
        """Sends the help reply and deletes it after HELP_DELETE_AFTER, because help should point at the command channel and then disappear."""
        await send_deleting_message(
            target,
            HELP_REPLY.format(user=user.mention),
            delay=HELP_DELETE_AFTER,
            ephemeral=False,
        )

    async def _help_slash(self, interaction: discord.Interaction):
        """Sends the same help pointer to the slash user, because help is also a slash command."""
        await self._send_help_pointer(interaction, interaction.user)

    @commands.command(name='help', aliases=command_aliases('help', 'hlp', 'помощь', 'хелп', exclude='help'))
    async def help_command(self, ctx):
        """Sends the help pointer to the author, because members ask for help with the prefix command."""
        await self._send_help_pointer(ctx, ctx.author)


class OwnerCmdsMixin(OwnerLevelsMixin, OwnerItemsMixin):

    async def _owner_reply(self, ctx, message: str) -> None:
        """Sends the reply and deletes it after OWNER_RESULT_DELETE_AFTER, because owner results should not stay in the channel."""
        await send_temp_message(ctx, message, delay=OWNER_RESULT_DELETE_AFTER)


class Commands(OwnerCmdsMixin, UtilityCmdsMixin, HelpCmdsMixin, commands.Cog):
    def __init__(self, bot):
        """Stores the bot and registers the suggestion, help, and appeal slash commands, because public slash commands are registered when this cog loads."""
        self.bot = bot
        # Slash commands registered here are the ones every member can use.
        # Slash blurbs for commands everyone can use. Write description="".
        # The context menu name below comes from SUGGESTION_CONTEXT_MENU_NAME. Write that too, or the menu has no name.
        self.bot.tree.add_command(app_commands.Command(
            name='предложение',
            description="",
            callback=self._suggestion_slash,
        ))
        self.bot.tree.add_command(app_commands.Command(
            name='help',
            description="",
            callback=self._help_slash,
        ))
        self.bot.tree.add_command(app_commands.Command(
            name='appeal',
            description="",
            callback=self._appeal_slash,
        ))
        self.bot.tree.add_command(app_commands.ContextMenu(
            name=SUGGESTION_CONTEXT_MENU_NAME,
            callback=self._suggestion_context,
            allowed_installs=app_commands.AppInstallationType(guild=True, user=False),
        ))


async def setup(bot):
    """Adds the Commands cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(Commands(bot))
