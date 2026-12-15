# This is that cog. The round itself is played by poker_game.py, because the poker game needs one cog entry so main.py can load it with the other features.

"""Dice poker: a bet against the tavern guest."""

from __future__ import annotations

import random
import time

import discord
from discord import app_commands
from discord.ext import commands

from utils.database import db
from utils.economy_gates import format_channels_message, is_economy_channel
from utils.keyboard_layout import command_aliases
from utils.messages import ERROR_COMMAND_ON_COOLDOWN
from utils.settings import DEFAULT_USER_COINS
from utils.temp_messages import send_temp_message
from utils.user_stats_service import user_stats_service

from .config import (
    COMMAND_NAME,
    COOLDOWN_SECONDS,
    MAX_BET,
    MIN_BET,
    OPPONENT_NAMES,
    SLASH_NAME_RU,
)
from .logic import (
    group_dice,
    roll_dice,
)
from .messages import (
    ERROR_ALREADY_PLAYING,
    ERROR_GUILD_ONLY,
    ERROR_INVALID_BET,
    ERROR_NOT_ENOUGH,
    ERROR_SPEND,
    ERROR_WRONG_CHANNEL,
    GAME_START,
)
from .messages import _delete_message_silent, _hand_line, _send_deleting_result
from .views_game import DicePokerView


from .poker_game import PokerGameMixin

class DicePoker(PokerGameMixin, commands.Cog):
    def __init__(self, bot):
        """Stores the bot, the open games, the cooldowns, and both slash commands, because one member can hold one open hand, and the slash names are registered here."""
        self.bot = bot
        self._active_games: set[int] = set()
        self._cooldowns: dict[int, float] = {}

        # Two slash names for poker. Write description="". The names come from config.py.
        self.bot.tree.add_command(app_commands.Command(
            name=COMMAND_NAME,
            description="",
            callback=self._poker_slash,
        ))
        self.bot.tree.add_command(app_commands.Command(
            name=SLASH_NAME_RU,
            description="",
            callback=self._poker_slash,
        ))

    def clear_active_game(self, user_id: int):
        """Drops that user from the open-game set, because a finished or timed-out hand has to free the member to play again."""
        self._active_games.discard(user_id)

    def _check_cooldown(self, user_id: int) -> float | None:
        """Returns the seconds still left, or None when the member may play, because a new hand waits until the cooldown from the last one has passed."""
        until = self._cooldowns.get(user_id, 0.0)
        remaining = until - time.monotonic()
        if remaining <= 0:
            return None
        return remaining

    def _start_cooldown(self, user_id: int) -> None:
        """Stores the cooldown end time for that user, because starting a hand begins the wait before the next one."""
        self._cooldowns[user_id] = time.monotonic() + COOLDOWN_SECONDS






async def setup(bot):
    """Adds the DicePoker cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(DicePoker(bot))
