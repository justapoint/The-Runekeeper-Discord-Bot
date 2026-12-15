# Sends the profile embed, because the !profile command is the member-facing part of stats and stays out of the collector.

from __future__ import annotations

import traceback

import discord
from discord.ext import commands

from cogs.levelup.views import DangerRankUpView
from cogs.levels.rank_card import build_rank_card
from utils.database import db
from utils.economy_gates import has_duelist_role
from utils.keyboard_layout import command_aliases
from utils.messages import GUEST_BOOK_NEED_INTRO, STATS_GUILD_ONLY
from utils.settings import STATS_RESULT_DELETE_AFTER
from utils.temp_messages import send_deleting_message, send_temp_message

from .embeds_stats import _build_stats_embed


class StatsCommandsMixin:
    async def _send_stats(self, target, member: discord.Member):
        user_data = await db.get_user_data(member.id)
        if not user_data:
            if isinstance(target, discord.Interaction):
                await target.response.send_message(GUEST_BOOK_NEED_INTRO, ephemeral=True)
            else:
                await send_temp_message(target, GUEST_BOOK_NEED_INTRO)
            return
        embed, danger_ready = await _build_stats_embed(member)
        viewer = target.user if isinstance(target, discord.Interaction) else target.author
        view = None
        if (
            danger_ready
            and viewer is not None
            and viewer.id == member.id
            and has_duelist_role(member)
        ):
            levelup_cog = self.bot.get_cog('LevelUp')
            if levelup_cog is not None:
                view = DangerRankUpView(levelup_cog, member.id)
        guild = getattr(member, 'guild', None) or getattr(target, 'guild', None)
        if guild is not None and not isinstance(member, discord.Member):
            cached = guild.get_member(member.id)
            if cached is not None:
                member = cached
        rank_file = None
        try:
            rank_file, rank_error = await build_rank_card(guild, member)
            if rank_file is None and rank_error:
                print(f'Stats rank card skipped: {rank_error}')
        except Exception:
            traceback.print_exc()

        if rank_file is not None:
            embed.set_image(url='attachment://levelcard.png')
            await send_deleting_message(
                target,
                embed=embed,
                file=rank_file,
                view=view,
                delay=STATS_RESULT_DELETE_AFTER,
            )
            return

        await send_deleting_message(
            target,
            embed=embed,
            view=view,
            delay=STATS_RESULT_DELETE_AFTER,
        )

    @commands.command(
        name='profile',
        aliases=command_aliases(
            'profile', 'prof', 'prf', 'профиль',
            'stats', 'stt', 'стата', 'статистика',
            'rank', 'rnk', 'уровень', 'ранг',
            exclude='profile',
        ),
    )
    async def stats_command(self, ctx, member: discord.Member = None):
        if not ctx.guild:
            await send_temp_message(ctx, STATS_GUILD_ONLY)
            return
        target_member = member or ctx.author
        await self._send_stats(ctx, target_member)

    async def _stats_slash(self, interaction: discord.Interaction, пользователь: discord.Member = None):
        if not interaction.guild:
            await interaction.response.send_message(STATS_GUILD_ONLY, ephemeral=True)
            return
        target_member = пользователь or interaction.user
        await self._send_stats(interaction, target_member)
