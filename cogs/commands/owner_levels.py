# Gives the owner the commands that set xp, level, and coins, because owner level and coin commands can rewrite anyone's progress, so they stay out of the everyday command file.

import sys
import discord
from discord.ext import commands
from utils.commands_registry import is_owner
from utils.communication_levels import sync_communication_level_role
from utils.database import db
from utils.items import ITEMS_BY_RARITY, RARITIES, RarityKey, roll_item_of_rarity
from utils.keyboard_layout import command_aliases
from utils.messages import *
from utils.random_utils import randint

class OwnerLevelsMixin:

    @commands.command(name='setlevel', aliases=command_aliases('setlevel', 'stl', '??????????', exclude='setlevel'))
    async def setlevel_command(self, ctx, *args):
        """Sets that member's xp to 0 at the given level and syncs the level role, because the owner sometimes has to place a member on a specific chat level."""
        if not is_owner(ctx.author):
            await self._owner_reply(ctx, ERROR_NOT_MODERATOR)
            return

        if len(args) < 1 or len(args) > 2:
            await self._owner_reply(ctx, SETLEVEL_USAGE)
            return

        member = None
        level = None

        if len(args) == 2:
            try:
                member = await commands.MemberConverter().convert(ctx, args[0])
                level = int(args[1])
            except (commands.BadArgument, ValueError):
                await self._owner_reply(ctx, SETLEVEL_USAGE)
                return
        else:
            member = ctx.author
            try:
                level = int(args[0])
            except ValueError:
                await self._owner_reply(ctx, SETLEVEL_USAGE)
                return

        if level < 1:
            await self._owner_reply(ctx, SETLEVEL_ERROR_INVALID_LEVEL)
            return

        try:
            user_data = await db.get_user_data(member.id)
            if not user_data:
                await db.create_user(member.id)
            await db.update_user_xp(member.id, 0, level)
            if isinstance(member, discord.Member):
                await sync_communication_level_role(member, level)

            await self._owner_reply(ctx, SETLEVEL_SUCCESS.format(
                user=member.mention,
                type="",
                level=level,
                xp=0
            ))
        except Exception as e:
            print(f'Setlevel command error: {e}', file=sys.stderr)
            await self._owner_reply(ctx, SETLEVEL_ERROR_DB)

    @commands.command(name='setmoney', aliases=command_aliases('setmoney', 'smn', '???????', '??????????????', exclude='setmoney'))
    async def setmoney_command(self, ctx, *args):
        """Stores that coin count for the member, because the owner sometimes has to set a member's coin balance directly."""
        if not is_owner(ctx.author):
            await self._owner_reply(ctx, ERROR_NOT_MODERATOR)
            return

        if len(args) < 1 or len(args) > 2:
            await self._owner_reply(ctx, SETMONEY_USAGE)
            return

        member = None
        coins = None

        if len(args) == 2:
            try:
                member = await commands.MemberConverter().convert(ctx, args[0])
                coins = int(args[1])
            except (commands.BadArgument, ValueError):
                await self._owner_reply(ctx, SETMONEY_USAGE)
                return
        else:
            member = ctx.author
            try:
                coins = int(args[0])
            except ValueError:
                await self._owner_reply(ctx, SETMONEY_USAGE)
                return

        if coins < 0:
            await self._owner_reply(ctx, SETMONEY_ERROR_INVALID)
            return

        try:
            await db.set_coins(member.id, coins)
            await self._owner_reply(ctx, SETMONEY_SUCCESS.format(
                user=member.mention,
                coins=coins,
            ))
        except Exception as e:
            print(f'Setmoney command error: {e}', file=sys.stderr)
            await self._owner_reply(ctx, SETMONEY_ERROR_DB)
