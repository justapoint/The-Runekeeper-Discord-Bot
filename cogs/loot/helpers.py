# Holds those shared helpers, because inventory grouping, prices, and message sending are used by sell, gift, and craft, so they live once.

from __future__ import annotations
import asyncio
import discord
from utils.items import RARITIES, RARITY_ORDER, RarityKey, get_item
from utils.settings import LOOT_SELL_COMMISSION_PERCENT, SELL_RESULT_DELETE_AFTER
from utils.keyboard_layout import alias_lookup, token_in
from .config import LOOT_ALL_ALIASES, LOOT_EMBED_CHROMATIC, LOOT_EMBED_WHITE, RARITY_ALIASES

def _rarest_rarity(rarities: list[RarityKey] | tuple[RarityKey, ...]) -> RarityKey | None:
    if not rarities:
        return None
    order = {key: i for i, key in enumerate(RARITY_ORDER)}
    return max(rarities, key=lambda key: order.get(key, -1))

def _loot_embed_color(*, rarity_key: RarityKey | None=None, rarities: list[RarityKey] | tuple[RarityKey, ...] | None=None, multi: bool=False, consolation: bool=False) -> int:
    if multi:
        rarest = _rarest_rarity(tuple(rarities or ()))
        if rarest is not None:
            return RARITIES[rarest].color
        return LOOT_EMBED_WHITE
    if consolation:
        return LOOT_EMBED_WHITE
    if rarity_key == 'chromatic':
        return LOOT_EMBED_CHROMATIC
    if rarity_key is not None:
        return RARITIES[rarity_key].color
    return LOOT_EMBED_WHITE

def _parse_rarity(raw: str | None) -> RarityKey | None:
    if raw is None:
        return None
    return alias_lookup(raw, RARITY_ALIASES)

def _group_inventory(rows: list[dict]) -> list[dict]:
    groups: dict[str, dict] = {}
    order: list[str] = []
    for row in rows:
        item_id = str(row['item_id'])
        price = int(row['sell_price'])
        if item_id not in groups:
            groups[item_id] = {'item_id': item_id, 'count': 0, 'total_price': 0}
            order.append(item_id)
        groups[item_id]['count'] += 1
        groups[item_id]['total_price'] += price
    result = []
    for item_id in order:
        group = groups[item_id]
        count = group['count']
        total_price = group['total_price']
        result.append({'item_id': item_id, 'count': count, 'total_price': total_price, 'avg_price': max(1, round(total_price / count)) if count else 0})
    return result

def _sale_net(gross: int, commission_percent: int=LOOT_SELL_COMMISSION_PERCENT) -> tuple[int, int]:
    fee = int(gross * int(commission_percent) / 100)
    return (fee, max(0, gross - fee))

def _parse_loot_amount(raw: str | None) -> tuple[str, int | None] | None:
    if raw is None or not str(raw).strip():
        return ('single', None)
    text = str(raw).strip().lower()
    if token_in(text, *LOOT_ALL_ALIASES):
        return ('all', None)
    if text.isdigit():
        amount = int(text)
        if amount <= 0:
            return None
        return ('count', amount)
    return None

def _filter_groups_by_rarity(rows: list[dict], rarity: RarityKey) -> list[dict]:
    filtered = []
    for group in _group_inventory(rows):
        item = get_item(group['item_id'])
        if item is not None and item.rarity == rarity:
            filtered.append(group)
    return filtered

def _min_sell_prices(rows: list[dict]) -> dict[str, int]:
    mins: dict[str, int] = {}
    for row in rows:
        item_id = str(row['item_id'])
        price = int(row['sell_price'])
        if item_id not in mins or price < mins[item_id]:
            mins[item_id] = price
    return mins

def _inventory_rarities_present(rows: list[dict]) -> list[RarityKey]:
    present: set[RarityKey] = set()
    for row in rows:
        item = get_item(str(row['item_id']))
        if item is not None:
            present.add(item.rarity)
    return [key for key in RARITY_ORDER if key in present]

def _tag_user(user, text: str) -> str:
    mention = getattr(user, 'mention', None) or f'<@{getattr(user, "id", 0)}>'
    body = text or ''
    if mention in body:
        return body
    return f'{mention}\n{body}'


async def _try_delete_message(message) -> None:
    if message is None:
        return
    try:
        await message.delete()
    except Exception:
        pass


async def _send_target(target, content: str=None, *, embed=None, view=None, ephemeral: bool=False, delete_after: int | None=None):
    kwargs = {}
    if content is not None:
        kwargs['content'] = content
    if embed is not None:
        kwargs['embed'] = embed
    if view is not None:
        kwargs['view'] = view
    if isinstance(target, discord.Interaction):
        kwargs['ephemeral'] = ephemeral
        if target.response.is_done():
            msg = await target.followup.send(**kwargs, wait=True)
        else:
            await target.response.send_message(**kwargs)
            msg = await target.original_response()
        if delete_after and msg is not None:

            async def _delete_later(message=msg, delay=delete_after):
                await asyncio.sleep(delay)
                try:
                    await message.delete()
                except Exception:
                    pass
            asyncio.create_task(_delete_later())
        return
    if delete_after:
        kwargs['delete_after'] = delete_after
    await target.send(**kwargs)


async def _open_inventory_step(
    interaction: discord.Interaction,
    content: str,
    *,
    view: discord.ui.View,
    previous=None,
) -> None:
    text = _tag_user(interaction.user, content)
    await interaction.response.send_message(text, view=view)
    await _try_delete_message(previous if previous is not None else interaction.message)


async def _finish_inventory_step(
    interaction: discord.Interaction,
    content: str,
    *,
    delete_after: int | None = SELL_RESULT_DELETE_AFTER,
    previous=None,
) -> None:
    text = _tag_user(interaction.user, content)
    to_delete = previous if previous is not None else interaction.message
    if not interaction.response.is_done():
        kwargs = {'content': text}
        if delete_after:
            kwargs['delete_after'] = delete_after
        await interaction.response.send_message(**kwargs)
        await _try_delete_message(to_delete)
        return
    channel = interaction.channel
    if channel is not None and hasattr(channel, 'send'):
        send_kwargs = {'content': text}
        if delete_after:
            send_kwargs['delete_after'] = delete_after
        await channel.send(**send_kwargs)
        await _try_delete_message(to_delete)
        return
    await _try_delete_message(to_delete)
    await _send_target(interaction, text, delete_after=delete_after)
