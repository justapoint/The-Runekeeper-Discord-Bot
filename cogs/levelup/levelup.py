# This is the cog that offers that purchase from the stats flow, because raising the danger level spends coins and must be confirmed, so it is its own feature next to ordinary xp.

"""Raising the danger level from the stats flow."""

from __future__ import annotations

from collections import Counter

import discord
from discord.ext import commands

from utils.danger_level import danger_earn_percent, danger_levelup_cost, danger_levelup_reward_counts, danger_roll_bonus, to_roman
from utils.danger_ready_mail import bind_danger_ready_bot, schedule_danger_ready_check
from utils.database import db
from utils.economy_gates import format_channels_message, is_economy_channel, reject_if_not_duelist
from utils.items import RARITIES, get_item
from utils.messages import (
    LEVELUP_CONFIRM_PROMPT, LEVELUP_ERROR_FAILED, LEVELUP_ERROR_POOR,
    LEVELUP_GUILD_ONLY, LEVELUP_REWARD_ITEM, LEVELUP_REWARDS_EMPTY,
    LEVELUP_SUCCESS, LEVELUP_SUCCESS_DELETE_AFTER, LEVELUP_WRONG_CHANNEL,
)
from utils.settings import COMMAND_USAGE_HINT_DELAY
from utils.temp_messages import send_deleting_message, send_temp_message

from .views import LevelUpConfirmView


def _format_rewards(reward_rows: list[tuple[str, int]]) -> str:
    """Returns those names, with a count when the same item came more than once, because the success message lists the items the new danger level granted."""
    if not reward_rows:
        return LEVELUP_REWARDS_EMPTY
    names: list[str] = []
    for item_id, _price in reward_rows:
        item = get_item(item_id)
        if item is None:
            names.append(item_id)
            continue
        rarity = RARITIES[item.rarity]
        names.append(
            LEVELUP_REWARD_ITEM.format(emoji=rarity.emoji, name=item.name)
        )
    counts = Counter(names)
    return ', '.join(
        name if count == 1 else f'{name} ×{count}'
        for name, count in counts.items()
    )


class LevelUpFlowMixin:

    async def _run_levelup(self, target: commands.Context | discord.Interaction, user: discord.abc.User) -> None:
        """Checks the channel, the duelist role, and the cost, then posts the confirm view, because buying a danger level spends wealth and needs a confirm step."""
        channel = getattr(target, 'channel', None)
        if isinstance(target, discord.Interaction):
            channel = target.channel
        guild = getattr(target, 'guild', None)
        if guild is None:
            await send_temp_message(target, LEVELUP_GUILD_ONLY)
            return
        if not is_economy_channel(channel):
            await send_temp_message(target, format_channels_message(LEVELUP_WRONG_CHANNEL))
            return
        if await reject_if_not_duelist(target, user):
            return
        try:
            wealth = await db.get_user_total_wealth(user.id)
        except Exception as exc:
            await send_temp_message(target, LEVELUP_ERROR_FAILED)
            return
        current = int(wealth['danger_level'])
        nxt = current + 1
        cost = danger_levelup_cost(nxt)
        total = int(wealth['total_wealth'])
        if total < cost:
            await send_temp_message(target, LEVELUP_ERROR_POOR.format(cost=cost, wealth=total), delay=COMMAND_USAGE_HINT_DELAY)
            return
        roll = danger_roll_bonus(nxt)
        earn = danger_earn_percent(nxt)
        legendary_n, chromatic_n = danger_levelup_reward_counts(nxt)
        prompt = LEVELUP_CONFIRM_PROMPT.format(current=current, current_roman=to_roman(current), next=nxt, next_roman=to_roman(nxt), cost=cost, wealth=total, coins=int(wealth['coins']), inventory=int(wealth['inventory_value']), roll=roll, earn=earn, legendary=legendary_n, chromatic=chromatic_n)
        view = LevelUpConfirmView(self, user.id)
        if isinstance(target, discord.Interaction):
            if target.response.is_done():
                msg = await target.followup.send(prompt, view=view, wait=True)
            else:
                await target.response.send_message(prompt, view=view)
                msg = await target.original_response()
        else:
            msg = await target.send(prompt, view=view)
        view.message = msg

    async def _execute_levelup(self, interaction: discord.Interaction) -> None:
        """Raises the danger level, sends the result, and schedules the ready check, because confirm is the moment the coins and items are actually spent."""
        wealth = await db.get_user_total_wealth(interaction.user.id)
        current = int(wealth['danger_level'])
        cost = danger_levelup_cost(current + 1)
        if int(wealth['total_wealth']) < cost:
            await interaction.followup.send(LEVELUP_ERROR_POOR.format(cost=cost, wealth=int(wealth['total_wealth'])), ephemeral=True)
            return
        result = await db.try_danger_levelup(interaction.user.id)
        if result is None:
            wealth = await db.get_user_total_wealth(interaction.user.id)
            await interaction.followup.send(LEVELUP_ERROR_POOR.format(cost=danger_levelup_cost(int(wealth['danger_level']) + 1), wealth=int(wealth['total_wealth'])), ephemeral=True)
            return
        new_level = int(result['new_level'])
        spent = int(result['spent_coins']) + int(result['spent_inventory'])
        text = LEVELUP_SUCCESS.format(prev_roman=to_roman(int(result['previous_level'])), new_roman=to_roman(new_level), spent=spent, roll=danger_roll_bonus(new_level), earn=danger_earn_percent(new_level), rewards=_format_rewards(list(result.get('rewards') or [])))
        await send_deleting_message(interaction, text, delay=LEVELUP_SUCCESS_DELETE_AFTER)
        schedule_danger_ready_check(interaction.user.id)


class LevelUp(LevelUpFlowMixin, commands.Cog):
    def __init__(self, bot: commands.Bot):
        """Stores the bot and binds that helper, because the ready-mail helper needs the bot that can post into the mail channel."""
        self.bot = bot
        bind_danger_ready_bot(bot)


async def setup(bot: commands.Bot):
    """Adds the LevelUp cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(LevelUp(bot))
