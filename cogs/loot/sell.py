# Sells one item or a rarity group and pays the member, because selling returns coins and removes items, so it stays off the roll path.

from __future__ import annotations

import discord

from utils.database import db
from utils.items import RARITIES, RarityKey, get_item, item_ids_for_rarity
from utils.messages import (
    INVENTORY_SELL_ALL_EMPTY,
    INVENTORY_SELL_EMPTY,
    INVENTORY_SELL_EMPTY_RARITY,
    INVENTORY_SELL_FAILED,
    INVENTORY_SELL_NO_ITEM,
    INVENTORY_SELL_SELECT_ITEM,
    INVENTORY_SELL_SELECT_RARITY,
    INVENTORY_SELL_SUCCESS,
    INVENTORY_SELL_SUCCESS_ALL,
    INVENTORY_SELL_SUCCESS_BULK,
)
from utils.settings import (
    LOOT_SELL_ALL_COMMISSION_PERCENT,
    LOOT_SELL_COMMISSION_PERCENT,
    SELL_RESULT_DELETE_AFTER,
)
from utils.temp_messages import send_temp_message

from .config import BULK_SELL_RARITIES, SELECT_SELL_RARITIES
from utils.economy_gates import reject_if_not_duelist
from .helpers import (
    _filter_groups_by_rarity,
    _finish_inventory_step,
    _inventory_rarities_present,
    _open_inventory_step,
    _sale_net,
    _send_target,
    _tag_user,
)
from .views_sell import SellItemView, SellRarityView


class SellMixin:
    async def _reply_sell_picker(
        self,
        interaction: discord.Interaction,
        rows: list[dict],
        *,
        reference: discord.Message | None = None,
    ) -> bool:
        rarities = _inventory_rarities_present(rows)
        if not rarities:
            await send_temp_message(interaction, INVENTORY_SELL_EMPTY)
            return False
        await _open_inventory_step(
            interaction,
            INVENTORY_SELL_SELECT_RARITY,
            view=SellRarityView(self, interaction.user.id, rarities),
            previous=reference,
        )
        return True

    async def _execute_sell_choice(self, target, rarity: RarityKey) -> bool:
        user = target.user if isinstance(target, discord.Interaction) else target.author
        rows = await db.get_user_inventory(user.id)
        if not rows:
            if isinstance(target, discord.Interaction):
                await _finish_inventory_step(target, INVENTORY_SELL_EMPTY)
            else:
                await send_temp_message(target, INVENTORY_SELL_EMPTY)
            return False
        groups = _filter_groups_by_rarity(rows, rarity)
        rarity_def = RARITIES[rarity]
        label = f'{rarity_def.name_ru} ({rarity_def.name_en})'
        if not groups:
            if isinstance(target, discord.Interaction):
                await _finish_inventory_step(
                    target, INVENTORY_SELL_EMPTY_RARITY.format(rarity=label),
                )
            else:
                await send_temp_message(target, INVENTORY_SELL_EMPTY_RARITY.format(rarity=label))
            return False
        if rarity in BULK_SELL_RARITIES:
            return await self._finalize_bulk_sale(target, rarity)
        if rarity in SELECT_SELL_RARITIES:
            return await self._prompt_item_sale(target, user, groups, rarity)
        await send_temp_message(target, INVENTORY_SELL_EMPTY_RARITY.format(rarity=label))
        return False

    async def _finalize_item_sale(self, target, item_id: str, quantity: int = 1) -> bool:
        user = target.user if isinstance(target, discord.Interaction) else target.author
        if await reject_if_not_duelist(target, user):
            return False
        item = get_item(item_id)
        try:
            sold = await db.sell_inventory_items(user.id, item_id, quantity)
        except Exception as exc:
            print(f'Sell item failed for {user.id}: {exc}')
            if isinstance(target, discord.Interaction):
                await _finish_inventory_step(target, INVENTORY_SELL_FAILED)
            else:
                await _send_target(target, INVENTORY_SELL_FAILED)
            return False
        if sold is None:
            await _finish_inventory_step(target, INVENTORY_SELL_NO_ITEM)
            return False
        count, gross = sold
        fee, net = _sale_net(gross, LOOT_SELL_COMMISSION_PERCENT)
        try:
            await db.add_coins(user.id, net)
        except Exception as exc:
            print(f'Sell coin grant failed for {user.id} (+{net}): {exc}')
        text = INVENTORY_SELL_SUCCESS.format(
            name=item.name if item else item_id,
            count=count,
            gross=gross,
            fee=fee,
            net=net,
            commission_pct=int(LOOT_SELL_COMMISSION_PERCENT),
        )
        if isinstance(target, discord.Interaction):
            await _finish_inventory_step(
                target, text, delete_after=SELL_RESULT_DELETE_AFTER,
            )
        else:
            await _send_target(
                target, _tag_user(user, text), delete_after=SELL_RESULT_DELETE_AFTER,
            )
        return True

    async def _finalize_bulk_sale(
        self, target, rarity: RarityKey | None = None, *, sell_all_bulk: bool = False
    ) -> bool:
        user = target.user if isinstance(target, discord.Interaction) else target.author
        if await reject_if_not_duelist(target, user):
            return False
        if sell_all_bulk:
            item_ids = [
                item_id for key in ('common', 'rare', 'epic') for item_id in item_ids_for_rarity(key)
            ]
            commission_percent = LOOT_SELL_ALL_COMMISSION_PERCENT
            rarity_label = None
        else:
            item_ids = item_ids_for_rarity(rarity)
            commission_percent = LOOT_SELL_COMMISSION_PERCENT
            rarity_def = RARITIES[rarity]
            rarity_label = f'{rarity_def.name_ru} ({rarity_def.name_en})'
        try:
            sold = await db.sell_inventory_by_item_ids(user.id, item_ids)
        except Exception as exc:
            print(f'Bulk sell failed for {user.id}: {exc}')
            if isinstance(target, discord.Interaction):
                await _finish_inventory_step(target, INVENTORY_SELL_FAILED)
            else:
                await _send_target(target, INVENTORY_SELL_FAILED)
            return False
        if sold is None:
            empty = (
                INVENTORY_SELL_ALL_EMPTY
                if sell_all_bulk
                else INVENTORY_SELL_EMPTY_RARITY.format(rarity=rarity_label)
            )
            if isinstance(target, discord.Interaction):
                await _finish_inventory_step(target, empty)
            else:
                await _send_target(target, empty)
            return False
        count, gross = sold
        if sell_all_bulk and count == 1:
            commission_percent = LOOT_SELL_COMMISSION_PERCENT
        fee, net = _sale_net(gross, commission_percent)
        try:
            await db.add_coins(user.id, net)
        except Exception as exc:
            print(f'Bulk sell coin grant failed for {user.id} (+{net}): {exc}')
        if sell_all_bulk:
            text = INVENTORY_SELL_SUCCESS_ALL.format(
                count=count,
                gross=gross,
                fee=fee,
                net=net,
                commission_pct=int(commission_percent),
            )
        else:
            text = INVENTORY_SELL_SUCCESS_BULK.format(
                rarity=rarity_label,
                count=count,
                gross=gross,
                fee=fee,
                net=net,
                commission_pct=int(commission_percent),
            )
        if isinstance(target, discord.Interaction):
            await _finish_inventory_step(
                target, text, delete_after=SELL_RESULT_DELETE_AFTER,
            )
        else:
            await _send_target(
                target, _tag_user(user, text), delete_after=SELL_RESULT_DELETE_AFTER,
            )
        return True

    async def _prompt_item_sale(self, target, user, groups: list[dict], rarity: RarityKey) -> bool:
        text = _tag_user(user, INVENTORY_SELL_SELECT_ITEM)
        if isinstance(target, discord.Interaction) and not target.response.is_done():
            await target.response.edit_message(
                content=text,
                view=SellItemView(self, user.id, groups, rarity),
            )
            return True
        await _send_target(
            target,
            text,
            view=SellItemView(self, user.id, groups, rarity),
        )
        return True
