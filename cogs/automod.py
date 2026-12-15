# Counts messages per member inside a time window and applies the timeout when the count is too high, because a burst of messages should time the author out before a person has to notice.

# Automod cog: anti-spam.

import discord
from discord.ext import commands
from datetime import datetime, timezone, timedelta
from ids import CHANNEL_CHECK_ID, MODERATOR_ROLE_ID
from utils.settings import (
    AUTOMOD_MESSAGE_LIMIT,
    AUTOMOD_WINDOW_SECONDS,
    AUTOMOD_TIMEOUT_MINUTES,
)
from utils.messages import (
    AUTOMOD_EMBED_TITLE,
    AUTOMOD_EMBED_FIELD_USER,
    AUTOMOD_EMBED_FIELD_USER_ID,
    AUTOMOD_EMBED_FIELD_NICK,
    AUTOMOD_EMBED_FIELD_MESSAGES_COUNT,
    AUTOMOD_EMBED_FIELD_ACTION,
    AUTOMOD_EMBED_ACTION_TIMEOUT,
    AUTOMOD_EMBED_FOOTER,
    AUTOMOD_COMMAND_ON,
    AUTOMOD_COMMAND_OFF,
    AUTOMOD_COMMAND_ERROR_NOT_MODERATOR,
    AUTOMOD_COMMAND_ERROR_ARGUMENT,
    AUTOMOD_COMMAND_ALREADY_ON,
    AUTOMOD_COMMAND_ALREADY_OFF,
    AUTOMOD_COMMAND_STATUS,
    AUTOMOD_STATUS_ENABLED,
    AUTOMOD_STATUS_DISABLED,
)
from utils.temp_messages import send_temp_message
from utils.keyboard_layout import command_aliases, token_in
from utils.database import db
from utils.commands_registry import can_use_command


# Message history per guild: guild_id -> { user_id: [(timestamp, channel_id, message_id), ...] }.
_message_data = {}


def _is_exempt(author, guild: discord.Guild) -> bool:
    """Returns True when this author should skip automod, because bots, the server owner, and moderators are outside the spam check."""
    if not author or author.bot:
        return True
    if guild.owner_id == author.id:
        return True
    if MODERATOR_ROLE_ID:
        role = guild.get_role(MODERATOR_ROLE_ID)
        if role:
            member = author if isinstance(author, discord.Member) else guild.get_member(author.id)
            if member and role in member.roles:
                return True
    return False


def _clean_old(entries: list, window_seconds: int) -> list:
    """Returns only the entries from the last window_seconds, because spam is counted inside a time window, so older hits have to drop off."""
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(seconds=window_seconds)
    return [(t, ch_id, msg_id) for t, ch_id, msg_id in entries if t >= cutoff]


class AutomodHandlersMixin:

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        """Records the message and acts when the count inside the window is too high, because spam is detected from how fast one member sends messages."""
        if not message.guild or not message.author:
            return
        if _is_exempt(message.author, message.guild):
            return
        enabled = await db.get_automod_enabled()
        if not enabled:
            return
        guild_id = message.guild.id
        user_id = message.author.id
        now = datetime.now(timezone.utc)
        if guild_id not in _message_data:
            _message_data[guild_id] = {}
        if user_id not in _message_data[guild_id]:
            _message_data[guild_id][user_id] = []
        entries = _message_data[guild_id][user_id]
        entries.append((now, message.channel.id, message.id))
        entries = _clean_old(entries, AUTOMOD_WINDOW_SECONDS)
        _message_data[guild_id][user_id] = entries
        if len(entries) < AUTOMOD_MESSAGE_LIMIT:
            return
        member = message.author
        if not isinstance(member, discord.Member):
            member = message.guild.get_member(message.author.id)
        if not member:
            return
        until = now + timedelta(minutes=AUTOMOD_TIMEOUT_MINUTES)
        try:
            # Audit-log note for the timeout. Write it inside reason="". A blank note is allowed.
            await member.timeout(until, reason="")
        except discord.Forbidden:
            pass
        except Exception:
            pass
        ids_to_delete = [(ch_id, msg_id) for _, ch_id, msg_id in entries]
        _message_data[guild_id][user_id] = []
        for ch_id, msg_id in ids_to_delete:
            try:
                ch = self.bot.get_channel(ch_id)
                if ch and isinstance(ch, discord.TextChannel):
                    msg = await ch.fetch_message(msg_id)
                    await msg.delete()
            except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                pass
            except Exception:
                pass
        channel_check = self.bot.get_channel(CHANNEL_CHECK_ID)
        if channel_check:
            embed = discord.Embed(title=AUTOMOD_EMBED_TITLE, color=discord.Color.red(), timestamp=now)
            embed.add_field(name=AUTOMOD_EMBED_FIELD_USER, value=member.mention, inline=True)
            embed.add_field(name=AUTOMOD_EMBED_FIELD_USER_ID, value=str(member.id), inline=True)
            embed.add_field(name=AUTOMOD_EMBED_FIELD_NICK, value=member.display_name or str(member), inline=True)
            embed.add_field(name=AUTOMOD_EMBED_FIELD_MESSAGES_COUNT, value=str(len(entries)), inline=False)
            embed.add_field(name=AUTOMOD_EMBED_FIELD_ACTION, value=AUTOMOD_EMBED_ACTION_TIMEOUT.format(minutes=AUTOMOD_TIMEOUT_MINUTES), inline=False)
            embed.set_footer(text=AUTOMOD_EMBED_FOOTER)
            try:
                await channel_check.send(embed=embed)
            except Exception:
                pass

    @commands.command(name='automod', aliases=command_aliases('automod', 'atm', 'автомод', 'автомодерация', exclude='automod'))
    async def automod_command(self, ctx, arg: str=None):
        """Shows the current state, or stores on or off from the argument, because moderators turn the spam check on and off without a restart."""
        if not ctx.guild:
            return
        if not can_use_command(ctx.author, 'automod'):
            await send_temp_message(ctx, AUTOMOD_COMMAND_ERROR_NOT_MODERATOR)
            return
        if arg is None:
            enabled = await db.get_automod_enabled()
            status = AUTOMOD_STATUS_ENABLED if enabled else AUTOMOD_STATUS_DISABLED
            await send_temp_message(ctx, AUTOMOD_COMMAND_STATUS.format(status=status))
            return
        if token_in(arg, 'on', 'вкл'):
            enable = True
        elif token_in(arg, 'off', 'выкл'):
            enable = False
        else:
            await send_temp_message(ctx, AUTOMOD_COMMAND_ERROR_ARGUMENT)
            return
        current = await db.get_automod_enabled()
        if enable and current:
            await send_temp_message(ctx, AUTOMOD_COMMAND_ALREADY_ON)
            return
        if not enable and (not current):
            await send_temp_message(ctx, AUTOMOD_COMMAND_ALREADY_OFF)
            return
        await db.set_automod_enabled(enable)
        if enable:
            await send_temp_message(ctx, AUTOMOD_COMMAND_ON)
        else:
            await send_temp_message(ctx, AUTOMOD_COMMAND_OFF)


class Automod(AutomodHandlersMixin, commands.Cog):
    def __init__(self, bot):
        """Stores the bot, because the cog needs the bot so the listener and the command can run."""
        self.bot = bot


async def setup(bot):
    """Adds the Automod cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(Automod(bot))
