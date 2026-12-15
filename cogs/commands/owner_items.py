# Gives the owner the commands that grant or take items, because owner item commands are rare and dangerous, so they stay out of the everyday command file.

import sys
import discord
from discord.ext import commands
from utils.commands_registry import is_owner
from utils.communication_levels import sync_communication_level_role
from utils.database import db
from utils.items import ITEMS_BY_RARITY, RARITIES, RarityKey, roll_item_of_rarity
from utils.keyboard_layout import alias_lookup, command_aliases, token_in
from utils.messages import *
from utils.random_utils import randint

class OwnerItemsMixin:

    def _parse_items_rarity(raw: str) -> RarityKey | None:
        """Maps the word to a rarity key, or returns None, because the owner can type a rarity in any of its known names."""
        mapping = {}
        for key, rarity_def in RARITIES.items():
            mapping[key] = key
            mapping[rarity_def.name_en.lower()] = key
            mapping[rarity_def.name_ru.lower()] = key
        return alias_lookup(raw, mapping)

    def _pick_random_rows(rows: list[dict], count: int) -> list[dict]:
        """Returns that many rows chosen from the list, because removing a count of items should take distinct rows."""
        pool = list(rows)
        selected: list[dict] = []
        while pool and len(selected) < count:
            idx = randint(0, len(pool) - 1)
            selected.append(pool.pop(idx))
        return selected

    @commands.command(name='items', aliases=command_aliases('items', 'itm', '????????', exclude='items'))
    async def items_command(self, ctx, *args):
        """Checks the owner, then adds or deletes items of one rarity for a member, because the owner grants and removes items without using the loot shop."""
        if not is_owner(ctx.author):
            await self._owner_reply(ctx, ERROR_NOT_MODERATOR)
            return

        if len(args) < 3 or len(args) > 4:
            await self._owner_reply(ctx, ITEMS_USAGE)
            return

        tokens = list(args)
        member = ctx.author
        if len(tokens) == 4:
            try:
                member = await commands.MemberConverter().convert(ctx, tokens[0])
            except commands.BadArgument:
                await self._owner_reply(ctx, ITEMS_USAGE)
                return
            tokens = tokens[1:]

        action_raw, amount_raw, rarity_raw = tokens
        if token_in(action_raw, 'add', 'добавить', 'выдать', 'give'):
            action = 'add'
        elif token_in(action_raw, 'del', 'удалить', 'забрать', 'remove', 'delete'):
            action = 'del'
        else:
            action = action_raw.strip().lower()
        if action not in ('add', 'del'):
            await self._owner_reply(ctx, ITEMS_ERROR_ACTION)
            return

        rarity = self._parse_items_rarity(rarity_raw)
        if rarity is None:
            await self._owner_reply(ctx, ITEMS_ERROR_RARITY)
            return

        amount_token = amount_raw.strip().lower()
        amount_mode = amount_token
        amount_value = None
        if token_in(amount_token, 'all', 'все', 'всё'):
            amount_mode = 'all'
        elif token_in(amount_token, 'half', 'половина'):
            amount_mode = 'half'
        else:
            try:
                amount_value = int(amount_token)
            except ValueError:
                await self._owner_reply(ctx, ITEMS_ERROR_AMOUNT)
                return
            if amount_value < 1:
                await self._owner_reply(ctx, ITEMS_ERROR_AMOUNT)
                return
            amount_mode = 'exact'

        rarity_label = RARITIES[rarity].name_en
        rarity_item_ids = {item.item_id for item in ITEMS_BY_RARITY[rarity]}

        try:
            inventory = await db.get_user_inventory(member.id)
            current_rows = [
                row for row in inventory
                if str(row['item_id']) in rarity_item_ids
            ]
            current_count = len(current_rows)

            if amount_mode == 'all':
                quantity = current_count
            elif amount_mode == 'half':
                quantity = current_count // 2
            else:
                quantity = int(amount_value)

            if quantity <= 0:
                await self._owner_reply(
                    ctx,
                    ITEMS_ERROR_NOTHING.format(user=member.mention, rarity=rarity_label),
                )
                return

            if action == 'add':
                entries = []
                for _ in range(quantity):
                    item, price, _name = roll_item_of_rarity(rarity)
                    entries.append((item.item_id, price))
                added = await db.add_inventory_items(member.id, entries)
                await self._owner_reply(
                    ctx,
                    ITEMS_SUCCESS_ADD.format(
                        user=member.mention,
                        rarity=rarity_label,
                        count=added,
                    ),
                )
                return

            if quantity > current_count:
                quantity = current_count
            selected = self._pick_random_rows(current_rows, quantity)
            deleted = await db.delete_inventory_by_row_ids(
                member.id,
                [int(row['id']) for row in selected],
            )
            await self._owner_reply(
                ctx,
                ITEMS_SUCCESS_DEL.format(
                    user=member.mention,
                    rarity=rarity_label,
                    count=deleted,
                ),
            )
        except Exception as e:
            print(f'Items command error: {e}', file=sys.stderr)
            await self._owner_reply(ctx, ITEMS_ERROR_DB)
