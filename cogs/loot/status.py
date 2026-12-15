# Claims the AFK travel payout and shows the status picture, because status income is computed from time on the server, which is a different clock from loot rolls.

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import discord
from discord.ext import commands

from utils.afk_status import calculate_afk_claim, pick_status_flavor, status_embed_color, status_image_path
from utils.database import db
from utils.economy_gates import reject_if_not_duelist
from ids import ROLE_INTERESTS_DUELIST_ID
from utils.keyboard_layout import command_aliases
from utils.messages import (
    STATUS_EMBED_COINS,
    STATUS_EMBED_LOSS,
    STATUS_EMBED_PVP,
    STATUS_EMBED_RIVAL,
    STATUS_EMBED_RIVAL_NONE,
    STATUS_EMBED_TITLE,
    STATUS_FIELD_EARNED,
    STATUS_FIELD_MONSTERS,
    STATUS_FIELD_PVP,
    STATUS_FIELD_RIVAL,
    STATUS_FOOTER,
    STATUS_GUILD_ONLY,
)
from utils.settings import STATUS_RESULT_DELETE_AFTER
from utils.temp_messages import send_deleting_message, send_temp_message


class StatusMixin:
    @commands.Cog.listener('on_ready')
    async def _seed_duelist_afk_clocks(self) -> None:
        for guild in self.bot.guilds:
            role = guild.get_role(ROLE_INTERESTS_DUELIST_ID)
            if role is None:
                continue
            for member in role.members:
                if member.bot:
                    continue
                try:
                    await db.start_afk_clock_if_idle(member.id)
                except Exception as exc:
                    print(f'AFK clock seed failed ({member.id}): {exc}')

    @commands.Cog.listener()
    async def on_member_update(self, before: discord.Member, after: discord.Member) -> None:
        before_ids = {role.id for role in before.roles}
        after_ids = {role.id for role in after.roles}
        if ROLE_INTERESTS_DUELIST_ID in after_ids and ROLE_INTERESTS_DUELIST_ID not in before_ids:
            try:
                await db.start_afk_clock_if_idle(after.id)
            except Exception as exc:
                print(f'AFK clock on role failed ({after.id}): {exc}')

    @commands.command(
        name='status',
        aliases=command_aliases('status', 'sts', 'статус', exclude='status'),
    )
    async def status_command(self, ctx: commands.Context):
        await self._execute_status(ctx, ctx.author)

    async def _status_slash(self, interaction: discord.Interaction):
        await self._execute_status(interaction, interaction.user)

    async def _execute_status(self, target, user: discord.abc.User) -> None:
        guild = getattr(target, 'guild', None)
        if guild is None or not isinstance(user, discord.Member):
            await send_temp_message(target, STATUS_GUILD_ONLY)
            return
        if await reject_if_not_duelist(target, user):
            return
        try:
            row = await db.get_afk_status_row(user.id)
            item_counts = await db.get_user_item_counts(user.id)
            danger_level = await db.get_danger_level(user.id)
            rival_id = await db.get_top_duel_rival_id(user.id)
        except Exception as exc:
            print(f'Status fetch failed ({user.id}): {exc}')
            await send_temp_message(target, "")
            return
        now = datetime.now(timezone.utc)
        claim = calculate_afk_claim(
            now=now,
            last_status_at=row.get('last_status_at'),
            pending_pvp=int(row.get('pending_pvp_losses') or 0),
            item_counts=item_counts or {},
            danger_level=danger_level,
            current_image=row.get('status_image_name'),
            last_image_at=row.get('last_status_image_at'),
            rival_id=rival_id,
        )
        try:
            await db.apply_afk_claim(
                user.id,
                credited=claim.credited,
                pending_left=claim.pending_left,
                image_name=claim.image_name,
            )
        except Exception as exc:
            print(f'Status claim failed ({user.id}): {exc}')
            await send_temp_message(target, "")
            return
        rival_name = STATUS_EMBED_RIVAL_NONE
        if claim.rival_id:
            rival = guild.get_member(claim.rival_id)
            rival_name = STATUS_EMBED_RIVAL.format(
                name=rival.display_name if rival is not None else f' {claim.rival_id}',
            )
        embed = discord.Embed(
            title=STATUS_EMBED_TITLE,
            description=pick_status_flavor(claim.image_name),
            color=status_embed_color(claim.image_name),
        )
        embed.add_field(
            name=STATUS_FIELD_EARNED,
            value=STATUS_EMBED_COINS.format(amount=claim.credited),
            inline=True,
        )
        embed.add_field(
            name=STATUS_FIELD_MONSTERS,
            value=STATUS_EMBED_LOSS.format(amount=claim.monster_loss),
            inline=True,
        )
        embed.add_field(
            name=STATUS_FIELD_PVP,
            value=STATUS_EMBED_PVP.format(amount=claim.pvp_loss),
            inline=True,
        )
        embed.add_field(name=STATUS_FIELD_RIVAL, value=rival_name, inline=False)
        embed.set_footer(text=STATUS_FOOTER.format(ticks=claim.ticks, cap=claim.cap))
        image_file = None
        image_path = Path(__file__).resolve().parents[2] / status_image_path(claim.image_name)
        if image_path.exists():
            image_file = discord.File(image_path, filename=image_path.name)
            embed.set_image(url=f'attachment://{image_path.name}')
        await send_deleting_message(
            target,
            embed=embed,
            file=image_file,
            delay=STATUS_RESULT_DELETE_AFTER,
        )
