# This is the command mixin that starts a loot roll, because the !loot command wording and checks should stay out of the paid and free roll math.

from __future__ import annotations

import discord
from discord.ext import commands

from utils.keyboard_layout import command_aliases
from utils.messages import INVENTORY_GUILD_ONLY
from utils.settings import COMMAND_COOLDOWN
from utils.temp_messages import send_temp_message


class LootCommandsMixin:
    @commands.command(
        name='loot',
        aliases=command_aliases('loot', 'l', 'lt', 'лут', exclude='loot'),
    )
    @commands.cooldown(1, COMMAND_COOLDOWN, commands.BucketType.user)
    async def loot_command(self, ctx: commands.Context, amount: str = None):
        """Starts a loot roll for the author with the typed amount, because members open paid loot with the prefix command."""
        await self._execute_loot(ctx, ctx.author, amount)

    async def _loot_slash(
        self,
        interaction: discord.Interaction,
        количество: str | None = None,
    ):
        """Starts a loot roll for the slash user, because paid loot is also a slash command."""
        await self._execute_loot(interaction, interaction.user, количество)

    @commands.command(
        name='inventory',
        aliases=command_aliases(
            'inventory', 'inv', 'i', 'инвентарь', 'инв',
            'money', 'mny', 'монеты', 'деньги', 'мани',
            'sell', 'sll', 'продать', 'продажа',
            'gift', 'gft', 'подарок', 'подарить',
            'craft', 'k', 'crft', 'крафт',
            exclude='inventory',
        ),
    )
    @commands.cooldown(1, COMMAND_COOLDOWN, commands.BucketType.user)
    async def inventory_command(self, ctx: commands.Context, *_args):
        """Opens the inventory for the author when they are in a server, because inventory, coins, sell, gift, and craft share one prefix entry."""
        if ctx.guild is None or not isinstance(ctx.author, discord.Member):
            await send_temp_message(ctx, INVENTORY_GUILD_ONLY)
            return
        await self._execute_inventory(ctx, ctx.author)

    async def _inventory_slash(self, interaction: discord.Interaction):
        """Opens the inventory for the slash user when they are in a server, because the same inventory is a slash command."""
        if interaction.guild is None or not isinstance(interaction.user, discord.Member):
            await send_temp_message(interaction, INVENTORY_GUILD_ONLY)
            return
        await self._execute_inventory(interaction, interaction.user)
