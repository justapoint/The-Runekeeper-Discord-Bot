# Builds that craft view, because crafting asks for a rarity and a quantity, which is a modal plus buttons.

from __future__ import annotations

from typing import TYPE_CHECKING

import discord

from utils.database import db
from utils.items import RARITIES, RarityKey, item_ids_for_rarity
from utils.messages import (
    CRAFT_QTY_INVALID,
    CRAFT_QTY_LABEL,
    CRAFT_QTY_MODAL_TITLE,
    CRAFT_QTY_PLACEHOLDER,
    INVENTORY_SELL_NOT_OWNER,
)
from utils.settings import LOOT_CRAFT_COST

from .config import CRAFTABLE_RARITIES, SELL_RARITY_BUTTON_LABELS
from .craft import craft_source_rarity, parse_craft_quantity

if TYPE_CHECKING:
    from .loot import Loot


class CraftQtyModal(discord.ui.Modal):
    def __init__(self, cog: Loot, owner_id: int, rarity: RarityKey):
        super().__init__(title=CRAFT_QTY_MODAL_TITLE)
        self.cog = cog
        self.owner_id = owner_id
        self.rarity = rarity
        self.qty_input = discord.ui.TextInput(
            label=CRAFT_QTY_LABEL,
            placeholder=CRAFT_QTY_PLACEHOLDER,
            min_length=1,
            max_length=12,
            required=True,
            style=discord.TextStyle.short,
        )
        self.add_item(self.qty_input)

    async def on_submit(self, interaction: discord.Interaction):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(INVENTORY_SELL_NOT_OWNER, ephemeral=True)
            return
        source = craft_source_rarity(self.rarity)
        cost_each = int(LOOT_CRAFT_COST.get(self.rarity, 0))
        have = 0
        if source is not None and cost_each > 0:
            try:
                have = await db.count_inventory_by_item_ids(
                    self.owner_id, item_ids_for_rarity(source),
                )
            except Exception as exc:
                print(f'Craft inventory count failed for {self.owner_id}: {exc}')
        max_attempts = have // cost_each if cost_each else 0
        attempts = parse_craft_quantity(str(self.qty_input.value), max_attempts)
        if attempts is None:
            await interaction.response.send_message(CRAFT_QTY_INVALID, ephemeral=True)
            return
        await self.cog._execute_craft(interaction, self.rarity, attempts)


class CraftRarityButton(discord.ui.Button):
    def __init__(self, cog: Loot, owner_id: int, rarity: RarityKey, row: int):
        rarity_def = RARITIES[rarity]
        super().__init__(
            label=(SELL_RARITY_BUTTON_LABELS[rarity] or "").strip() or None,
            emoji=rarity_def.emoji,
            style=discord.ButtonStyle.secondary,
            row=row,
        )
        self.cog = cog
        self.owner_id = owner_id
        self.rarity = rarity

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(INVENTORY_SELL_NOT_OWNER, ephemeral=True)
            return
        source = craft_source_rarity(self.rarity)
        cost_each = int(LOOT_CRAFT_COST.get(self.rarity, 0))
        have = 0
        if source is not None and cost_each > 0:
            try:
                have = await db.count_inventory_by_item_ids(
                    self.owner_id, item_ids_for_rarity(source),
                )
            except Exception as exc:
                print(f'Craft inventory count failed for {self.owner_id}: {exc}')
        max_attempts = have // cost_each if cost_each else 0
        if max_attempts <= 0:
            await self.cog._execute_craft(interaction, self.rarity, 0)
            return
        await interaction.response.send_modal(
            CraftQtyModal(self.cog, self.owner_id, self.rarity),
        )


class CraftRarityView(discord.ui.View):
    def __init__(self, cog: Loot, owner_id: int):
        super().__init__(timeout=120)
        for index, rarity in enumerate(CRAFTABLE_RARITIES):
            self.add_item(CraftRarityButton(cog, owner_id, rarity, row=index // 5))
