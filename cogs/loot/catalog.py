# Builds those catalog messages from the item definitions, because the item list posted in the catalog channel is long and has to be split into Discord-sized messages.

from __future__ import annotations

from utils.items import ITEMS_BY_RARITY, RARITIES, RARITY_ORDER, format_bonus_hint
from utils.messages import (
    LOOT_CATALOG_DUEL_CHANCE,
    LOOT_CATALOG_DUEL_RESULT,
    LOOT_CATALOG_GUIDE,
    LOOT_CATALOG_INTRO,
    LOOT_CATALOG_LISTED_NOTE,
    LOOT_CATALOG_RARITY_BRIEF,
    LOOT_CATALOG_RARITY_HEADER,
)
from utils.settings import (
    LOOT_BULK_COST_COINS,
    LOOT_COST_COINS,
    LOOT_LEGENDARY_SURCHARGE_COINS,
    LOOT_SELL_ALL_COMMISSION_PERCENT,
    LOOT_SELL_COMMISSION_PERCENT,
)

from .config import CATALOG_MESSAGE_MAX_LEN


def flush_catalog_oversized(messages: list[str], text: str) -> str:
    if len(text) <= CATALOG_MESSAGE_MAX_LEN:
        return text

    current = ''
    for part in text.split('\n\n'):
        candidate = part if not current else f'{current}\n\n{part}'
        if len(candidate) <= CATALOG_MESSAGE_MAX_LEN:
            current = candidate
            continue
        if current:
            messages.append(current)
        if len(part) <= CATALOG_MESSAGE_MAX_LEN:
            current = part
            continue
        current = ''
        for line in part.split('\n'):
            candidate = line if not current else f'{current}\n{line}'
            if len(candidate) <= CATALOG_MESSAGE_MAX_LEN:
                current = candidate
            else:
                if current:
                    messages.append(current)

                while len(line) > CATALOG_MESSAGE_MAX_LEN:
                    messages.append(line[:CATALOG_MESSAGE_MAX_LEN])
                    line = line[CATALOG_MESSAGE_MAX_LEN:]
                current = line
    return current


def build_catalog_messages() -> list[str]:
    sections = [
        LOOT_CATALOG_GUIDE,
        LOOT_CATALOG_DUEL_RESULT,
        LOOT_CATALOG_DUEL_CHANCE,
        LOOT_CATALOG_INTRO.format(
            cost=LOOT_COST_COINS,
            bulk_cost=LOOT_BULK_COST_COINS,
            surcharge=LOOT_LEGENDARY_SURCHARGE_COINS,
            sell_pct=LOOT_SELL_COMMISSION_PERCENT,
            sell_all_pct=LOOT_SELL_ALL_COMMISSION_PERCENT,
        ),
        LOOT_CATALOG_LISTED_NOTE,
    ]
    for rarity_key in RARITY_ORDER:
        rarity = RARITIES[rarity_key]
        if rarity_key in ('legendary', 'chromatic'):
            header = LOOT_CATALOG_RARITY_HEADER.format(
                emoji=rarity.emoji,
                name_ru=rarity.name_ru,
                name_en=rarity.name_en,
                chance=rarity.drop_weight,
                price_min=rarity.price_min,
                price_max=rarity.price_max,
            )
            lines = [header]
            for item in ITEMS_BY_RARITY[rarity_key]:
                bonus = format_bonus_hint(item)
                if bonus:
                    lines.append(f'• **{item.name}** {bonus}')
                else:
                    lines.append(f'• {item.name}')
            sections.append('\n'.join(lines))
            continue

        sections.append(
            LOOT_CATALOG_RARITY_BRIEF.format(
                emoji=rarity.emoji,
                name_ru=rarity.name_ru,
                name_en=rarity.name_en,
                chance=rarity.drop_weight,
                price_min=rarity.price_min,
                price_max=rarity.price_max,
            )
        )

    messages: list[str] = []
    current = ''
    for section in sections:
        candidate = section if not current else f'{current}\n\n{section}'
        if len(candidate) <= CATALOG_MESSAGE_MAX_LEN:
            current = candidate
            continue
        if current:
            messages.append(current)
            current = ''

        current = flush_catalog_oversized(messages, section)
    if current:
        messages.append(current)
    return messages
