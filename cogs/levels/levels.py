# This is the levels cog and those commands, because profile, leaderboard, and rank card are the commands members type, separate from the xp math.

"""Levels cog: xp, the leaderboard, and the rank card."""

import asyncio
import sys

import discord
from discord import app_commands
from discord.ext import commands, tasks

from utils.database import db
from utils.keyboard_layout import command_aliases
from utils.messages import LEVELS_ERROR_NO_DATA, LEVELS_ERROR_TRY_LATER
from utils.random_utils import choice
from utils.settings import (
    LEVELS_RESULT_DELETE_AFTER,
    LEVELS_VOICE_XP_TICK_SECONDS,
    LEVELS_XP_COOLDOWN,
    XP_PER_MESSAGE_VALUES,
    XP_PER_VOICE_TICK_VALUES,
)
from utils.temp_messages import send_deleting_message, send_temp_message
from utils.user_stats_service import user_stats_service

from . import leaderboard, rank_card
from . import xp as xp_mod


async def get_guild_for_user(bot, user_id: int):
    """Returns the first guild where this user is a member, because a level command typed in DMs still needs a server that has this member."""
    for guild in bot.guilds:
        if guild.get_member(user_id):
            return guild
    return None


async def build_rank_card(guild, member):
    """Calls the rank-card builder and returns its file, because the command asks for a picture and leaves the drawing to the card module."""
    return await rank_card.build_rank_card(guild, member)


async def build_leaderboard_image(guild) -> discord.File:
    """Calls the leaderboard painter and returns the Discord file, because the leaderboard command asks for one image and leaves the layout to the painter."""
    return await leaderboard.build_leaderboard_image(guild)


async def send_leaderboard(cog, target, guild):
    """Defers a slash interaction when needed, then sends the image or the empty-board reply, because prefix and slash commands share one path, including the case where nobody has xp yet."""
    try:
        if isinstance(target, discord.Interaction) and not target.response.is_done():
            await target.response.defer()
        if not await db.get_top_users(1):
            await _send_target(target, LEVELS_ERROR_NO_DATA)
            return
        board_file = await build_leaderboard_image(guild)
        await send_deleting_message(target, file=board_file, delay=cog.result_delete_after)
    except Exception as error:
        print(f'Levels _send_leaderboard error: {error}', file=sys.stderr)
        await _send_target(target, LEVELS_ERROR_TRY_LATER)


async def _send_target(target, content: str):
    """Sends ephemeral text on an interaction, or a temporary message on a context, because the same reply has to work on a prefix context and on a slash interaction."""
    if isinstance(target, discord.Interaction):
        if target.response.is_done():
            await target.followup.send(content, ephemeral=True)
        else:
            await target.response.send_message(content, ephemeral=True)
    else:
        await send_temp_message(target, content)


class LevelsCommandsMixin:
    async def _get_guild_for_user(self, user_id: int):
        """Calls get_guild_for_user with this bot, because command methods on the cog need the guild lookup."""
        return await get_guild_for_user(self.bot, user_id)

    async def _build_rank_card(self, guild, member):
        """Calls build_rank_card, because command methods need the card builder on the cog."""
        return await build_rank_card(guild, member)

    async def _send_leaderboard(self, target, guild):
        """Calls send_leaderboard with this cog, because command methods need the shared send path on the cog."""
        await send_leaderboard(self, target, guild)

    async def _grant_communication_xp(
        self, member, xp_gain, level_up_fallback_channel=None, *, xp_source=None, user_data=None
    ):
        """Calls grant_communication_xp with this bot, because chat and voice both grant xp through one cog method."""
        return await xp_mod.grant_communication_xp(
            self.bot, member, xp_gain, level_up_fallback_channel, xp_source=xp_source, user_data=user_data
        )

    async def grant_duel_victory_xp(self, member, xp_gain: int, level_up_fallback_channel=None):
        """Calls grant_duel_victory_xp with this bot, because a duel win has to add xp without the duel cog knowing the level math."""
        return await xp_mod.grant_duel_victory_xp(self.bot, member, xp_gain, level_up_fallback_channel)

    async def _send_level_up_notification(self, member, new_level, fallback_channel=None):
        """Calls send_level_up_notification with this bot, because level-up text is sent from the cog so other cogs can ask for it."""
        await xp_mod.send_level_up_notification(self.bot, member, new_level, fallback_channel)

    @commands.command(
        name='leaderboard',
        aliases=command_aliases(
            'leaderboard', 'lb', 'levels', 'lvl', 'топ', 'лидерборд', 'уровни', exclude='leaderboard'
        ),
    )
    async def leaderboard_command(self, ctx):
        """Finds the server and sends the leaderboard, because members ask for the top list with the prefix command."""
        guild = ctx.guild or await self._get_guild_for_user(ctx.author.id)
        if not guild:
            await send_temp_message(ctx, "")
            return
        await self._send_leaderboard(ctx, guild)

    async def _leaderboard_slash(self, interaction: discord.Interaction):
        """Finds the server and sends the leaderboard, or replies when no server is found, because the same list is also a slash command, including the extra names registered in __init__."""
        guild = interaction.guild or await self._get_guild_for_user(interaction.user.id)
        if not guild:
            await interaction.response.send_message("", ephemeral=True)  # Reply when no server is found. Write the sentence inside the quotes.
            return
        await self._send_leaderboard(interaction, guild)


class Levels(LevelsCommandsMixin, commands.Cog):
    def __init__(self, bot):
        """Stores the bot, registers the three leaderboard slash commands, and starts the voice xp loop, because the cog has to register its slash names and start the voice timer when it loads."""
        self.bot, self.cooldown_users = bot, set()
        self.result_delete_after = LEVELS_RESULT_DELETE_AFTER
        # Three slash names for one leaderboard. Write description="" inside the Command.
        # A blank description still registers. The empty send_message below is the reply when no server is found.
        for name in ('leaderboard', 'лидерборд', 'levels'):
            self.bot.tree.add_command(
                app_commands.Command(
                    name=name,
                    description="",
                    callback=self._leaderboard_slash,
                )
            )
        self.voice_xp_loop.start()

    def cog_unload(self):
        """Cancels the voice xp loop, because a reload must stop the voice timer or it keeps granting xp."""
        self.voice_xp_loop.cancel()

    async def remove_cooldown(self, user_id):
        """Waits for the cooldown, then lets that member earn xp again, because message xp has a pause so one member cannot farm by spamming."""
        await asyncio.sleep(LEVELS_XP_COOLDOWN)
        self.cooldown_users.discard(user_id)

    @staticmethod
    def _is_eligible_for_voice_xp(member, channel):
        """Returns the eligibility check for this member and channel, because the timer asks the xp module who may earn voice xp."""
        return xp_mod.is_eligible_for_voice_xp(member, channel)

    @tasks.loop(seconds=LEVELS_VOICE_XP_TICK_SECONDS)
    async def voice_xp_loop(self):
        """Walks every voice channel and grants a voice tick to eligible members, because people in voice should earn xp on a timer, separate from chat messages."""
        try:
            for guild in self.bot.guilds:
                for channel in guild.voice_channels:
                    for member in list(channel.members):
                        if self._is_eligible_for_voice_xp(member, channel):
                            try:
                                await self._grant_communication_xp(
                                    member, choice(XP_PER_VOICE_TICK_VALUES), xp_source='voice'
                                )
                            except Exception as error:
                                print(f'Levels voice_xp_loop member error: {error}', file=sys.stderr)
        except Exception as error:
            print(f'Levels voice_xp_loop error: {error}', file=sys.stderr)

    @voice_xp_loop.before_loop
    async def _before_voice_xp_loop(self):
        """Waits until the bot is ready, because the timer must wait until Discord is connected, or the first tick runs on an empty bot."""
        await self.bot.wait_until_ready()

    @commands.Cog.listener()
    async def on_message(self, message):
        """Records the message, then grants text xp once the cooldown allows it, because chat messages are the source of text xp."""
        if (
            message.author.bot
            or not message.guild
            or message.content.startswith(self.bot.command_prefix)
            or not isinstance(message.author, discord.Member)
        ):
            return
        user_id = message.author.id
        user_stats_service.record_message(user_id, message.content)
        if user_stats_service.should_flush_by_word_threshold():
            asyncio.create_task(user_stats_service.flush())
        if user_id in self.cooldown_users:
            return
        self.cooldown_users.add(user_id)
        asyncio.create_task(self.remove_cooldown(user_id))
        try:
            await self._grant_communication_xp(
                message.author,
                choice(XP_PER_MESSAGE_VALUES),
                level_up_fallback_channel=message.channel,
                xp_source='text',
                user_data=await db.get_or_create_user(user_id),
            )
        except Exception as error:
            self.cooldown_users.discard(user_id)
            print(f'Levels on_message error: {error}', file=sys.stderr)


async def setup(bot):
    """Adds the Levels cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(Levels(bot))
