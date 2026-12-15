# Joins the casual games and the duel mixins into that cog, because chat games and duels are one cog, so main.py loads a single feature name.

from __future__ import annotations

from discord import app_commands
from discord.ext import commands

from .casual import CasualMixin
from .duel import DuelMixin


class Fun(DuelMixin, CasualMixin, commands.Cog):
    def __init__(self, bot):
        """Stores the bot, the die sizes, the duel cooldowns, and registers those slash commands, because ball, choose, roll, meme, and duel are one cog, and their slash names are registered here."""
        self.bot = bot
        self._standard_dnd_dice = {2, 4, 6, 8, 10, 12, 20, 100}
        self._duel_cooldowns: dict[int, float] = {}

        # Slash blurbs. Discord shows description beside the command name.
        # Write a short sentence in description="". The command still registers while it is empty.
        # Keep name= . That is the word people type. A second name such as a translated one is a second command.
        self.bot.tree.add_command(app_commands.Command(
            name='ball',
            description="",
            callback=self._ball_slash,
        ))
        self.bot.tree.add_command(app_commands.Command(
            name='choose',
            description="",
            callback=self._choose_slash,
        ))
        self.bot.tree.add_command(app_commands.Command(
            name='roll',
            description="",
            callback=self._roll_slash,
        ))
        self.bot.tree.add_command(app_commands.Command(
            name='кинь',
            description="",
            callback=self._roll_slash,
        ))
        self.bot.tree.add_command(app_commands.Command(
            name='meme',
            description="",
            callback=self._meme_slash,
        ))
        self.bot.tree.add_command(app_commands.Command(
            name='мем',
            description="",
            callback=self._meme_slash,
        ))
        from utils.economy_gates import duels_enabled
        if duels_enabled():
            self.register_duel_slash()

    def register_duel_slash(self) -> None:
        """Adds the duel slash names when they are not already on the tree, because duel slash commands exist only while duels are unlocked."""
        if self.bot.tree.get_command('duel') is None:
            self.bot.tree.add_command(app_commands.Command(
                name='duel',
                description="",
                callback=self._duel_slash,
            ))
        if self.bot.tree.get_command('дуэль') is None:
            self.bot.tree.add_command(app_commands.Command(
                name='дуэль',
                description="",
                callback=self._duel_slash,
            ))


async def setup(bot):
    """Adds the Fun cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(Fun(bot))
