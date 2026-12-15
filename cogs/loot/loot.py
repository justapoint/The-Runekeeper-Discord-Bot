# This is the cog main.py loads. Rolls, inventory, gifts, and the catalog are the mixins, because the economy commands are one cog, assembled from mixins so each action can stay in its own file.

from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from ids import CHANNEL_LOOT_CATALOG_ID
from utils.economy_gates import duels_enabled
from utils.panel_sync import PanelMessageSpec, ensure_channel_panel

from .catalog import build_catalog_messages
from .craft import CraftMixin
from .gift import GiftMixin
from .inventory import InventoryMixin
from .loot_commands import LootCommandsMixin
from .loot_free import LootFreeMixin
from .loot_paid import LootPaidMixin
from .sell import SellMixin
from .status import StatusMixin


class CatalogPanelMixin:
    @commands.Cog.listener()
    async def on_ready(self):
        """Posts the catalog messages into the catalog channel, because the item catalog should be sitting in its channel after a restart."""
        if not CHANNEL_LOOT_CATALOG_ID:
            print(
                ""
                ""
            )
            return
        print(f'Loot catalog:    {CHANNEL_LOOT_CATALOG_ID}')
        channel = self.bot.get_channel(CHANNEL_LOOT_CATALOG_ID)
        if channel is None:
            try:
                channel = await self.bot.fetch_channel(CHANNEL_LOOT_CATALOG_ID)
            except Exception:
                return
        if not isinstance(channel, discord.TextChannel):
            return
        try:
            specs = [
                PanelMessageSpec(content=msg_text)
                for msg_text in build_catalog_messages()
            ]
            if specs:
                await ensure_channel_panel(
                    bot=self.bot, panel_key='loot_catalog', channel=channel,
                    specs=specs, label='Loot catalog',
                )
        except discord.Forbidden:
            print("")
        except Exception:
            print(f'Loot catalog:    {channel.id}')


class Loot(
    LootCommandsMixin,
    StatusMixin,
    SellMixin,
    GiftMixin,
    CraftMixin,
    LootPaidMixin,
    LootFreeMixin,
    InventoryMixin,
    CatalogPanelMixin,
    commands.Cog,
):
    def __init__(self, bot):
        """Stores the bot and registers those commands when duels are on, because economy slash commands exist only while duels are unlocked."""
        self.bot = bot
        if duels_enabled():
            self.register_economy_slash()

    def register_economy_slash(self) -> None:
        """Adds any of those names that are not already on the tree, because loot, inventory, and status each have a slash name, including the translated ones."""
        specs = (
            ('loot', "", self._loot_slash),
            ('лут', "", self._loot_slash),
            ('inventory', "", self._inventory_slash),
            ('инвентарь', "", self._inventory_slash),
            ('money', "", self._inventory_slash),
            ('монеты', "", self._inventory_slash),
            ('мани', "", self._inventory_slash),
            ('sell', "", self._inventory_slash),
            ('продать', "", self._inventory_slash),
            ('gift', "", self._inventory_slash),
            ('подарок', "", self._inventory_slash),
            ('craft', "", self._inventory_slash),
            ('крафт', "", self._inventory_slash),
            ('status', "", self._status_slash),
            ('статус', "", self._status_slash),
        )
        for name, description, callback in specs:
            if self.bot.tree.get_command(name) is None:
                self.bot.tree.add_command(app_commands.Command(
                    name=name,
                    description=description,
                    callback=callback,
                ))


async def setup(bot):
    """Adds the Loot cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(Loot(bot))
