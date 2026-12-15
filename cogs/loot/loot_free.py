# Rolls loot when the member is not paying coins, because a free roll and a paid roll spend money differently, so the free path is its own file.

from __future__ import annotations

import discord

from utils.database import db
from utils.items import RARITIES, format_bonus_hint, roll_loot_double_price, roll_loot_item
from utils.messages import (
    LOOT_FREE_DUEL,
    LOOT_FREE_DUEL_BONUS,
    LOOT_FREE_DUEL_MULTI,
    LOOT_FREE_DUEL_WIN,
    LOOT_FREE_DUEL_WIN_BONUS,
    LOOT_FREE_DUEL_WIN_MULTI,
    LOOT_MULTI_ITEM_LINE,
)

from .helpers import _loot_embed_color


class LootFreeMixin:
    async def grant_free_loot(
        self,
        user: discord.abc.User,
        *,
        consolation: bool = False,
        count: int = 1,
        underdog_win: bool = False,
    ) -> discord.Embed | None:
        """Rolls that many items, stores them, and returns the embed, or None when nothing was saved, because a duel can hand out items without charging coins."""
        boxes = max(1, int(count))
        exclude = frozenset({'legendary', 'chromatic'}) if consolation else None
        try:
            item_counts = await db.get_user_item_counts(user.id)
        except Exception:
            item_counts = {}
        granted: list[tuple] = []
        for _ in range(boxes):
            item, price, name = roll_loot_item(exclude_rarities=exclude)
            price = roll_loot_double_price(price, item_counts)
            try:
                await db.add_inventory_item(user.id, item.item_id, price)
            except Exception:
                if not granted:
                    return None
                break
            granted.append((item, price, name))

        if not granted:
            return None
        if underdog_win:
            single_tpl, single_bonus_tpl, multi_tpl = (
                LOOT_FREE_DUEL_WIN, LOOT_FREE_DUEL_WIN_BONUS, LOOT_FREE_DUEL_WIN_MULTI
            )
        else:
            single_tpl, single_bonus_tpl, multi_tpl = (
                LOOT_FREE_DUEL, LOOT_FREE_DUEL_BONUS, LOOT_FREE_DUEL_MULTI
            )
        if len(granted) == 1:
            item, price, name = granted[0]
            rarity = RARITIES[item.rarity]
            bonus_hint = format_bonus_hint(item)
            text = (
                single_bonus_tpl.format(
                    emoji=rarity.emoji, rarity=f'{rarity.name_ru} ({rarity.name_en})',
                    name=name, bonus=bonus_hint, price=price,
                )
                if bonus_hint
                else single_tpl.format(
                    emoji=rarity.emoji, rarity=f'{rarity.name_ru} ({rarity.name_en})',
                    name=name, price=price,
                )
            )
            embed = discord.Embed(
                description=text,
                color=_loot_embed_color(rarity_key=item.rarity, consolation=consolation),
            )
        else:
            lines = []
            for item, price, name in granted:
                rarity = RARITIES[item.rarity]
                bonus = format_bonus_hint(item)
                lines.append(LOOT_MULTI_ITEM_LINE.format(
                    emoji=rarity.emoji, rarity=f'{rarity.name_ru} ({rarity.name_en})',
                    name=name, bonus_suffix=f' {bonus}' if bonus else '', price=price,
                ))
            embed = discord.Embed(
                description=multi_tpl.format(count=len(granted), items='\n'.join(lines)),
                color=_loot_embed_color(
                    multi=True, consolation=consolation,
                    rarities=[item.rarity for item, _price, _name in granted],
                ),
            )
        embed.set_author(name=user.display_name, icon_url=user.display_avatar.url)
        return embed
