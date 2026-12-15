# Runs that transfer, because a gift moves coins or items to someone else, so the receiver has to be chosen apart from selling.

from __future__ import annotations

import discord

from utils.database import db
from utils.items import RarityKey, get_item
from utils.messages import (
    GIFT_ERROR_FAILED,
    GIFT_ERROR_NO_ITEM,
    GIFT_ERROR_NOT_ENOUGH,
    GIFT_ERROR_TRANSFER,
    GIFT_SUCCESS_COINS_FEMALE,
    GIFT_SUCCESS_COINS_MALE,
    GIFT_SUCCESS_COINS_UNKNOWN,
    GIFT_SUCCESS_ITEM_FEMALE,
    GIFT_SUCCESS_ITEM_MALE,
    GIFT_SUCCESS_ITEM_UNKNOWN,
)
from utils.profile_settings import (
    APPEAL_GENDER_FEMALE,
    APPEAL_GENDER_MALE,
    APPEAL_GENDER_UNKNOWN,
    USER_SETTING_APPEAL_GENDER,
    normalize_appeal_gender,
)
from utils.settings import DEFAULT_USER_COINS, SELL_RESULT_DELETE_AFTER
from utils.temp_messages import send_temp_message
from utils.user_stats_service import user_stats_service

from utils.economy_gates import reject_if_not_duelist
from .helpers import _finish_inventory_step, _send_target, _tag_user, _try_delete_message
from .views_gift_kind import GiftReceiverModal, show_gift_item_select


class GiftMixin:
    async def _get_appeal_gender(self, user_id: int) -> str:
        try:
            raw = await db.get_user_setting(
                user_id, USER_SETTING_APPEAL_GENDER, default=APPEAL_GENDER_UNKNOWN
            )
        except Exception:
            return APPEAL_GENDER_UNKNOWN
        return normalize_appeal_gender(raw)

    async def _format_gift_success(
        self,
        *,
        giver: discord.abc.User,
        receiver_mention: str,
        kind: str,
        amount: int | None = None,
        name: str | None = None,
        price: int | None = None,
    ) -> str:
        gender = await self._get_appeal_gender(giver.id)
        if gender == APPEAL_GENDER_MALE:
            if kind == 'coins':
                return GIFT_SUCCESS_COINS_MALE.format(
                    giver=giver.mention, receiver=receiver_mention, amount=amount
                )
            return GIFT_SUCCESS_ITEM_MALE.format(
                giver=giver.mention, receiver=receiver_mention, name=name, price=price
            )
        if gender == APPEAL_GENDER_FEMALE:
            if kind == 'coins':
                return GIFT_SUCCESS_COINS_FEMALE.format(
                    giver=giver.mention, receiver=receiver_mention, amount=amount
                )
            return GIFT_SUCCESS_ITEM_FEMALE.format(
                giver=giver.mention, receiver=receiver_mention, name=name, price=price
            )
        giver_nick = getattr(giver, 'display_name', None) or giver.name
        if kind == 'coins':
            return GIFT_SUCCESS_COINS_UNKNOWN.format(
                giver=giver_nick, receiver=receiver_mention, amount=amount
            )
        return GIFT_SUCCESS_ITEM_UNKNOWN.format(
            giver=giver_nick, receiver=receiver_mention, name=name, price=price
        )

    async def _finalize_gift_coins(
        self,
        target,
        giver: discord.abc.User,
        receiver: discord.Member,
        amount: int,
    ) -> bool:
        if await reject_if_not_duelist(target, giver):
            return False
        stats = await user_stats_service.get_stats_snapshot(giver.id)
        balance = int(stats.get('coins', DEFAULT_USER_COINS))
        if balance < amount:
            await send_temp_message(
                target, GIFT_ERROR_NOT_ENOUGH.format(amount=amount, balance=balance)
            )
            return False
        try:
            ok = await db.transfer_coins(giver.id, receiver.id, amount)
        except Exception as exc:
            print(f'Gift coins transfer failed {giver.id}->{receiver.id}: {exc}')
            await send_temp_message(target, GIFT_ERROR_TRANSFER)
            return False
        if not ok:
            stats = await user_stats_service.get_stats_snapshot(giver.id)
            balance = int(stats.get('coins', DEFAULT_USER_COINS))
            await send_temp_message(
                target, GIFT_ERROR_NOT_ENOUGH.format(amount=amount, balance=balance)
            )
            return False
        text = await self._format_gift_success(
            giver=giver, receiver_mention=receiver.mention, kind='coins', amount=amount
        )
        if isinstance(target, discord.Interaction):
            await _finish_inventory_step(
                target, text, delete_after=SELL_RESULT_DELETE_AFTER,
            )
        else:
            await _send_target(
                target, _tag_user(giver, text), delete_after=SELL_RESULT_DELETE_AFTER,
            )
        return True

    async def _finalize_gift_item(self, target, receiver_id: int, item_id: str) -> bool:
        giver = target.user if isinstance(target, discord.Interaction) else target.author
        if await reject_if_not_duelist(target, giver):
            return False
        guild = getattr(target, 'guild', None)
        receiver = guild.get_member(receiver_id) if guild is not None else None
        if receiver is None and guild is not None:
            try:
                receiver = await guild.fetch_member(receiver_id)
            except discord.HTTPException:
                receiver = None
        receiver_mention = receiver.mention if receiver is not None else f'<@{receiver_id}>'
        try:
            transferred = await db.transfer_cheapest_inventory_item(giver.id, receiver_id, item_id)
        except Exception as exc:
            print(f'Gift item transfer failed {giver.id}->{receiver_id}: {exc}')
            if isinstance(target, discord.Interaction):
                await _finish_inventory_step(target, GIFT_ERROR_FAILED)
            else:
                await _send_target(target, GIFT_ERROR_FAILED)
            return False
        if transferred is None:
            if isinstance(target, discord.Interaction):
                await _finish_inventory_step(target, GIFT_ERROR_NO_ITEM)
            else:
                await _send_target(target, GIFT_ERROR_NO_ITEM)
            return False
        item = get_item(transferred['item_id'])
        text = await self._format_gift_success(
            giver=giver,
            receiver_mention=receiver_mention,
            kind='item',
            name=item.name if item else transferred['item_id'],
            price=int(transferred['sell_price']),
        )
        if isinstance(target, discord.Interaction):
            await _finish_inventory_step(
                target, text, delete_after=SELL_RESULT_DELETE_AFTER,
            )
        else:
            await _send_target(
                target, _tag_user(giver, text), delete_after=SELL_RESULT_DELETE_AFTER,
            )
        return True

    async def _prompt_gift_items_of_rarity(
        self,
        interaction: discord.Interaction,
        receiver: discord.Member,
        rarity: RarityKey,
    ) -> bool:
        rows = await db.get_user_inventory(interaction.user.id)
        return await show_gift_item_select(
            self, interaction, interaction.user.id, receiver, rarity, rows,
        )

    async def _reply_gift_picker(
        self,
        interaction: discord.Interaction,
        item_rarities: list[RarityKey],
        *,
        reference: discord.Message | None = None,
    ) -> bool:
        await interaction.response.send_modal(
            GiftReceiverModal(self, interaction.user.id, item_rarities)
        )
        await _try_delete_message(reference if reference is not None else interaction.message)
        return True
