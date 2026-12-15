# Builds that embed for one member, because the profile embed layout is presentation and should stay out of the command and the database.

from __future__ import annotations

import discord

from utils.database import db
from utils.danger_level import danger_earn_percent, danger_levelup_cost, danger_roll_bonus, to_roman
from utils.items import RARITIES, compute_duel_bonuses, get_item
from utils.economy_gates import has_duelist_role
from utils.levels import get_xp_for_level
from utils.messages import (
    STATS_EMBED_COINS, STATS_EMBED_COINS_WITH_ITEMS, STATS_EMBED_DUEL_BONUSES,
    STATS_EMBED_DUEL_BONUSES_EARN, STATS_EMBED_DUEL_BOSS_WINS,
    STATS_EMBED_DUEL_DEFENSES, STATS_EMBED_DUEL_WINS, STATS_EMBED_FAVORITE_WORD,
    STATS_EMBED_FAVORITE_WORD_FALLBACK, STATS_EMBED_GENDER, STATS_EMBED_JOINED,
    STATS_EMBED_JOINED_UNKNOWN, STATS_EMBED_LEVEL, STATS_EMBED_LEVEL_PLAIN, STATS_EMBED_MESSAGES,
    STATS_EMBED_ON_SERVER, STATS_EMBED_RATIO, STATS_EMBED_TOP_ITEM,
    STATS_EMBED_TOP_ITEM_EMPTY, STATS_EMBED_TOTAL_XP,     STATS_FIELD_COINS,
    STATS_FIELD_DANGER_NEXT,
    STATS_EMBED_DANGER_NEXT,
    STATS_FIELD_DUEL_BONUSES, STATS_FIELD_DUEL_BOSS_WINS, STATS_FIELD_DUEL_DEFENSES,
    STATS_FIELD_DUEL_WINS, STATS_FIELD_FAVORITE_WORD, STATS_FIELD_GENDER,
    STATS_FIELD_JOINED, STATS_FIELD_LEVEL, STATS_FIELD_MESSAGES, STATS_FIELD_ON_SERVER,
    STATS_FIELD_RATIO, STATS_FIELD_TOP_ITEM, STATS_FIELD_TOTAL_XP,
)
from utils.profile_settings import (
    APPEAL_GENDER_UNKNOWN, USER_SETTING_APPEAL_GENDER,
    get_appeal_gender_stats_label, normalize_appeal_gender,
)
from utils.rank_card_theme import get_rank_card_theme
from utils.settings import DEFAULT_USER_COINS
from utils.user_stats_service import user_stats_service

from .user_stats import _format_membership_duration, format_coins_thousands


async def _build_stats_embed(member: discord.Member) -> tuple[discord.Embed, bool]:
    stats = await user_stats_service.get_stats_snapshot(member.id)
    voice_pct, text_pct = await user_stats_service.get_activity_ratio(member.id)
    favorite_word, word_count, is_fallback = await user_stats_service.get_favorite_word(member.id)
    user_data = await db.get_user_data(member.id)
    level = int(user_data['level']) if user_data else 1
    current_xp = int(user_data['xp']) if user_data else 0
    total_xp = get_xp_for_level(level) + current_xp
    danger_level = await db.get_danger_level(member.id)
    appeal_gender = normalize_appeal_gender(await db.get_user_setting(
        member.id, USER_SETTING_APPEAL_GENDER, default=APPEAL_GENDER_UNKNOWN,
    ))
    joined_field_name = STATS_FIELD_JOINED.get(
        appeal_gender, STATS_FIELD_JOINED[APPEAL_GENDER_UNKNOWN],
    )
    gender_value = STATS_EMBED_GENDER.format(
        gender=get_appeal_gender_stats_label(appeal_gender),
    )
    joined_at = member.joined_at
    if joined_at is not None:
        joined_value = STATS_EMBED_JOINED.format(timestamp=int(joined_at.timestamp()))
        on_server_value = STATS_EMBED_ON_SERVER.format(
            duration=_format_membership_duration(joined_at),
        )
    else:
        joined_value = on_server_value = STATS_EMBED_JOINED_UNKNOWN
    word_text = (
        STATS_EMBED_FAVORITE_WORD_FALLBACK.format(word=favorite_word)
        if is_fallback else STATS_EMBED_FAVORITE_WORD.format(word=favorite_word, count=word_count)
    )
    theme = get_rank_card_theme(level)
    embed = discord.Embed(
        description=f'**{member.name}**',
        color=discord.Color(int(theme['background_color'].lstrip('#'), 16)),
    )
    is_duelist = has_duelist_role(member)
    level_value = (
        STATS_EMBED_LEVEL.format(level=level, danger_roman=to_roman(danger_level))
        if is_duelist else STATS_EMBED_LEVEL_PLAIN.format(level=level)
    )
    fields = (
        (STATS_FIELD_MESSAGES, STATS_EMBED_MESSAGES.format(total=stats['messages_total']), True),
        (STATS_FIELD_LEVEL, level_value, True),
        (STATS_FIELD_TOTAL_XP, STATS_EMBED_TOTAL_XP.format(xp=total_xp), True),
        (STATS_FIELD_GENDER, gender_value, True),
        (joined_field_name, joined_value, True),
        (STATS_FIELD_ON_SERVER, on_server_value, True),
        (STATS_FIELD_RATIO, STATS_EMBED_RATIO.format(voice=voice_pct, text=text_pct), False),
        (STATS_FIELD_FAVORITE_WORD, word_text, False),
    )
    if is_duelist:
        fields = fields + (
            (STATS_FIELD_DUEL_WINS, STATS_EMBED_DUEL_WINS.format(wins=stats.get('duel_wins', 0)), True),
            (STATS_FIELD_DUEL_BOSS_WINS, STATS_EMBED_DUEL_BOSS_WINS.format(wins=stats.get('duel_boss_wins', 0)), True),
            (STATS_FIELD_DUEL_DEFENSES, STATS_EMBED_DUEL_DEFENSES.format(count=stats.get('duel_defenses', 0)), True),
        )
    for name, value, inline in fields:
        embed.add_field(name=name, value=value, inline=inline)
    if not is_duelist:
        return embed, False
    inventory_rows = await db.get_user_inventory(member.id)
    coins = int(stats.get('coins', DEFAULT_USER_COINS))
    items_value = sum(int(row['sell_price']) for row in inventory_rows) if inventory_rows else 0
    danger_roll, earn_percent = danger_roll_bonus(danger_level), danger_earn_percent(danger_level)
    if inventory_rows:
        top_row = max(inventory_rows, key=lambda row: int(row['sell_price']))
        top_item = get_item(str(top_row['item_id']))
        top_item_value = STATS_EMBED_TOP_ITEM.format(
            emoji=RARITIES[top_item.rarity].emoji if top_item else '•',
            name=top_item.name if top_item else str(top_row['item_id']),
            price=int(top_row['sell_price']),
        )
        item_counts: dict[str, int] = {}
        for row in inventory_rows:
            item_id = str(row['item_id'])
            item_counts[item_id] = item_counts.get(item_id, 0) + 1
        bonuses = compute_duel_bonuses(item_counts)
        self_bonus, opponent_penalty = bonuses.self_bonus + danger_roll, bonuses.opponent_penalty + danger_roll
        nullify_charges = bonuses.nullify_charges
    else:
        top_item_value = STATS_EMBED_TOP_ITEM_EMPTY
        self_bonus = opponent_penalty = danger_roll
        nullify_charges = 0
    embed.add_field(name=STATS_FIELD_COINS, value=(
        STATS_EMBED_COINS_WITH_ITEMS.format(total=coins + items_value, coins=coins, items=items_value)
        if items_value > 0 else STATS_EMBED_COINS.format(coins=coins)
    ), inline=True)
    embed.add_field(name=STATS_FIELD_TOP_ITEM, value=top_item_value, inline=False)
    bonus_kwargs = {
        'self_bonus': self_bonus, 'opponent_penalty': opponent_penalty,
        'nullify_charges': nullify_charges,
    }
    if earn_percent:
        bonus_kwargs['earn_percent'] = earn_percent
    embed.add_field(
        name=STATS_FIELD_DUEL_BONUSES,
        value=(STATS_EMBED_DUEL_BONUSES_EARN if earn_percent else STATS_EMBED_DUEL_BONUSES).format(**bonus_kwargs),
        inline=True,
    )
    total_wealth = coins + items_value
    next_cost = danger_levelup_cost(danger_level + 1)
    left = max(0, next_cost - total_wealth)
    embed.add_field(
        name=STATS_FIELD_DANGER_NEXT,
        value=STATS_EMBED_DANGER_NEXT.format(
            left=left,
            cost_k=format_coins_thousands(next_cost),
        ),
        inline=False,
    )
    return embed, left == 0
