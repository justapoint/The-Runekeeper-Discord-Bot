# Publishes that panel from GUILD_ENTRIES. Copy a tuple there to add another guild, because the guild channel needs one picture and one button that grants the guild role, posted again on startup.

# Guild panel. Greeting, then each direction's text and picture, then the buttons.
# To add a direction: add the text in utils/messages/channels.py, the role id, the picture,
# and one tuple in GUILD_ENTRIES below. The tuple order is the order on the panel.

from pathlib import Path

import discord
from discord.ext import commands

from ids import CHANNEL_GUILDS_ID, GUILD_ROLE_PROGRAMMING_ID
from utils.messages import (
    GUILDS_CHANNEL_GREETING,
    GUILDS_CHANNEL_PROGRAMMING,
    GUILDS_CHANNEL_BUTTONS_PROMPT,
    GUILD_BUTTON_LABEL_PROGRAMMING,
)
from utils.panel_sync import PanelMessageSpec, ensure_channel_panel

from .guilds_role_view import GuildsRoleView

GUILDS_ASSETS_DIR = Path('assets/guilds')

# filename, text, role id, button label, button id.
# The button id must stay unique. Discord uses it to know which button was clicked.
# One guild. Copy the tuple to add another direction: picture, text, role id, button label, unique button id.
GUILD_ENTRIES = [
    ('programming.png', GUILDS_CHANNEL_PROGRAMMING, GUILD_ROLE_PROGRAMMING_ID, GUILD_BUTTON_LABEL_PROGRAMMING, 'guild_role_programming'),
]


class GuildsChannel(commands.Cog):
    """On startup, posts one guild picture and the guild role button."""

    def __init__(self, bot):
        """Stores the bot, because the guild panel cog needs the bot to find its channel."""
        self.bot = bot

    def _get_channel(self) -> discord.TextChannel | None:
        """Returns that channel, or None when the id is empty or wrong, because the panel posts only when the guild channel id points at a text channel."""
        if not CHANNEL_GUILDS_ID:
            return None
        ch = self.bot.get_channel(CHANNEL_GUILDS_ID)
        return ch if isinstance(ch, discord.TextChannel) else None

    @commands.Cog.listener()
    async def on_ready(self):
        """Posts the greeting, each guild picture, and the role buttons, because the guild picture and the role button have to be up after a restart."""
        channel = self._get_channel()
        if not channel:
            return

        base_path = Path(__file__).resolve().parent.parent / GUILDS_ASSETS_DIR
        if not base_path.is_dir():
            print(f'Guilds:   : {base_path}')
            return

        specs: list[PanelMessageSpec] = [
            PanelMessageSpec(content=GUILDS_CHANNEL_GREETING),
        ]
        for filename, text, _role_id, _label, _cid in GUILD_ENTRIES:
            specs.append(PanelMessageSpec(content=text))
            image_path = base_path / filename
            if image_path.is_file():
                specs.append(PanelMessageSpec(file_path=image_path))

        view = GuildsRoleView(self.bot, GUILD_ENTRIES)
        specs.append(
            PanelMessageSpec(content=GUILDS_CHANNEL_BUTTONS_PROMPT, view=view)
        )

        try:
            await ensure_channel_panel(
                bot=self.bot,
                panel_key='guilds',
                channel=channel,
                specs=specs,
                label='Guilds',
            )
        except Exception as e:
            print(f'Guilds:    {channel.id}')


async def setup(bot):
    """Adds the GuildsChannel cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(GuildsChannel(bot))
