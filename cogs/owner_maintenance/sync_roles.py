# Walks members and puts the level role back in line with their xp, because level roles can drift after a restart, and fixing them for everyone is an owner action.

"""Owner command that puts level roles back in line."""

from __future__ import annotations

import asyncio

import discord
from discord.ext import commands

from ids import ROLE_INTERESTS_DUELIST_ID
from utils.communication_levels import sync_communication_level_role
from utils.database import db
from utils.items import ITEMS_BY_RARITY
from utils.keyboard_layout import command_aliases
from utils.messages import OWNER_ONLY_GUILD, OWNER_SYNC_DONE, OWNER_SYNC_STARTED
from utils.settings import OWNER_SYNC_DELAY_SECONDS
from utils.temp_messages import send_temp_message

from .global_ops import is_server_owner


class SyncRolesMixin:
    """Puts communication-level roles and the duelist role back in line."""

    @commands.command(
        name='syncroles',
        aliases=command_aliases(
            'syncroles', 'synclevels', 'slv', 'актуализация',
            exclude='syncroles',
        ),
    )
    async def syncroles_command(self, ctx):
        """Walks every stored member, syncs the level role, and grants duelist to members who hold a high-tier item, because level roles and the duelist role can drift from the database."""
        if not ctx.guild:
            await send_temp_message(ctx, OWNER_ONLY_GUILD)
            return
        if not is_server_owner(ctx.author):
            await send_temp_message(ctx, OWNER_ONLY_GUILD)
            return

        await ctx.send(OWNER_SYNC_STARTED)
        checked = 0
        on_server = 0
        updated = 0
        skipped = 0
        duelist_granted = 0

        high_tier_ids = [
            item.item_id
            for rarity in ('legendary', 'chromatic')
            for item in ITEMS_BY_RARITY.get(rarity, ())
        ]
        try:
            elite_user_ids = await db.get_user_ids_with_item_ids(high_tier_ids)
        except Exception as e:
            elite_user_ids = set()

        duelist_role = ctx.guild.get_role(ROLE_INTERESTS_DUELIST_ID)

        try:
            rows = await db.get_all_user_levels()
            for row in rows:
                checked += 1
                user_id = int(row['user_id'])
                level = int(row['level'])
                member = ctx.guild.get_member(user_id)
                if member is None:
                    skipped += 1
                    continue
                on_server += 1
                try:
                    before_roles = {role.id for role in member.roles}
                    await sync_communication_level_role(member, level)
                    member = ctx.guild.get_member(user_id) or member
                    after_roles = {role.id for role in member.roles}
                    if before_roles != after_roles:
                        updated += 1
                except (discord.Forbidden, discord.HTTPException) as e:
                    skipped += 1
                await asyncio.sleep(OWNER_SYNC_DELAY_SECONDS)

            from utils.economy_gates import duels_enabled
            if duelist_role is not None and duels_enabled():
                for user_id in elite_user_ids:
                    member = ctx.guild.get_member(user_id)
                    if member is None or member.bot:
                        continue
                    if duelist_role in member.roles:
                        continue
                    try:
                        await member.add_roles(
                            duelist_role,
                            reason="",  # Audit-log note for the role fix. Write the note in the quotes. A blank note is allowed.
                        )
                        duelist_granted += 1
                        from utils.database import db
                        try:
                            await db.start_afk_clock_if_idle(member.id)
                        except Exception as exc:
                            print(f'AFK clock on syncroles failed ({member.id}): {exc}')
                    except (discord.Forbidden, discord.HTTPException) as e:
                        skipped += 1
                    await asyncio.sleep(OWNER_SYNC_DELAY_SECONDS)
        except Exception as e:
            await ctx.send(f' : {e}')
            return

        await ctx.send(OWNER_SYNC_DONE.format(
            checked=checked,
            on_server=on_server,
            updated=updated,
            duelist_granted=duelist_granted,
            skipped=skipped,
        ))
