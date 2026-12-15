# Builds the rarity and item buttons for a sale, because selling is a series of clicks, and Discord needs a view object to receive them.

from __future__ import annotations

from typing import TYPE_CHECKING

import discord

from utils.database import db
from utils.economy_gates import format_channels_message, is_economy_channel, reject_if_not_duelist
from utils.items import RARITIES, RARITY_ORDER, RarityKey, get_item
from utils.messages import (
    INVENTORY_CRAFT_BUTTON,
    INVENTORY_GIFT_BUTTON,
    INVENTORY_SELL_BUTTON,
    INVENTORY_SELL_CANCELLED,
    INVENTORY_SELL_EMPTY,
    INVENTORY_SELL_EMPTY_RARITY,
    INVENTORY_SELL_NOT_OWNER,
    INVENTORY_SELL_SELECT_ITEM,
    INVENTORY_SELL_WRONG_CHANNEL,
)
from utils.settings import INV_RESULT_DELETE_AFTER

from .config import (
    BULK_SELL_RARITIES,
    SELECT_SELL_RARITIES,
    SELL_ALL_BUTTON_EMOJI,
    SELL_ALL_BUTTON_LABEL,
    SELL_ALL_VALUE,
    SELL_CANCEL_VALUE,
    SELL_RARITY_BUTTON_LABELS,
)
from .helpers import (
    _filter_groups_by_rarity,
    _finish_inventory_step,
    _inventory_rarities_present,
    _tag_user,
)

if TYPE_CHECKING:
    from .loot import Loot


class SellItemSelect(discord.ui.Select):
    def __init__(self, cog: Loot, owner_id: int, groups: list[dict], rarity: RarityKey):
        self.cog, self.owner_id = cog, owner_id
        options = []
        for group in groups[:24]:
            item = get_item(group['item_id'])
            name = item.name if item else group['item_id']
            rarity_def = RARITIES[item.rarity] if item else None
            option_kwargs = {
                'label': f'{name} ×{group["count"]}'[:100],
                'value': group['item_id'],
                'description': f' 1 . · ~{group["avg_price"]} '[:100],
            }
            if rarity_def is not None:
                option_kwargs['emoji'] = rarity_def.emoji
            options.append(discord.SelectOption(**option_kwargs))
        # Cancel row in this menu. Write the label in the quotes.
        # The if under it exists because Discord rejects an option with an empty label, so a blank label leaves the row out.
        cancel_label = ""
        if cancel_label:
            options.append(discord.SelectOption(
                label=cancel_label, value=SELL_CANCEL_VALUE,
                description="",  # Short hint under the cancel option. A blank hint is omitted.
            ))
        super().__init__(
            placeholder=f'{RARITIES[rarity].emoji} {INVENTORY_SELL_SELECT_ITEM}',
            min_values=1, max_values=1, options=options,
        )

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(INVENTORY_SELL_NOT_OWNER, ephemeral=True)
            return
        choice, view = self.values[0], self.view
        if view is not None:
            for child in view.children:
                child.disabled = True
            view.stop()
        if choice == SELL_CANCEL_VALUE:
            await _finish_inventory_step(
                interaction, INVENTORY_SELL_CANCELLED, delete_after=30,
            )
            return
        if not is_economy_channel(interaction.channel):
            await _finish_inventory_step(
                interaction, format_channels_message(INVENTORY_SELL_WRONG_CHANNEL),
            )
            return
        await self.cog._finalize_item_sale(interaction, choice, quantity=1)


class SellItemView(discord.ui.View):
    def __init__(self, cog: Loot, owner_id: int, groups: list[dict], rarity: RarityKey):
        super().__init__(timeout=120)
        self.add_item(SellItemSelect(cog, owner_id, groups, rarity))


class InventoryActionsView(discord.ui.View):
    def __init__(self, cog: Loot, owner_id: int):
        super().__init__(timeout=float(INV_RESULT_DELETE_AFTER))
        self.cog = cog
        self.owner_id = owner_id

    async def _owner_ok(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(INVENTORY_SELL_NOT_OWNER, ephemeral=True)
            return False
        if await reject_if_not_duelist(interaction, interaction.user):
            return False
        return True

    @discord.ui.button(
        label=INVENTORY_SELL_BUTTON,
        emoji='💰',
        style=discord.ButtonStyle.danger,
    )
    async def sell(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not await self._owner_ok(interaction):
            return
        rows = await db.get_user_inventory(self.owner_id)
        if not rows:
            await interaction.response.send_message(INVENTORY_SELL_EMPTY, ephemeral=True)
            return
        await self.cog._reply_sell_picker(interaction, rows, reference=interaction.message)

    @discord.ui.button(
        label=INVENTORY_GIFT_BUTTON,
        emoji='🎁',
        style=discord.ButtonStyle.primary,
    )
    async def gift(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not await self._owner_ok(interaction):
            return
        rows = await db.get_user_inventory(self.owner_id)
        rarities = _inventory_rarities_present(rows) if rows else []
        gift_rarities = [key for key in ('legendary', 'chromatic') if key in rarities]
        await self.cog._reply_gift_picker(
            interaction,
            gift_rarities,
            reference=interaction.message,
        )

    @discord.ui.button(
        label=INVENTORY_CRAFT_BUTTON,
        emoji='⚒️',
        style=discord.ButtonStyle.success,
    )
    async def craft(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not await self._owner_ok(interaction):
            return
        await self.cog._reply_craft_picker(interaction, reference=interaction.message)


def _disable_view(view: discord.ui.View | None) -> None:
    if view is None:
        return
    for child in view.children:
        child.disabled = True
    view.stop()


class SellRarityButton(discord.ui.Button):
    def __init__(
        self,
        cog: Loot,
        owner_id: int,
        *,
        value: str,
        label: str,
        emoji: str | None,
        row: int,
        style: discord.ButtonStyle = discord.ButtonStyle.secondary,
    ):
        super().__init__(label=(label or "").strip() or None, emoji=emoji, style=style, row=row)
        self.cog = cog
        self.owner_id = owner_id
        self.value = value

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(INVENTORY_SELL_NOT_OWNER, ephemeral=True)
            return
        choice, view = self.value, self.view
        if choice in SELECT_SELL_RARITIES:
            rows = await db.get_user_inventory(self.owner_id)
            groups = _filter_groups_by_rarity(rows, choice)
            rarity_def = RARITIES[choice]
            rarity_label = f'{rarity_def.name_ru} ({rarity_def.name_en})'
            if not groups:
                _disable_view(view)
                await interaction.response.edit_message(
                    content=_tag_user(
                        interaction.user,
                        INVENTORY_SELL_EMPTY_RARITY.format(rarity=rarity_label),
                    ),
                    view=view,
                )
                return
            if view is not None:
                view.stop()
            await interaction.response.edit_message(
                content=_tag_user(interaction.user, INVENTORY_SELL_SELECT_ITEM),
                view=SellItemView(self.cog, self.owner_id, groups, choice),
            )
            return
        if choice == SELL_ALL_VALUE:
            await self.cog._finalize_bulk_sale(interaction, sell_all_bulk=True)
            return
        await self.cog._execute_sell_choice(interaction, choice)


class SellRarityView(discord.ui.View):
    def __init__(self, cog: Loot, owner_id: int, rarities: list[RarityKey]):
        super().__init__(timeout=120)
        index = 0
        for rarity in RARITY_ORDER:
            if rarity not in rarities:
                continue
            rarity_def = RARITIES[rarity]
            self.add_item(SellRarityButton(
                cog,
                owner_id,
                value=rarity,
                label=SELL_RARITY_BUTTON_LABELS[rarity],
                emoji=rarity_def.emoji,
                row=index // 5,
            ))
            index += 1
        if any(rarity in BULK_SELL_RARITIES for rarity in rarities):
            self.add_item(SellRarityButton(
                cog,
                owner_id,
                value=SELL_ALL_VALUE,
                label=SELL_ALL_BUTTON_LABEL,
                emoji=SELL_ALL_BUTTON_EMOJI,
                row=index // 5,
                style=discord.ButtonStyle.primary,
            ))
