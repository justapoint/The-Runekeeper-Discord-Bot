# Checks the recipe and writes the crafted item, because crafting spends several items to make one, which is neither a roll nor a sale.

from __future__ import annotations

from typing import TYPE_CHECKING

import discord
from utils.database import db
from utils.economy_gates import reject_if_not_duelist
from utils.items import RARITIES, RARITY_ORDER, RarityKey, format_bonus_hint, item_ids_for_rarity, roll_item_of_rarity
from utils.messages import (
    CRAFT_FAILED_DB,
    CRAFT_INVALID_RARITY,
    CRAFT_ITEM_LINE,
    CRAFT_NOT_ENOUGH,
    CRAFT_RESULT_ALL,
    CRAFT_RESULT_ALL_NONE,
    CRAFT_RESULT_SINGLE_FAIL,
    CRAFT_RESULT_SINGLE_OK,
    CRAFT_SELECT_RARITY,
)
from utils.random_utils import randint
from utils.settings import (
    CRAFT_RESULT_DELETE_AFTER,
    LOOT_CRAFT_COST,
    LOOT_CRAFT_SUCCESS_HITS,
    LOOT_CRAFT_SUCCESS_SIDES,
)
from utils.keyboard_layout import token_in

from .config import CRAFTABLE_RARITIES, LOOT_ALL_ALIASES
from .helpers import _finish_inventory_step, _open_inventory_step, _send_target, _tag_user

if TYPE_CHECKING:
    from .loot import Loot


def craft_source_rarity(target: RarityKey) -> RarityKey | None:
    try:
        idx = RARITY_ORDER.index(target)
    except ValueError:
        return None
    return RARITY_ORDER[idx - 1] if idx > 0 else None


def rarity_label(rarity: RarityKey) -> str:
    rarity_def = RARITIES[rarity]
    return f'{rarity_def.name_ru} ({rarity_def.name_en})'


def parse_craft_quantity(raw: str | None, max_attempts: int) -> int | None:
    if raw is None or not str(raw).strip():
        return None
    text = str(raw).strip()
    if token_in(text, *LOOT_ALL_ALIASES):
        return max(0, int(max_attempts))
    if text.isdigit():
        amount = int(text)
        if amount <= 0:
            return None
        if amount >= max_attempts:
            return max(0, int(max_attempts))
        return amount
    return None


class CraftMixin:
    async def _reply_craft_picker(
        self,
        interaction: discord.Interaction,
        *,
        reference: discord.Message | None = None,
    ) -> bool:
        from .views_craft import CraftRarityView
        await _open_inventory_step(
            interaction,
            CRAFT_SELECT_RARITY,
            view=CraftRarityView(self, interaction.user.id),
            previous=reference,
        )
        return True

    async def _execute_craft(
        self, target, rarity: RarityKey, attempts: int,
    ) -> bool:
        user = target.user if isinstance(target, discord.Interaction) else target.author
        if await reject_if_not_duelist(target, user):
            return False
        if rarity not in CRAFTABLE_RARITIES:
            await _reply_craft_error(target, user, CRAFT_INVALID_RARITY)
            return False
        source, cost_each = craft_source_rarity(rarity), int(LOOT_CRAFT_COST.get(rarity, 0))
        if source is None or cost_each <= 0:
            await _reply_craft_error(target, user, CRAFT_INVALID_RARITY)
            return False
        source_ids = item_ids_for_rarity(source)
        try:
            have = await db.count_inventory_by_item_ids(user.id, source_ids)
        except Exception as exc:
            print(f'Craft inventory count failed for {user.id}: {exc}')
            await _reply_craft_error(target, user, CRAFT_FAILED_DB)
            return False
        max_attempts = have // cost_each
        if attempts > max_attempts:
            attempts = max_attempts
        target_label, source_label = rarity_label(rarity), rarity_label(source)
        if attempts <= 0:
            await _reply_craft_error(
                target,
                user,
                CRAFT_NOT_ENOUGH.format(
                    target=target_label, need=cost_each, source=source_label, have=have
                ),
            )
            return False
        spent = attempts * cost_each
        try:
            consumed = await db.consume_inventory_by_item_ids(user.id, source_ids, spent)
        except Exception as exc:
            print(f'Craft consume failed for {user.id}: {exc}')
            await _reply_craft_error(target, user, CRAFT_FAILED_DB)
            return False
        if consumed is None:
            await _reply_craft_error(
                target,
                user,
                CRAFT_NOT_ENOUGH.format(
                    target=target_label, need=cost_each, source=source_label, have=have
                ),
            )
            return False
        gained: list[tuple] = []
        for _ in range(attempts):
            if randint(1, LOOT_CRAFT_SUCCESS_SIDES) > LOOT_CRAFT_SUCCESS_HITS:
                continue
            item, price, name = roll_item_of_rarity(rarity)
            try:
                await db.add_inventory_item(user.id, item.item_id, price)
            except Exception as exc:
                print(f'Craft grant failed for {user.id}: {exc}')
                continue
            gained.append((item, price, name))
        if attempts == 1:
            if gained:
                item, price, name = gained[0]
                rarity_def, bonus = RARITIES[item.rarity], format_bonus_hint(item)
                text = CRAFT_RESULT_SINGLE_OK.format(
                    target=target_label,
                    spent=spent,
                    source=source_label,
                    emoji=rarity_def.emoji,
                    rarity=rarity_def.name_ru,
                    name=name,
                    bonus_suffix=f' {bonus}' if bonus else '',
                    price=price,
                )
            else:
                text = CRAFT_RESULT_SINGLE_FAIL.format(
                    target=target_label, spent=spent, source=source_label
                )
        elif not gained:
            fails = attempts
            text = CRAFT_RESULT_ALL_NONE.format(
                target=target_label,
                attempts=attempts,
                spent=spent,
                source=source_label,
                fails=fails,
            )
        else:
            fails = attempts - len(gained)
            lines = []
            for item, price, name in gained:
                rarity_def, bonus = RARITIES[item.rarity], format_bonus_hint(item)
                lines.append(
                    CRAFT_ITEM_LINE.format(
                        emoji=rarity_def.emoji,
                        rarity=rarity_def.name_ru,
                        name=name,
                        bonus_suffix=f' · {bonus}' if bonus else '',
                        price=price,
                    )
                )
            text = CRAFT_RESULT_ALL.format(
                target=target_label,
                attempts=attempts,
                spent=spent,
                source=source_label,
                successes=len(gained),
                fails=fails,
                items='\n'.join(lines),
            )
        if isinstance(target, discord.Interaction):
            await _finish_inventory_step(
                target, text, delete_after=CRAFT_RESULT_DELETE_AFTER,
            )
        else:
            await _send_target(
                target, _tag_user(user, text), delete_after=CRAFT_RESULT_DELETE_AFTER,
            )
        return True


async def _reply_craft_error(target, user, text: str) -> None:
    if isinstance(target, discord.Interaction):
        await _finish_inventory_step(
            target, text, delete_after=CRAFT_RESULT_DELETE_AFTER,
        )
        return
    await _send_target(
        target, _tag_user(user, text), delete_after=CRAFT_RESULT_DELETE_AFTER,
    )
