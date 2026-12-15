# Posts that panel into CHANNEL_BOT_COMMANDS_ID and replaces it when the text changes, because members need a short command panel in one channel, refreshed when the bot starts.

"""The bot command list posted in its channel."""

import discord
from discord.ext import commands

from ids import CHANNEL_BOT_COMMANDS_ID
from utils.commands_registry import get_all_commands
from utils.economy_gates import duels_enabled
from utils.messages import (
    BOT_COMMANDS_CATEGORY_COMMUNICATION,
    BOT_COMMANDS_CATEGORY_FUN,
    BOT_COMMANDS_CATEGORY_MINIGAMES,
    BOT_COMMANDS_CATEGORY_MINIGAMES_POKER_ONLY,
    BOT_COMMANDS_CATEGORY_TAVERN,
)
from utils.panel_sync import PanelMessageSpec, ensure_channel_panel

from .bot_commands_format import (
    ALLOWED_MENTIONS,
    COMMUNICATION_COMMANDS,
    FUN_COMMANDS,
    MINIGAME_COMMANDS,
    TAVERN_COMMANDS,
    build_sections,
    chunk_sections,
    command_extra_notes,
)


class BotCommandsChannel(commands.Cog):
    def __init__(self, bot):
        """Stores the bot, because the command panel cog needs the bot to find its channel."""
        self.bot = bot

    def _build_sections(self) -> list[str]:
        """Builds the command sections, keeping poker as the only minigame while duels are locked, because the panel text depends on whether duels are unlocked."""
        minigame_title = (
            BOT_COMMANDS_CATEGORY_MINIGAMES
            if duels_enabled()
            else BOT_COMMANDS_CATEGORY_MINIGAMES_POKER_ONLY
        )
        minigame_names = (
            MINIGAME_COMMANDS if duels_enabled()
            else tuple(name for name in MINIGAME_COMMANDS if name == 'poker')
        )
        return build_sections(
            (
                (BOT_COMMANDS_CATEGORY_COMMUNICATION, COMMUNICATION_COMMANDS),
                (BOT_COMMANDS_CATEGORY_FUN, FUN_COMMANDS),
                (minigame_title, minigame_names),
                (BOT_COMMANDS_CATEGORY_TAVERN, TAVERN_COMMANDS),
            ),
            get_all_commands(),
            command_extra_notes(),
        )

    async def refresh_panel(self) -> None:
        """Publishes the panel with force on, because a duel lock change has to republish the panel immediately."""
        await self._publish_panel(force=True)

    async def _publish_panel(self, *, force: bool = False) -> None:
        """Posts the chunked command text through the panel sync, because the command channel should show one current panel, rebuilt when the text changes."""
        if not CHANNEL_BOT_COMMANDS_ID:
            return
        channel = self.bot.get_channel(CHANNEL_BOT_COMMANDS_ID)
        if not channel or not isinstance(channel, discord.TextChannel):
            return
        specs = [
            PanelMessageSpec(content=msg_text, allowed_mentions=ALLOWED_MENTIONS)
            for msg_text in chunk_sections(self._build_sections())
        ]
        if not specs:
            return
        try:
            await ensure_channel_panel(
                bot=self.bot,
                panel_key='bot_commands',
                channel=channel,
                specs=specs,
                label='BotCommands',
                force=force,
                await_now=force,
            )
        except Exception:
            print(f'BotCommands:    {channel.id}')

    @commands.Cog.listener()
    async def on_ready(self):
        """Publishes the command panel, because the panel has to be on the channel when the bot comes online."""
        await self._publish_panel()


async def setup(bot):
    """Adds the BotCommandsChannel cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(BotCommandsChannel(bot))
