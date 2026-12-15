# Runs one game against the tavern guest and talks to Discord through the views, because a poker round is a long sequence of bets and rerolls, so it is split off the cog class.

"""Dice poker: a bet against the tavern guest."""
from __future__ import annotations
import random
import time
import aiomysql
import discord
from discord import app_commands
from discord.ext import commands
from utils.database import db
from utils.economy_gates import has_duelist_role, format_channels_message, is_economy_channel
from utils.keyboard_layout import command_aliases
from utils.messages import ERROR_COMMAND_ON_COOLDOWN
from utils.settings import DEFAULT_USER_COINS
from utils.temp_messages import send_temp_message, DEFAULT_ALLOWED_MENTIONS
from utils.user_stats_service import user_stats_service
from .config import COMMAND_NAME, COOLDOWN_SECONDS, MAX_BET, MIN_BET, OPPONENT_NAMES, SLASH_NAME_RU
from .logic import group_dice, roll_dice
from .messages import (
    ERROR_ALREADY_PLAYING, ERROR_GUILD_ONLY, ERROR_INVALID_BET, ERROR_NOT_ENOUGH,
    ERROR_SPEND, ERROR_WRONG_CHANNEL, GAME_START, GAME_START_FREE,
)
from .messages import _delete_message_silent, _hand_line, _send_deleting_result
from .views_game import DicePokerView

class PokerGameMixin:

    async def _execute_poker(self, target, user: discord.abc.User, bet_raw: str | None):
        """Runs the poker hand for this user and bet, because the prefix command and the slash command start a hand the same way."""
        return await self._run_poker(target, user, bet_raw)

    async def _run_poker(self, target, user: discord.abc.User, bet_raw: str | None):
        """Checks those gates, takes the bet, and opens the reroll view, because a hand needs an economy channel, a finished cooldown, and one open game per member."""
        channel = getattr(target, 'channel', None)
        if isinstance(target, discord.Interaction):
            channel = target.channel
        if getattr(target, 'guild', None) is None and getattr(channel, 'guild', None) is None:
            await send_temp_message(target, ERROR_GUILD_ONLY)
            return False
        if not is_economy_channel(channel):
            await send_temp_message(target, format_channels_message(ERROR_WRONG_CHANNEL))
            return False
        remaining = self._check_cooldown(user.id)
        if remaining is not None:
            await send_temp_message(target, ERROR_COMMAND_ON_COOLDOWN.format(seconds=remaining))
            return False
        if user.id in self._active_games:
            await send_temp_message(target, ERROR_ALREADY_PLAYING)
            return False
        free_play = not has_duelist_role(user)
        bet = 0
        if not free_play:
            try:
                bet = int(str(bet_raw).strip()) if bet_raw is not None else -1
            except (TypeError, ValueError):
                await send_temp_message(target, ERROR_INVALID_BET.format(min_bet=MIN_BET, max_bet=MAX_BET))
                return False
            if bet < MIN_BET or bet > MAX_BET:
                await send_temp_message(target, ERROR_INVALID_BET.format(min_bet=MIN_BET, max_bet=MAX_BET))
                return False
            stats = await user_stats_service.get_stats_snapshot(user.id)
            balance = int(stats.get('coins', DEFAULT_USER_COINS))
            if balance < bet:
                await send_temp_message(target, ERROR_NOT_ENOUGH.format(bet=bet, balance=balance))
                return False
            try:
                spent = await db.try_spend_coins(user.id, bet)
            except Exception:
                await send_temp_message(target, ERROR_SPEND)
                return False
            if not spent:
                stats = await user_stats_service.get_stats_snapshot(user.id)
                balance = int(stats.get('coins', DEFAULT_USER_COINS))
                await send_temp_message(target, ERROR_NOT_ENOUGH.format(bet=bet, balance=balance))
                return False
        self._active_games.add(user.id)
        self._start_cooldown(user.id)
        opponent = random.choice(OPPONENT_NAMES)
        player_dice = group_dice(roll_dice())
        bot_dice = group_dice(roll_dice())
        player_mention = user.mention
        view = DicePokerView(
            self,
            owner_id=user.id,
            player_mention=player_mention,
            bet=bet,
            opponent=opponent,
            player_dice=player_dice,
            bot_dice=bot_dice,
            free_play=free_play,
        )
        start_template = GAME_START_FREE if free_play else GAME_START
        content = start_template.format(
            bet=bet, **_hand_line(player_dice, bot_dice, opponent, player_mention)
        )
        try:
            if isinstance(target, discord.Interaction):
                if target.response.is_done():
                    msg = await target.followup.send(
                        content, view=view, wait=True,
                        allowed_mentions=DEFAULT_ALLOWED_MENTIONS,
                    )
                else:
                    await target.response.send_message(
                        content, view=view, allowed_mentions=DEFAULT_ALLOWED_MENTIONS,
                    )
                    msg = await target.original_response()
            else:
                msg = await target.reply(
                    content, view=view, allowed_mentions=DEFAULT_ALLOWED_MENTIONS,
                )
            view.anchor_message = msg
        except discord.HTTPException as exc:
            self.clear_active_game(user.id)
            if not free_play and bet > 0:
                try:
                    await db.add_coins(user.id, bet)
                except aiomysql.Error:
                    pass
            await send_temp_message(target, ERROR_SPEND)
            return False
        return True

    @commands.command(name=COMMAND_NAME, aliases=command_aliases('poker', 'p', 'pkr', 'покер', 'кости', exclude='poker'))
    async def poker_command(self, ctx: commands.Context, ставка: str=None):
        """Starts a hand for the author with the typed bet, because members start dice poker with the prefix command."""
        await self._execute_poker(ctx, ctx.author, ставка)

    async def _poker_slash(
        self,
        interaction: discord.Interaction,
        ставка: app_commands.Range[int, MIN_BET, MAX_BET] | None = None,
    ):
        """Starts a hand for the slash user with the chosen bet, because dice poker is also a slash command."""
        await self._execute_poker(
            interaction, interaction.user, None if ставка is None else str(ставка)
        )
