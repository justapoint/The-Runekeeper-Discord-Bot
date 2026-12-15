# Builds the kind buttons and those modals, because a gift can be coins or an item, and the receiver is typed into a modal.

from __future__ import annotations

import re
from typing import TYPE_CHECKING

import discord

from utils.database import db
from utils.items import RARITIES, RarityKey
from utils.messages import (
    GIFT_BUTTON_CHROMATIC,
    GIFT_BUTTON_COINS,
    GIFT_BUTTON_LEGENDARY,
    GIFT_ERROR_BOT,
    GIFT_ERROR_EMPTY_RARITY,
    GIFT_ERROR_INVALID_AMOUNT,
    GIFT_ERROR_SELF,
    GIFT_ERROR_USER_NOT_FOUND,
    GIFT_MODAL_AMOUNT_LABEL,
    GIFT_MODAL_AMOUNT_PLACEHOLDER,
    GIFT_MODAL_TITLE,
    GIFT_MODAL_USER_LABEL,
    GIFT_MODAL_USER_PLACEHOLDER,
    GIFT_MODAL_USER_TITLE,
    GIFT_NOT_OWNER,
    GIFT_PICK_PROMPT,
    GIFT_SELECT_ITEM,
)

from .config import GIFT_SELECT_MAX_ITEMS
from .helpers import _filter_groups_by_rarity, _min_sell_prices, _tag_user
from .views_gift import GiftItemView

if TYPE_CHECKING:
    from .loot import Loot

_USER_MENTION_RE = re.compile(r'<@!?(\d+)>')
_USER_ID_RE = re.compile(r'^\d{17,20}$')


async def resolve_gift_receiver(interaction: discord.Interaction, raw: str) -> discord.Member | None:
    guild = interaction.guild
    if guild is None:
        return None
    text = raw.strip()
    user_id: int | None = None
    mention = _USER_MENTION_RE.search(text)
    if mention:
        user_id = int(mention.group(1))
    elif _USER_ID_RE.fullmatch(text):
        user_id = int(text)
    if user_id is not None:
        member = guild.get_member(user_id)
        if member is None:
            try:
                member = await guild.fetch_member(user_id)
            except discord.HTTPException:
                member = None
        return member
    lookup = text.lstrip('@').lower()
    if not lookup:
        return None
    for member in guild.members:
        if member.name.lower() == lookup or (member.display_name or '').lower() == lookup:
            return member
    return None


class GiftReceiverModal(discord.ui.Modal):
    def __init__(self, cog: Loot, owner_id: int, item_rarities: list[RarityKey]):
        super().__init__(title=GIFT_MODAL_USER_TITLE)
        self.cog = cog
        self.owner_id = owner_id
        self.item_rarities = item_rarities
        self.user_input = discord.ui.TextInput(
            label=GIFT_MODAL_USER_LABEL,
            placeholder=GIFT_MODAL_USER_PLACEHOLDER,
            min_length=1,
            max_length=100,
            required=True,
            style=discord.TextStyle.short,
        )
        self.add_item(self.user_input)

    async def on_submit(self, interaction: discord.Interaction):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(GIFT_NOT_OWNER, ephemeral=True)
            return
        member = await resolve_gift_receiver(interaction, str(self.user_input.value))
        if member is None:
            await interaction.response.send_message(GIFT_ERROR_USER_NOT_FOUND, ephemeral=True)
            return
        if member.id == self.owner_id:
            await interaction.response.send_message(GIFT_ERROR_SELF, ephemeral=True)
            return
        if member.bot:
            await interaction.response.send_message(GIFT_ERROR_BOT, ephemeral=True)
            return
        view = GiftKindView(self.cog, self.owner_id, self.item_rarities, receiver=member)
        await interaction.response.send_message(
            GIFT_PICK_PROMPT.format(owner=interaction.user.mention, user=member.mention),
            view=view,
        )


class GiftCoinsModal(discord.ui.Modal):
    def __init__(self, cog: Loot, receiver: discord.Member):
        super().__init__(title=GIFT_MODAL_TITLE)
        self.cog = cog
        self.receiver = receiver
        self.amount_input = discord.ui.TextInput(
            label=GIFT_MODAL_AMOUNT_LABEL,
            placeholder=GIFT_MODAL_AMOUNT_PLACEHOLDER,
            min_length=1,
            max_length=12,
            required=True,
        )
        self.add_item(self.amount_input)

    async def on_submit(self, interaction: discord.Interaction):
        raw = str(self.amount_input.value).strip()
        if not raw.isdigit():
            await interaction.response.send_message(GIFT_ERROR_INVALID_AMOUNT, ephemeral=True)
            return
        amount = int(raw)
        if amount <= 0:
            await interaction.response.send_message(GIFT_ERROR_INVALID_AMOUNT, ephemeral=True)
            return
        await self.cog._finalize_gift_coins(interaction, interaction.user, self.receiver, amount)


class GiftKindButton(discord.ui.Button):
    def __init__(self, *, kind: str, label: str, emoji: str, row: int = 0):
        super().__init__(label=label, emoji=emoji, style=discord.ButtonStyle.secondary, row=row)
        self.kind = kind

    async def callback(self, interaction: discord.Interaction):
        view = self.view
        if not isinstance(view, GiftKindView):
            return
        if interaction.user.id != view.owner_id:
            await interaction.response.send_message(GIFT_NOT_OWNER, ephemeral=True)
            return
        if self.kind == 'coins':
            await interaction.response.send_modal(GiftCoinsModal(view.cog, view.receiver))
            return
        await view.cog._prompt_gift_items_of_rarity(interaction, view.receiver, self.kind)


class GiftKindView(discord.ui.View):
    def __init__(
        self,
        cog: Loot,
        owner_id: int,
        item_rarities: list[RarityKey],
        *,
        receiver: discord.Member,
    ):
        super().__init__(timeout=120)
        self.cog = cog
        self.owner_id = owner_id
        self.receiver = receiver
        self.add_item(GiftKindButton(
            kind='coins',
            label=GIFT_BUTTON_COINS,
            emoji='🪙',
        ))
        if 'legendary' in item_rarities:
            self.add_item(GiftKindButton(
                kind='legendary',
                label=GIFT_BUTTON_LEGENDARY,
                emoji=RARITIES['legendary'].emoji,
            ))
        if 'chromatic' in item_rarities:
            self.add_item(GiftKindButton(
                kind='chromatic',
                label=GIFT_BUTTON_CHROMATIC,
                emoji=RARITIES['chromatic'].emoji,
            ))


async def show_gift_item_select(
    cog: Loot,
    interaction: discord.Interaction,
    owner_id: int,
    receiver: discord.Member,
    rarity: RarityKey,
    rows: list[dict],
) -> bool:
    groups = _filter_groups_by_rarity(rows, rarity)[:GIFT_SELECT_MAX_ITEMS]
    rarity_def = RARITIES[rarity]
    label = f'{rarity_def.name_ru} ({rarity_def.name_en})'
    if not groups:
        await interaction.response.send_message(
            GIFT_ERROR_EMPTY_RARITY.format(rarity=label),
            ephemeral=True,
        )
        return False
    mention = receiver.mention
    item_view = GiftItemView(
        cog,
        owner_id,
        receiver.id,
        mention,
        groups,
        _min_sell_prices(rows),
        rarity,
    )
    await interaction.response.edit_message(
        content=_tag_user(interaction.user, GIFT_SELECT_ITEM.format(user=mention)),
        view=item_view,
    )
    return True
