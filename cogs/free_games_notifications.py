# This is the cog that posts those giveaways into the free-games channel, because the server should hear about store giveaways without someone checking the stores by hand.

"""Notices about free games."""

import asyncio
import aiohttp
from discord.ext import commands
from ids import CHANNEL_FREE_GAMES_NOTIFICATIONS_ID
from utils.keyboard_layout import command_aliases
from utils.commands_registry import can_use_command
from utils.temp_messages import send_temp_message
from utils.messages import FREE_GAMES_DEBUG_ACCESS_DENIED, FREE_GAMES_DEBUG_EMPTY_STATE, FREE_GAMES_DEBUG_SENT
from .free_games_poll import FreeGamesPollMixin

class FreeGamesNotifications(FreeGamesPollMixin, commands.Cog):

    def __init__(self, bot):
        """Stores the bot, the seen-id state, and the poll task, because the poll needs a place to remember which giveaways were already posted."""
        self.bot = bot
        self._state = {}
        self._task = None
        self._state_loaded = False

    @commands.Cog.listener()
    async def on_ready(self):
        """Starts the poll loop when the free-games channel is set, because free-game checks start once, after Discord is connected."""
        if not CHANNEL_FREE_GAMES_NOTIFICATIONS_ID:
            print("")
            return
        if self._task and not self._task.done():
            return
        self._task = self.bot.loop.create_task(self._poll_loop())
        print("")

    @commands.command(name='freegamesdebug', aliases=command_aliases('freegamesdebug', 'fgd', exclude='freegamesdebug'))
    async def free_games_debug_command(self, ctx, count: int = 3):
        """Posts up to the requested count of already seen games into this channel, because staff need a way to preview the latest giveaways without waiting for a new one."""
        if not ctx.guild:
            await send_temp_message(ctx, FREE_GAMES_DEBUG_ACCESS_DENIED)
            return
        if not can_use_command(ctx.author, 'freegamesdebug'):
            await send_temp_message(ctx, FREE_GAMES_DEBUG_ACCESS_DENIED)
            return
        safe_count = max(1, min(count, 10))
        async with aiohttp.ClientSession() as session:
            latest_games = await self._fetch_latest_games_from_state(session)
            if not latest_games:
                await send_temp_message(ctx, FREE_GAMES_DEBUG_EMPTY_STATE)
                return
            sent_count = 0
            for store_key, game in latest_games[:safe_count]:
                was_sent = await self._send_game_notification(ctx.channel, game, store_key, session)
                if was_sent:
                    sent_count += 1
        await send_temp_message(ctx, FREE_GAMES_DEBUG_SENT.format(count=sent_count), delay=5)

async def setup(bot):
    """Adds the FreeGamesNotifications cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(FreeGamesNotifications(bot))
