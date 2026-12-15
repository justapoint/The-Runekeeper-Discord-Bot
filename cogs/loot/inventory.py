# Builds and sends the inventory view, because showing what a member owns is a different flow from rolling a new item.

from __future__ import annotations

from collections import defaultdict

import discord

from utils.database import db
from utils.economy_gates import format_channels_message, is_economy_channel, reject_if_not_duelist
from utils.items import RARITIES, RARITY_ORDER, format_bonus_hint, get_item
from utils.messages import (
    INVENTORY_EMBED_TITLE,
    INVENTORY_EMBED_TOTAL,
    INVENTORY_GUILD_ONLY,
    INVENTORY_NAMED_ITEM,
    INVENTORY_NAMED_ITEM_COPIES,
    INVENTORY_NAMED_RARITY_FOOTER,
    INVENTORY_RARITY_SUMMARY,
    INVENTORY_WRONG_CHANNEL,
)
from utils.rank_card_theme import get_rank_card_theme
from utils.settings import DEFAULT_USER_COINS, INV_RESULT_DELETE_AFTER
from utils.temp_messages import send_temp_message
from utils.user_stats_service import user_stats_service
from .helpers import _send_target
from .views_sell import InventoryActionsView


class InventoryMixin:
    async def _build_inventory_embed(
        self,
        member: discord.Member,
        rows: list[dict],
    ) -> discord.Embed:
        level_data = await db.get_user_data(member.id)
        level = int(level_data['level']) if level_data else 1
        theme = get_rank_card_theme(level)
        embed_color = discord.Color(int(theme['background_color'].lstrip('#'), 16))

        items_value = sum(int(row['sell_price']) for row in rows)
        stats = await user_stats_service.get_stats_snapshot(member.id)
        coins = int(stats.get('coins', DEFAULT_USER_COINS))
        wealth = coins + items_value
        by_rarity: dict[str, dict[str, int]] = defaultdict(lambda: {'count': 0, 'total': 0})
        named: dict[str, dict[str, dict[str, int | str]]] = defaultdict(dict)
        for row in rows:
            item = get_item(str(row['item_id']))
            if item is None:
                continue
            price = int(row['sell_price'])
            bucket = by_rarity[item.rarity]
            bucket['count'] += 1
            bucket['total'] += price
            if item.rarity in ('legendary', 'chromatic'):
                entry = named[item.rarity].get(item.item_id)
                if entry is None:
                    named[item.rarity][item.item_id] = {
                        'name': item.name,
                        'bonus': format_bonus_hint(item),
                        'count': 1,
                        'price': price,
                    }
                else:
                    entry['count'] = int(entry['count']) + 1
                    entry['price'] = max(int(entry['price']), price)

        account_name = (getattr(member, 'global_name', None) or member.name or '').strip()
        embed = discord.Embed(
            title=INVENTORY_EMBED_TITLE.format(user=account_name or member.name),
            color=embed_color,
        )

        for rarity_key in RARITY_ORDER:
            bucket = by_rarity.get(rarity_key)
            if not bucket:
                continue
            rarity = RARITIES[rarity_key]
            if rarity_key in ('legendary', 'chromatic'):
                lines: list[str] = []
                items = sorted(
                    named.get(rarity_key, {}).values(),
                    key=lambda entry: (-int(entry['price']), str(entry['name'])),
                )
                for entry in items:
                    count = int(entry['count'])
                    template = INVENTORY_NAMED_ITEM_COPIES if count > 1 else INVENTORY_NAMED_ITEM
                    bonus = str(entry.get('bonus') or '')
                    lines.append(template.format(
                        name=entry['name'],
                        count=count,
                        bonus_suffix=f' · {bonus}' if bonus else '',
                        price=int(entry['price']),
                    ))
                lines.append(INVENTORY_NAMED_RARITY_FOOTER.format(
                    count=bucket['count'],
                    total=bucket['total'],
                ))
                value = '\n'.join(lines)
            else:
                value = INVENTORY_RARITY_SUMMARY.format(
                    count=bucket['count'],
                    total=bucket['total'],
                )
            embed.add_field(
                name=f'{rarity.emoji} {rarity.name_ru}',
                value=value[:1024],
                inline=False,
            )

        embed.add_field(
            name='\u200b',
            value=INVENTORY_EMBED_TOTAL.format(coins=coins, wealth=wealth),
            inline=False,
        )

        if member.display_avatar:
            embed.set_thumbnail(url=member.display_avatar.url)
        return embed

    async def _execute_inventory(self, target, member: discord.Member) -> bool:
        channel = getattr(target, 'channel', None)
        if isinstance(target, discord.Interaction):
            channel = target.channel
        if getattr(target, 'guild', None) is None and getattr(member, 'guild', None) is None:
            await send_temp_message(target, INVENTORY_GUILD_ONLY)
            return False
        if not is_economy_channel(channel):
            await send_temp_message(target, format_channels_message(INVENTORY_WRONG_CHANNEL))
            return False
        if await reject_if_not_duelist(target, member):
            return False

        rows = await db.get_user_inventory(member.id)
        embed = await self._build_inventory_embed(member, rows)
        await _send_target(
            target,
            embed=embed,
            view=InventoryActionsView(self, member.id),
            delete_after=INV_RESULT_DELETE_AFTER,
        )
        return True
