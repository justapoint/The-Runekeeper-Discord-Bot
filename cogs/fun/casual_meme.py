# Implements !meme and pastes avatars onto the template from utils/memes.py, because meme rendering waits on avatar downloads, so it stays out of the dice and ball code.

from __future__ import annotations
import discord
from discord.ext import commands
from utils.keyboard_layout import command_aliases
from utils.memes import list_meme_names, map_users_to_slots, render_meme, resolve_meme
from utils.messages import *
from utils.profile_settings import APPEAL_GENDER_UNKNOWN
from utils.random_utils import choice, randint
from utils.settings import COMMAND_COOLDOWN, COMMAND_USAGE_HINT_DELAY
from utils.temp_messages import send_temp_message


class MemeMixin:
    @staticmethod
    def _available_memes_text() -> str:
        """Returns those names as one comma-separated line, because an unknown meme name should list the names that do exist."""
        return ', '.join(list_meme_names())


    def _resolve_meme_other_user(
        self,
        ctx: commands.Context,
        member: discord.Member | None,
    ) -> discord.abc.User | None:
        """Returns that user when one is already on the message, because a meme can use a second person from the argument, a mention, or a reply."""
        if member is not None and member.id != ctx.author.id:
            return member

        for mentioned in ctx.message.mentions:
            if mentioned.id != ctx.author.id:
                return mentioned

        reference = ctx.message.reference
        if reference is None:
            return None

        resolved = reference.resolved
        if isinstance(resolved, discord.Message):
            author = resolved.author
            if isinstance(author, (discord.User, discord.Member)) and author.id != ctx.author.id:
                return author
        return None


    async def _resolve_meme_other_user_async(
        self,
        ctx: commands.Context,
        member: discord.Member | None,
    ) -> discord.abc.User | None:
        """Returns the other user, fetching the replied message when needed, because a reply target is sometimes not cached and has to be fetched."""
        other = self._resolve_meme_other_user(ctx, member)
        if other is not None:
            return other

        reference = ctx.message.reference
        if reference is None or reference.message_id is None:
            return None
        if not isinstance(ctx.channel, (discord.TextChannel, discord.Thread)):
            return None

        try:
            replied = await ctx.channel.fetch_message(reference.message_id)
        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
            return None

        if replied.author.id != ctx.author.id:
            return replied.author
        return None


    async def _execute_meme(
        self,
        target,
        caller: discord.abc.User,
        meme_name: str | None,
        other: discord.abc.User | None = None,
    ) -> bool:
        """Resolves the meme, builds the image with the caller and the other user, and sends it, because prefix and slash build the same picture."""
        if not meme_name or not meme_name.strip():
            self._reset_cooldown(target)
            await send_temp_message(
                target,
                MEME_ERROR_NO_NAME.format(memes=self._available_memes_text()),
                delay=COMMAND_USAGE_HINT_DELAY,
            )
            return False

        meme = resolve_meme(meme_name)
        if meme is None:
            self._reset_cooldown(target)
            await send_temp_message(
                target,
                MEME_ERROR_UNKNOWN.format(
                    name=meme_name.strip(),
                    memes=self._available_memes_text(),
                ),
                delay=COMMAND_USAGE_HINT_DELAY,
            )
            return False

        try:
            users_by_slot = map_users_to_slots(meme, caller, other)
            image_buffer = await render_meme(meme, users_by_slot)
        except Exception:
            self._reset_cooldown(target)
            await send_temp_message(
                target,
                MEME_ERROR_RENDER,
                delay=COMMAND_USAGE_HINT_DELAY,
            )
            return False

        file = discord.File(image_buffer, filename=f'{meme.key}.png')
        if isinstance(target, discord.Interaction):
            if target.response.is_done():
                await target.followup.send(file=file)
            else:
                await target.response.send_message(file=file)
            return True
        await target.reply(file=file)
        return True


    @commands.command(name='meme', aliases=command_aliases('meme', 'm', 'mem', 'мем', exclude='meme'))
    @commands.cooldown(1, COMMAND_COOLDOWN, commands.BucketType.user)
    async def meme_command(
        self,
        ctx: commands.Context,
        meme_name: str = None,
        member: discord.Member = None,
    ):
        """Finds the other user and builds that meme, because members ask for a meme by name with the prefix command."""
        other = await self._resolve_meme_other_user_async(ctx, member)
        await self._execute_meme(ctx, ctx.author, meme_name, other)


    async def _meme_slash(
        self,
        interaction: discord.Interaction,
        мем: str,
        пользователь: discord.Member = None,
    ):
        """Builds the meme for the slash user and the chosen member, because memes are also a slash command."""
        other = None
        if пользователь is not None and пользователь.id != interaction.user.id:
            other = пользователь
        await self._execute_meme(interaction, interaction.user, мем, other)

