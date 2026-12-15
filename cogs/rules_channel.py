# Posts the rules text and picture into the rules channel on startup, because the rules have to sit in their channel as the bot's own message, so they can be replaced when the text changes.

from pathlib import Path

import discord
from discord.ext import commands

from ids import CHANNEL_RULES_ID
from utils.messages import RULES_CHANNEL_GREETING, RULES_CHANNEL_MESSAGE
from utils.panel_sync import PanelMessageSpec, ensure_channel_panel


RULES_IMAGE_PATH = Path('assets/server_tavern.png')
RULES_CHANNEL_NAMES = {'правила', 'rules'}


class RulesChannel(commands.Cog):
    def __init__(self, bot):
        """Stores the bot, because the rules cog needs the bot to find its channel."""
        self.bot = bot

    def _resolve_rules_channel(self) -> discord.TextChannel | None:
        """Returns that text channel, or None when neither exists, because the rules post to the configured channel, or to a channel named rules."""
        if CHANNEL_RULES_ID:
            channel = self.bot.get_channel(CHANNEL_RULES_ID)
            if isinstance(channel, discord.TextChannel):
                return channel

        for guild in self.bot.guilds:
            for channel in guild.text_channels:
                if channel.name.lower() in RULES_CHANNEL_NAMES:
                    return channel

        return None

    @commands.Cog.listener()
    async def on_ready(self):
        """Posts the greeting, the picture, and the rules text, because the rules have to be in their channel when the bot comes online."""
        channel = self._resolve_rules_channel()
        if not channel:
            return

        image_path = Path(__file__).resolve().parent.parent / RULES_IMAGE_PATH
        if not image_path.exists():
            print(f'Rules:   : {image_path.name}')
            return

        # Panel order, top to bottom: greeting, picture, then the rules text.
        # To add a block, add a variable in utils/messages/channels.py and a PanelMessageSpec line here.
        # A blank text block is skipped, so an empty greeting simply does not post.
        specs = [
            PanelMessageSpec(content=RULES_CHANNEL_GREETING),
            PanelMessageSpec(file_path=image_path),
            PanelMessageSpec(content=RULES_CHANNEL_MESSAGE),
        ]
        try:
            await ensure_channel_panel(
                bot=self.bot,
                panel_key='rules',
                channel=channel,
                specs=specs,
                label='Rules',
            )
        except Exception as error:
            print(f'Rules:    {channel.id}')


async def setup(bot):
    """Adds the RulesChannel cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(RulesChannel(bot))
