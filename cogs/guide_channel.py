# Builds the guide from the message texts and posts it into the guide channel, because new members need one guide message that explains the server, and it has to stay current after a restart.

from pathlib import Path

import discord
from discord.ext import commands

from ids import (
    CHANNEL_GUIDE_ID,
    ROLE_COMM_LEVEL_25_ID,
    ROLE_COMM_LEVEL_50_ID,
    ROLE_COMM_LEVEL_75_ID,
    ROLE_COMM_LEVEL_100_ID,
)
from utils.messages import (
    BOT_COMMANDS_LAYOUT_SECTION,
    BOT_COMMANDS_SLASH_SECTION,
    GUIDE_CHANNEL_ABOUT_SECTION,
    GUIDE_CHANNEL_INTRO,
    GUIDE_CHANNEL_LEVELS_SECTION,
    GUIDE_CHANNEL_VOICE_SECTION,
)
from utils.panel_sync import PanelMessageSpec, ensure_channel_panel
from utils.settings import XP_PER_MESSAGE_MIN, XP_PER_MESSAGE_MAX, LEVELS_XP_COOLDOWN, LEVELS_VOICE_XP_TICK_SECONDS

GUIDE_MESSAGE_MAX_LEN = 1800
GUIDE_IMAGE_PATH = Path('assets/bot_guide_avatar.png')
GUIDE_CHANNEL_NAMES = {
    'гайд',
    'guide',
    'bot-guide',
    'гайд-по-боту',
    'справка-по-боту',
}
GUIDE_ALLOWED_MENTIONS = discord.AllowedMentions(everyone=False, users=False, roles=False)


def _role_mention(role_id: int | None, fallback: str) -> str:
    """Returns the role mention, or the fallback text when the id is empty, because the guide names level roles, and a real id should ping the role."""
    if role_id:
        return f'<@&{role_id}>'
    return fallback


def build_guide_sections() -> list[str]:
    # Order of the guide after the intro message. The intro is posted separately.
    # To add a section, add a text variable in utils/messages/channels.py and put it in this list.
    # .format fills the {curly} names. The role mentions become real role pings when the ids are set.
    """Returns those sections with the xp numbers and role mentions filled in, because the guide is a fixed set of sections after the intro."""
    return [
        BOT_COMMANDS_SLASH_SECTION,
        BOT_COMMANDS_LAYOUT_SECTION,
        GUIDE_CHANNEL_LEVELS_SECTION.format(
            xp_min=XP_PER_MESSAGE_MIN,
            xp_max=XP_PER_MESSAGE_MAX,
            cooldown=LEVELS_XP_COOLDOWN,
            voice_tick=round(LEVELS_VOICE_XP_TICK_SECONDS, 1),
            role_25=_role_mention(ROLE_COMM_LEVEL_25_ID, ""),
            role_50=_role_mention(ROLE_COMM_LEVEL_50_ID, ""),
            role_75=_role_mention(ROLE_COMM_LEVEL_75_ID, ""),
            role_100=_role_mention(ROLE_COMM_LEVEL_100_ID, ""),
        ),
        GUIDE_CHANNEL_VOICE_SECTION,
        GUIDE_CHANNEL_ABOUT_SECTION,
    ]


def chunk_guide_sections(sections: list[str]) -> list[str]:
    """Packs the sections into strings that each fit the guide length, because a guide section can be longer than one Discord message."""
    messages = []
    current = ''

    for section in sections:
        candidate = section if not current else f'{current}\n\n{section}'
        if len(candidate) <= GUIDE_MESSAGE_MAX_LEN:
            current = candidate
            continue

        if current:
            messages.append(current)
            current = ''

        for line in section.split('\n\n'):
            candidate = line if not current else f'{current}\n\n{line}'
            if len(candidate) <= GUIDE_MESSAGE_MAX_LEN:
                current = candidate
            else:
                if current:
                    messages.append(current)
                while len(line) > GUIDE_MESSAGE_MAX_LEN:
                    messages.append(line[:GUIDE_MESSAGE_MAX_LEN])
                    line = line[GUIDE_MESSAGE_MAX_LEN:]
                current = line

    if current:
        messages.append(current)

    return messages


class GuideChannel(commands.Cog):
    def __init__(self, bot):
        """Stores the bot, because the guide cog needs the bot to find its channel."""
        self.bot = bot

    def _resolve_guide_channel(self) -> discord.TextChannel | None:
        """Returns that text channel, or None when neither exists, because the guide posts to the configured channel, or to a channel named guide."""
        if CHANNEL_GUIDE_ID:
            channel = self.bot.get_channel(CHANNEL_GUIDE_ID)
            if isinstance(channel, discord.TextChannel):
                return channel

        for guild in self.bot.guilds:
            for channel in guild.text_channels:
                if channel.name.lower() in GUIDE_CHANNEL_NAMES:
                    return channel

        return None

    @commands.Cog.listener()
    async def on_ready(self):
        """Posts the intro, the picture, and the guide sections, because the guide has to be in its channel when the bot comes online."""
        channel = self._resolve_guide_channel()
        if not channel:
            return

        image_path = Path(__file__).resolve().parent.parent / GUIDE_IMAGE_PATH
        specs: list[PanelMessageSpec] = [
            PanelMessageSpec(
                content=GUIDE_CHANNEL_INTRO,
                allowed_mentions=GUIDE_ALLOWED_MENTIONS,
            ),
        ]
        if image_path.exists():
            specs.append(PanelMessageSpec(file_path=image_path))
        else:
            print(f'Guide:   : {image_path.name}')

        for msg_text in chunk_guide_sections(build_guide_sections()):
            specs.append(
                PanelMessageSpec(
                    content=msg_text,
                    allowed_mentions=GUIDE_ALLOWED_MENTIONS,
                )
            )

        try:
            await ensure_channel_panel(
                bot=self.bot,
                panel_key='guide',
                channel=channel,
                specs=specs,
                label='Guide',
            )
        except Exception as error:
            print(f'Guide:    {channel.id}')


async def setup(bot):
    """Adds the GuideChannel cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(GuideChannel(bot))
