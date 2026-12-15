# Runs prefix commands, suggests a close name when the command is unknown, and answers command errors, because prefix commands, unknown-command replies, and command errors need one listener that sees every message.

import asyncio

import discord
from discord.ext import commands

from config import (
    COMMAND_PREFIX,
    GLOBAL_DUELS_LOCK_COMMAND_WORDS,
    GLOBAL_ECONOMY_WIPE_COMMAND_WORDS,
    GLOBAL_PURGE_COMMAND_WORDS,
)
from utils.command_suggestions import parse_prefix_command, suggest_commands
from utils.messages import (
    COMMAND_SUGGESTION_LINE,
    COMMAND_TYPO_HINT,
    COMMAND_UNKNOWN,
    COMMAND_UNKNOWN_WITH_SUGGESTIONS,
    ERROR_BAD_ARGUMENT,
    ERROR_COMMAND_ON_COOLDOWN,
    ERROR_GENERAL,
    ERROR_MISSING_REQUIRED_ARGUMENT,
)
from utils.settings import COMMAND_USAGE_HINT_DELAY
from utils.startup_queue import StartupCommandsBlocked
from utils.temp_messages import send_temp_message

from .events_typo_views import CommandMultiSuggestView, CommandTypoView, _safe_delete


class Events(commands.Cog):
    def __init__(self, bot):
        """Stores the bot and those reserved phrases, because owner protocols are typed as prefix text and must not be treated as unknown commands."""
        self.bot = bot
        self._reserved_invokes = {
            f"{COMMAND_PREFIX}{' '.join(GLOBAL_PURGE_COMMAND_WORDS)}".lower(),
            f"{COMMAND_PREFIX}{' '.join(GLOBAL_ECONOMY_WIPE_COMMAND_WORDS)}".lower(),
            f"{COMMAND_PREFIX}{' '.join(GLOBAL_DUELS_LOCK_COMMAND_WORDS)}".lower(),
        }

    @commands.Cog.listener()
    async def on_ready(self):
        """Prints the login and the guild count, because startup should show which account connected and how many servers it sees."""
        print(f'Ready | {self.bot.user} | Servers: {len(self.bot.guilds)}')

    @staticmethod
    def _reset_cooldown(ctx):
        """Clears the cooldown on this context, because a usage hint means the command did not really run, so the cooldown should not stick."""
        if ctx.command is not None:
            ctx.command.reset_cooldown(ctx)

    @staticmethod
    def _is_startup_block(error) -> bool:
        """Returns True when the error is the startup block, because during startup, ordinary members are blocked and that block is not an error to print."""
        return isinstance(error, StartupCommandsBlocked) or isinstance(getattr(error, 'original', None), StartupCommandsBlocked)

    def _is_reserved_owner_invoke(self, content: str) -> bool:
        """Returns True when the message is one of those phrases, because the purge, wipe, and duel-lock phrases are handled by their own cog."""
        return content.strip().lower() in self._reserved_invokes

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        """Ignores bots, reserved owner phrases, and real commands, then handles the unknown text, because an unknown prefix command should get a suggestion instead of silence."""
        if message.author.bot or not message.guild or not message.content.startswith(COMMAND_PREFIX):
            return
        if self._is_reserved_owner_invoke(message.content):
            return
        if (await self.bot.get_context(message)).command is None:
            await self._handle_unknown_prefix(message)

    async def _handle_unknown_prefix(self, message: discord.Message) -> None:
        """Replies with the closest commands, or a short unknown-command note, because a typo should offer the command the member likely meant."""
        parsed = parse_prefix_command(message.content)
        if parsed is None:
            return
        _spaces, typed_name, _args = parsed
        if not typed_name:
            return
        suggestions = suggest_commands(self.bot, typed_name, member=message.author)
        timeout = float(COMMAND_USAGE_HINT_DELAY)
        if not suggestions:
            try:
                hint = await message.reply(COMMAND_UNKNOWN, mention_author=False)
            except (discord.Forbidden, discord.HTTPException):
                return

            async def drop_unknown() -> None:
                """Waits, then deletes that hint, because the unknown-command note should not stay in the channel."""
                await asyncio.sleep(timeout)
                await _safe_delete(hint)

            asyncio.create_task(drop_unknown())
            return
        if len(suggestions) == 1:
            suggested = suggestions[0]
            view = CommandTypoView(self.bot, author_id=message.author.id, original=message, suggested_name=suggested, timeout=timeout)
            content = COMMAND_TYPO_HINT.format(command=suggested)
        else:
            lines = '\n'.join(COMMAND_SUGGESTION_LINE.format(prefix=COMMAND_PREFIX, command=name) for name in suggestions)
            view = CommandMultiSuggestView(self.bot, author_id=message.author.id, original=message, suggestions=suggestions, timeout=timeout)
            content = COMMAND_UNKNOWN_WITH_SUGGESTIONS.format(suggestions=lines)
        try:
            hint = await message.reply(content, view=view, mention_author=False)
        except (discord.Forbidden, discord.HTTPException):
            return
        view.hint_message = hint

    @commands.Cog.listener()
    async def on_command_error(self, ctx, error):
        """Sends the matching hint, or hands a locked duel back to the suggestion path, because bad arguments and cooldowns need a short reply, and a locked duel should look like an unknown command."""
        if isinstance(error, commands.CommandNotFound):
            return
        from utils.economy_gates import DuelsLocked
        raw = getattr(error, 'original', error)
        if isinstance(error, DuelsLocked) or isinstance(raw, DuelsLocked):
            await self._handle_unknown_prefix(ctx.message)
            return
        if self._is_startup_block(error):
            return
        if isinstance(error, commands.MissingRequiredArgument):
            self._reset_cooldown(ctx)
            await send_temp_message(ctx, ERROR_MISSING_REQUIRED_ARGUMENT, delay=COMMAND_USAGE_HINT_DELAY)
        elif isinstance(error, commands.BadArgument):
            self._reset_cooldown(ctx)
            await send_temp_message(ctx, ERROR_BAD_ARGUMENT, delay=COMMAND_USAGE_HINT_DELAY)
        elif isinstance(error, commands.CommandOnCooldown):
            await send_temp_message(ctx, ERROR_COMMAND_ON_COOLDOWN.format(seconds=error.retry_after))
        else:
            await send_temp_message(ctx, ERROR_GENERAL.format(error=error))


async def setup(bot):
    """Adds the Events cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(Events(bot))
