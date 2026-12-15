# Charges the member and rolls the paid loot, because a paid roll has to take coins and then grant the item in one database step.

from __future__ import annotations
import aiomysql
import discord
from utils.database import db
from utils.economy_gates import format_channels_message, is_economy_channel, reject_if_not_duelist
from utils.items import RARITIES, count_legendary_power, format_bonus_hint, loot_cost_with_surcharge, roll_loot_double_price, roll_loot_item
from utils.messages import LOOT_ERROR_ALL_NONE, LOOT_ERROR_BULK_NOT_ENOUGH, LOOT_ERROR_INVALID_AMOUNT, LOOT_ERROR_NOT_ENOUGH, LOOT_ERROR_SAVE, LOOT_ERROR_SPEND, LOOT_MULTI_ITEM_LINE, LOOT_SUCCESS, LOOT_SUCCESS_BONUS, LOOT_SUCCESS_MULTI, LOOT_WRONG_CHANNEL
from utils.settings import COMMAND_USAGE_HINT_DELAY, DEFAULT_USER_COINS, LOOT_BULK_COST_COINS, LOOT_COST_COINS, LOOT_LEGENDARY_SURCHARGE_COINS, LOOT_RESULT_DELETE_AFTER
from utils.temp_messages import send_temp_message
from utils.user_stats_service import user_stats_service
from .helpers import _loot_embed_color, _parse_loot_amount, _send_target

class LootPaidMixin:
    async def _execute_loot(self, target, user: discord.abc.User, amount_raw: str | None=None) -> bool:
        """Checks the channel, the duelist role, and the balance, spends the coins, grants the items, and sends the result, because a paid roll has to take the coins before the items are granted."""
        channel = target.channel if isinstance(target, discord.Interaction) else getattr(target, 'channel', None)
        if not is_economy_channel(channel):
            await send_temp_message(target, format_channels_message(LOOT_WRONG_CHANNEL))
            return False
        if await reject_if_not_duelist(target, user):
            return False
        parsed = _parse_loot_amount(amount_raw)
        if parsed is None:
            await send_temp_message(target, LOOT_ERROR_INVALID_AMOUNT, delay=COMMAND_USAGE_HINT_DELAY)
            return False
        mode, count = parsed
        stats = await user_stats_service.get_stats_snapshot(user.id)
        balance = int(stats.get('coins', DEFAULT_USER_COINS))
        try:
            item_counts = await db.get_user_item_counts(user.id)
        except aiomysql.Error:
            item_counts = {}
        legendary_power = count_legendary_power(item_counts)
        single_cost = loot_cost_with_surcharge(LOOT_COST_COINS, legendary_power, LOOT_LEGENDARY_SURCHARGE_COINS)
        bulk_cost = loot_cost_with_surcharge(LOOT_BULK_COST_COINS, legendary_power, LOOT_LEGENDARY_SURCHARGE_COINS)
        if mode == 'single':
            cost_each, open_count = (single_cost, 1)
        elif mode == 'all':
            bulk_count = balance // bulk_cost
            if bulk_count <= 1:
                if balance < single_cost:
                    await send_temp_message(target, LOOT_ERROR_ALL_NONE.format(cost_each=single_cost, balance=balance))
                    return False
                cost_each, open_count, mode = (single_cost, 1, 'single')
            else:
                cost_each, open_count = (bulk_cost, bulk_count)
        else:
            cost_each, open_count = (bulk_cost, int(count))
        total_cost = cost_each * open_count
        if balance < total_cost:
            await send_temp_message(target, LOOT_ERROR_BULK_NOT_ENOUGH.format(cost=total_cost, count=open_count, cost_each=cost_each, balance=balance) if mode != 'single' else LOOT_ERROR_NOT_ENOUGH.format(cost=total_cost, balance=balance))
            return False
        try:
            spent = await db.try_spend_coins(user.id, total_cost)
        except Exception:
            await send_temp_message(target, LOOT_ERROR_SPEND)
            return False
        if not spent:
            stats = await user_stats_service.get_stats_snapshot(user.id)
            await send_temp_message(target, LOOT_ERROR_NOT_ENOUGH.format(cost=total_cost, balance=int(stats.get('coins', 0))))
            return False
        opened: list[tuple] = []
        try:
            for _ in range(open_count):
                item, price, name = roll_loot_item()
                price = roll_loot_double_price(price, item_counts)
                await db.add_inventory_item(user.id, item.item_id, price)
                opened.append((item, price, name))
        except aiomysql.Error as exc:
            refund = cost_each * (open_count - len(opened))
            if refund > 0:
                try:
                    await db.add_coins(user.id, refund)
                except aiomysql.Error:
                    pass
            if not opened:
                await send_temp_message(target, LOOT_ERROR_SAVE)
                return False
        balance_after = (await user_stats_service.get_stats_snapshot(user.id)).get('coins', 0)
        if open_count == 1 and mode == 'single':
            item, price, name = opened[0]
            rarity = RARITIES[item.rarity]
            bonus_hint = format_bonus_hint(item)
            text = LOOT_SUCCESS_BONUS.format(emoji=rarity.emoji, rarity=f'{rarity.name_ru} ({rarity.name_en})', name=name, price=price, bonus=bonus_hint, cost=total_cost, balance=balance_after) if bonus_hint else LOOT_SUCCESS.format(emoji=rarity.emoji, rarity=f'{rarity.name_ru} ({rarity.name_en})', name=name, price=price, cost=total_cost, balance=balance_after)
            embed = discord.Embed(description=text, color=_loot_embed_color(rarity_key=item.rarity))
        else:
            lines = []
            for item, price, name in opened:
                rarity = RARITIES[item.rarity]
                bonus = format_bonus_hint(item)
                lines.append(LOOT_MULTI_ITEM_LINE.format(emoji=rarity.emoji, rarity=f'{rarity.name_ru} ({rarity.name_en})', name=name, bonus_suffix=f' {bonus}' if bonus else '', price=price))
            body = '\n'.join(lines)
            if len(body) > 3500:
                body = '\n'.join(lines[:40]) + f'\n…   {len(lines) - 40}'
            text = LOOT_SUCCESS_MULTI.format(count=len(opened), cost_each=cost_each, cost_total=cost_each * len(opened), balance=balance_after, items=body)
            embed = discord.Embed(description=text, color=_loot_embed_color(multi=True, rarities=[item.rarity for item, _price, _name in opened]))
        embed.set_author(name=user.display_name, icon_url=user.display_avatar.url)
        await _send_target(target, embed=embed, delete_after=LOOT_RESULT_DELETE_AFTER)
        return True
