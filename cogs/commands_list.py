# Posts that longer list into CHANNEL_COMMANDS_ID and keeps it in sync on startup, because members need the full command list in one channel, separate from the short panel.

import discord
from discord.ext import commands
from ids import CHANNEL_COMMANDS_ID
from utils.commands_registry import get_all_commands
from utils.keyboard_layout import filter_layout_aliases
from utils.panel_sync import PanelMessageSpec, ensure_channel_panel

# Maximum fields in one embed. Discord allows 25.
MAX_FIELDS_PER_EMBED = 25
# Maximum characters in one field value. Discord allows 1024.
MAX_FIELD_VALUE_LEN = 1024
# Title, description, and fields across the embeds of one message stay within 6000 characters.
MAX_CHARS_PER_MESSAGE = 5500
MAX_FIELD_NAME_LEN = 256


def _format_command_short(cmd_name: str, cmd_info: dict) -> str:
    """Returns the field title and the value with names, usage, and access, because the embed list needs a short field, shorter than the long command panel."""
    if cmd_info.get('guide_display_name'):
        display_invoke = cmd_info['guide_display_name']
        all_names = [f'`{display_invoke}`']
        field_title_name = display_invoke
    else:
        all_names = [f'`!{cmd_name}`']
        if cmd_info.get('aliases'):
            display_aliases = filter_layout_aliases(cmd_name, cmd_info['aliases'])
            all_names.extend([f'`!{a}`' for a in display_aliases])
        field_title_name = f'!{cmd_name}'
    names = ', '.join(all_names)
    if cmd_info.get('owner_only', False):
        access = ""
    elif cmd_info.get('moderator_only', False):
        access = ""
    else:
        access = ""
    text = f"{names}\n{access}\n*{cmd_info['description']}*\n**:** {cmd_info['usage']}"
    if len(text) > MAX_FIELD_VALUE_LEN:
        text = text[:MAX_FIELD_VALUE_LEN - 3] + '...'
    if len(field_title_name) > MAX_FIELD_NAME_LEN:
        field_title_name = field_title_name[:MAX_FIELD_NAME_LEN - 3] + '...'
    return field_title_name, text


def _build_category_embeds(
    title: str,
    description: str,
    color: discord.Color,
    fields: list[tuple[str, str]],
) -> list[discord.Embed]:
    """Splits the fields into several embeds that each fit those limits, because one category can exceed Discord's field and character limits."""
    if not fields:
        return []

    embeds: list[discord.Embed] = []
    chunk: list[tuple[str, str]] = []
    part = 1

    def current_title() -> str:
        """Returns the title, with the part number from the second embed on, because a split category needs a part number on every embed after the first."""
        return title if part == 1 else f'{title} ({part})'

    def current_description() -> str | None:
        """Returns that description for part 1 and nothing after, because the category description belongs on the first embed only."""
        return description if part == 1 else None

    def chunk_overhead() -> int:
        """Returns that overhead for the embed currently being filled, because the character budget has to count the title and description before the fields."""
        desc = current_description() or ''
        return len(current_title()) + len(desc)

    def flush() -> None:
        """Appends the current fields as an embed and starts the next part, because a full chunk has to become an embed before the next fields start."""
        nonlocal chunk, part
        if not chunk:
            return
        embed = discord.Embed(
            title=current_title(),
            color=color,
            description=current_description(),
        )
        for field_title, value in chunk:
            embed.add_field(name=field_title, value=value, inline=False)
        embeds.append(embed)
        part += 1
        chunk = []

    chunk_chars = chunk_overhead()
    for field_title, value in fields:
        field_cost = len(field_title) + len(value)
        would_overflow = (
            len(chunk) >= MAX_FIELDS_PER_EMBED
            or chunk_chars + field_cost > MAX_CHARS_PER_MESSAGE
        )
        if would_overflow and chunk:
            flush()
            chunk_chars = chunk_overhead()
        chunk.append((field_title, value))
        chunk_chars += field_cost

    flush()
    return embeds


class CommandsListBuildMixin:
    def _build_embeds(self) -> list[discord.Embed]:
        """Builds embeds for everyone, moderators, and the owner, because the channel shows commands split by who may use them."""
        all_commands = get_all_commands()

        everyone = []
        moderator = []
        owner = []

        for cmd_name, cmd_info in all_commands.items():
            field_title, value = _format_command_short(cmd_name, cmd_info)
            if cmd_info.get('owner_only', False):
                owner.append((field_title, value))
            elif cmd_info.get('moderator_only', False):
                moderator.append((field_title, value))
            else:
                everyone.append((field_title, value))

        embeds: list[discord.Embed] = []
        embeds.extend(
            _build_category_embeds(
                "",
                "",
                discord.Color.green(),
                everyone,
            )
        )
        embeds.extend(
            _build_category_embeds(
                "",
                "",
                discord.Color.gold(),
                moderator,
            )
        )
        embeds.extend(
            _build_category_embeds(
                "",
                "",
                discord.Color.red(),
                owner,
            )
        )
        return embeds


class CommandsList(CommandsListBuildMixin, commands.Cog):
    def __init__(self, bot):
        """Stores the bot, because the list cog needs the bot to find the commands channel."""
        self.bot = bot

    async def refresh_panel(self) -> None:
        """Publishes the panel with force on, because a change in the command set has to republish the list immediately."""
        await self._publish_panel(force=True)

    async def _publish_panel(self, *, force: bool = False) -> None:
        """Posts the embeds through the panel sync, because the commands channel should hold one current copy of the full list."""
        if not CHANNEL_COMMANDS_ID:
            return
        channel = self.bot.get_channel(CHANNEL_COMMANDS_ID)
        if not channel or not isinstance(channel, discord.TextChannel):
            return
        embeds = self._build_embeds()
        if not embeds:
            return
        specs = [PanelMessageSpec(embed=embed) for embed in embeds]
        try:
            await ensure_channel_panel(
                bot=self.bot,
                panel_key='commands_list',
                channel=channel,
                specs=specs,
                label='Commands',
                force=force,
                await_now=force,
            )
        except Exception as exc:
            print(f'CommandsList sync error: {exc}')

    @commands.Cog.listener()
    async def on_ready(self):
        """Publishes that panel, because the full command list has to be in its channel when the bot comes online."""
        await self._publish_panel()


async def setup(bot):
    """Adds the CommandsList cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(CommandsList(bot))
