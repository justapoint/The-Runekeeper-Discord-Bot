# Builds the item and rarity selects for a gift, because a gift asks which item to send, which is a select menu of its own.

from __future__ import annotations

from typing import TYPE_CHECKING

import discord

from utils.database import db
from utils.economy_gates import format_channels_message, is_economy_channel
from utils.items import RARITIES, RarityKey, get_item
from utils.messages import (
    GIFT_CANCELLED, GIFT_ERROR_EMPTY_RARITY, GIFT_NOT_OWNER, GIFT_SELECT_ITEM,
    GIFT_SELECT_RARITY, GIFT_WRONG_CHANNEL,
)

from .config import GIFT_CANCEL_VALUE, GIFT_SELECT_MAX_ITEMS
from .helpers import _filter_groups_by_rarity, _finish_inventory_step, _min_sell_prices, _tag_user

if TYPE_CHECKING:
    from .loot import Loot


class GiftItemSelect(discord.ui.Select):
    def __init__(
        self, cog: 'Loot', owner_id: int, receiver_id: int, receiver_mention: str,
        groups: list[dict], min_prices: dict[str, int], rarity: RarityKey | None = None,
    ):
        self.cog, self.owner_id, self.receiver_id = cog, owner_id, receiver_id
        options = []
        for group in groups[:GIFT_SELECT_MAX_ITEMS]:
            item = get_item(group['item_id'])
            rarity_def = RARITIES[item.rarity] if item else None
            option = {
                'label': f'{item.name if item else group["item_id"]} ×{group["count"]}'[:100],
                'value': group['item_id'],
                'description': f'1 . · {min_prices.get(group["item_id"], group["avg_price"])} '[:100],
            }
            if rarity_def is not None:
                option['emoji'] = rarity_def.emoji
            options.append(discord.SelectOption(**option))
        # Cancel row in this menu. Write the label in the quotes.
        # A blank label is left out on purpose: Discord rejects an option with an empty label.
        cancel_label = ""
        if cancel_label:
            # Short hint under the cancel option. A blank hint is omitted.
            options.append(discord.SelectOption(label=cancel_label, value=GIFT_CANCEL_VALUE, description=""))
        placeholder = GIFT_SELECT_ITEM.format(user=receiver_mention)
        if rarity is not None:
            placeholder = f'{RARITIES[rarity].emoji} {placeholder}'
        super().__init__(placeholder=placeholder[:150], min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(GIFT_NOT_OWNER, ephemeral=True)
            return
        choice, view = self.values[0], self.view
        if view is not None:
            for child in view.children:
                child.disabled = True
            view.stop()
        if choice == GIFT_CANCEL_VALUE:
            await _finish_inventory_step(
                interaction, GIFT_CANCELLED, delete_after=30,
            )
            return
        if not is_economy_channel(interaction.channel):
            await _finish_inventory_step(
                interaction, format_channels_message(GIFT_WRONG_CHANNEL),
            )
            return
        await self.cog._finalize_gift_item(interaction, self.receiver_id, choice)


class GiftItemView(discord.ui.View):
    def __init__(
        self, cog: 'Loot', owner_id: int, receiver_id: int, receiver_mention: str,
        groups: list[dict], min_prices: dict[str, int], rarity: RarityKey | None = None,
    ):
        super().__init__(timeout=120)
        self.add_item(GiftItemSelect(
            cog, owner_id, receiver_id, receiver_mention, groups, min_prices, rarity,
        ))


class GiftRaritySelect(discord.ui.Select):
    def __init__(
        self, cog: 'Loot', owner_id: int, receiver_id: int, receiver_mention: str,
        rarities: list[RarityKey],
    ):
        self.cog, self.owner_id, self.receiver_id = cog, owner_id, receiver_id
        self.receiver_mention = receiver_mention
        options = [
            discord.SelectOption(
                label=f'{RARITIES[key].name_ru} ({RARITIES[key].name_en})',
                value=key, emoji=RARITIES[key].emoji,
                description="",  # Short hint under the option. Write it here. A blank hint is omitted.
            )
            for key in rarities[:24]
        ]
        # Cancel row in this menu. Write the label in the quotes.
        # A blank label is left out on purpose: Discord rejects an option with an empty label.
        cancel_label = ""
        if cancel_label:
            options.append(discord.SelectOption(
                label=cancel_label, value=GIFT_CANCEL_VALUE,
                description="",  # Short hint under the cancel option. A blank hint is omitted.
            ))
        super().__init__(
            placeholder=GIFT_SELECT_RARITY.format(user=receiver_mention)[:150],
            min_values=1, max_values=1, options=options,
        )

    @staticmethod
    def _disable(view: discord.ui.View | None) -> None:
        if view is not None:
            for child in view.children:
                child.disabled = True
            view.stop()

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(GIFT_NOT_OWNER, ephemeral=True)
            return
        choice, view = self.values[0], self.view
        if choice == GIFT_CANCEL_VALUE:
            await _finish_inventory_step(
                interaction, GIFT_CANCELLED, delete_after=30,
            )
            return
        if not is_economy_channel(interaction.channel):
            await _finish_inventory_step(
                interaction, format_channels_message(GIFT_WRONG_CHANNEL),
            )
            return
        rows = await db.get_user_inventory(self.owner_id)
        groups = _filter_groups_by_rarity(rows, choice)
        rarity_def = RARITIES[choice]
        if not groups:
            await _finish_inventory_step(
                interaction,
                GIFT_ERROR_EMPTY_RARITY.format(
                    rarity=f'{rarity_def.name_ru} ({rarity_def.name_en})',
                ),
            )
            return
        if view is not None:
            view.stop()
        item_view = GiftItemView(
            self.cog, self.owner_id, self.receiver_id, self.receiver_mention, groups,
            _min_sell_prices(rows), choice,
        )
        await interaction.response.edit_message(
            content=_tag_user(
                interaction.user,
                GIFT_SELECT_ITEM.format(user=self.receiver_mention),
            ),
            view=item_view,
        )


class GiftRarityView(discord.ui.View):
    def __init__(
        self, cog: 'Loot', owner_id: int, receiver_id: int, receiver_mention: str,
        rarities: list[RarityKey],
    ):
        super().__init__(timeout=120)
        self.add_item(GiftRaritySelect(
            cog, owner_id, receiver_id, receiver_mention, rarities,
        ))
