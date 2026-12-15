# Draws the bet, hold, and reroll buttons for the current poker round, because players act by buttons, and those buttons need a view that outlives a single function call.

from __future__ import annotations
import asyncio
import discord
from utils.danger_level import apply_danger_earn_bonus
from utils.database import db
from utils.settings import POKER_RESULT_DELETE_AFTER
from utils.temp_messages import send_temp_message, DEFAULT_ALLOWED_MENTIONS
from .config import PAYOUT_MULTIPLIER, VIEW_TIMEOUT_SECONDS
from .logic import bot_finalize_hand, group_dice, parse_reroll_positions, player_wins, reroll_player_dice
from .messages import BUTTON_KEEP, BUTTON_REROLL_ALL, BUTTON_REROLL_SOME, ERROR_ALREADY_RESOLVED, ERROR_INVALID_REROLL, ERROR_NOT_OWNER, ERROR_PAYOUT, GAME_RESULT_LOSS, GAME_RESULT_LOSS_FREE, GAME_RESULT_WIN, GAME_RESULT_WIN_FREE, GAME_TIMEOUT_NOTE, MODAL_LABEL, MODAL_PLACEHOLDER, MODAL_TITLE, TIMEOUT_OUTCOME_LOSS, TIMEOUT_OUTCOME_LOSS_FREE, TIMEOUT_OUTCOME_WIN, TIMEOUT_OUTCOME_WIN_FREE
from .messages import _delete_message_silent, _hand_line, _send_deleting_result
class RerollModal(discord.ui.Modal):
    dice_input = discord.ui.TextInput(label=MODAL_LABEL, placeholder=MODAL_PLACEHOLDER, required=True, max_length=32)
    def __init__(self, view: 'DicePokerView'):
        """Stores the poker view that will resolve the hand, because rerolling some dice needs a text field, and a modal holds that field."""
        super().__init__(title=MODAL_TITLE)
        self.poker_view = view
    async def on_submit(self, interaction: discord.Interaction):
        """Parses the positions and resolves the hand, or tells the member the text was invalid, because the positions typed in the modal decide which dice roll again."""
        if interaction.user.id != self.poker_view.owner_id:
            await send_temp_message(interaction, ERROR_NOT_OWNER)
            return
        if self.poker_view.resolved:
            await send_temp_message(interaction, ERROR_ALREADY_RESOLVED)
            return
        indices = parse_reroll_positions(str(self.dice_input.value))
        if indices is None:
            await send_temp_message(interaction, ERROR_INVALID_REROLL)
            return
        await self.poker_view.resolve(interaction, indices)
class DicePokerView(discord.ui.View):
    def __init__(self, cog: 'DicePoker', *, owner_id: int, player_mention: str, bet: int, opponent: str, player_dice: list[int], bot_dice: list[int], anchor_message: discord.Message | None=None, free_play: bool=False):
        """Stores that hand and groups the dice for display, because the buttons need the stake, the dice, and who is allowed to press them."""
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.cog = cog
        self.owner_id = owner_id
        self.player_mention = player_mention
        self.bet = bet
        self.free_play = free_play
        self.opponent = opponent
        self.player_dice = group_dice(player_dice)
        self.bot_dice = group_dice(bot_dice)
        self.anchor_message = anchor_message
        self.resolved = False
    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """Allows that member while the hand is still open, because only the player who opened the hand may press the buttons."""
        if interaction.user.id != self.owner_id:
            await send_temp_message(interaction, ERROR_NOT_OWNER)
            return False
        if self.resolved:
            await send_temp_message(interaction, ERROR_ALREADY_RESOLVED)
            return False
        return True
    def _disable_all(self):
        """Disables every button on the view, because a finished hand should not accept another press."""
        for child in self.children:
            child.disabled = True
    def _finish_hands(self, player_reroll_indices: list[int] | None) -> tuple[list[int], list[int]]:
        """Returns both final hands, rerolling the player's chosen dice first, because the result is rolled once, for the player and then for the guest."""
        player_dice = list(self.player_dice)
        if player_reroll_indices:
            player_dice = group_dice(reroll_player_dice(player_dice, player_reroll_indices))
        else:
            player_dice = group_dice(player_dice)
        bot_dice = group_dice(bot_finalize_hand(self.bot_dice, player_dice))
        return (player_dice, bot_dice)
    async def _payout_amount(self) -> int:
        """Returns that coin amount, because a win pays the stake times the multiplier, plus the danger bonus."""
        base = self.bet * PAYOUT_MULTIPLIER
        try:
            danger = await db.get_danger_level(self.owner_id)
        except Exception as exc:
            danger = 1
        return apply_danger_earn_bonus(base, danger)
    async def _payout_if_won(self, won: bool) -> bool:
        """Adds the payout and returns False when the database write fails, because coins are added only when the player wins a paid hand."""
        if not won or self.free_play:
            return True
        payout = await self._payout_amount()
        try:
            await db.add_coins(self.owner_id, payout)
            return True
        except Exception as exc:
            return False
    async def _result_text(self, player_dice: list[int], bot_dice: list[int], won: bool) -> str:
        """Returns that sentence with the dice and the payout or the stake, because the result sentence depends on a win or a loss, and on a free hand versus a paid one."""
        payout = await self._payout_amount()
        hands = _hand_line(player_dice, bot_dice, self.opponent, self.player_mention)
        if won:
            if self.free_play:
                return GAME_RESULT_WIN_FREE.format(**hands)
            return GAME_RESULT_WIN.format(payout=payout, **hands)
        if self.free_play:
            return GAME_RESULT_LOSS_FREE.format(**hands)
        return GAME_RESULT_LOSS.format(bet=self.bet, **hands)
    async def on_timeout(self):
        """Resolves the hand with no reroll, pays if they won, and posts the timeout result, because an ignored hand still has to finish, or the member stays locked out."""
        if self.resolved:
            return
        self.resolved = True
        self._disable_all()
        self.cog.clear_active_game(self.owner_id)
        player_dice, bot_dice = self._finish_hands(None)
        self.player_dice = player_dice
        self.bot_dice = bot_dice
        won = player_wins(player_dice, bot_dice)
        payout = await self._payout_amount()
        await self._payout_if_won(won)
        if won:
            outcome = (
                TIMEOUT_OUTCOME_WIN_FREE if self.free_play
                else TIMEOUT_OUTCOME_WIN.format(payout=payout)
            )
        else:
            outcome = (
                TIMEOUT_OUTCOME_LOSS_FREE if self.free_play
                else TIMEOUT_OUTCOME_LOSS.format(bet=self.bet)
            )
        text = GAME_TIMEOUT_NOTE.format(outcome=outcome, **_hand_line(player_dice, bot_dice, self.opponent, self.player_mention))
        channel = self.anchor_message.channel if self.anchor_message is not None else None
        await _delete_message_silent(self.anchor_message)
        if channel is not None:
            await _send_deleting_result(channel, text)
    async def resolve(self, interaction: discord.Interaction, reroll_indices: list[int]):
        """Locks the view, rolls the finish, pays a win, and posts the result, because every button ends in one place so the hand cannot pay twice."""
        if self.resolved:
            await send_temp_message(interaction, ERROR_ALREADY_RESOLVED)
            return
        self.resolved = True
        self._disable_all()
        self.cog.clear_active_game(self.owner_id)
        self.stop()
        player_dice, bot_dice = self._finish_hands(reroll_indices)
        self.player_dice = player_dice
        self.bot_dice = bot_dice
        won = player_wins(player_dice, bot_dice)
        if not await self._payout_if_won(won):
            await interaction.response.edit_message(view=self)
            await interaction.followup.send(ERROR_PAYOUT)
            return
        text = await self._result_text(player_dice, bot_dice, won)
        await interaction.response.defer()
        await _delete_message_silent(self.anchor_message)
        msg = await interaction.followup.send(
            text, wait=True, allowed_mentions=DEFAULT_ALLOWED_MENTIONS,
        )
        if msg is not None:
            async def _delete_later(message=msg):
                """Waits, then deletes that message, because the result message should leave after the same delay as other poker results."""
                await asyncio.sleep(POKER_RESULT_DELETE_AFTER)
                try:
                    await message.delete()
                except Exception:
                    pass
            asyncio.create_task(_delete_later())
    @discord.ui.button(label=BUTTON_REROLL_ALL, style=discord.ButtonStyle.danger)
    async def reroll_all(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Resolves the hand with every die marked for reroll, because the player can throw away the whole hand."""
        await self.resolve(interaction, list(range(len(self.player_dice))))
    @discord.ui.button(label=BUTTON_REROLL_SOME, style=discord.ButtonStyle.primary)
    async def reroll_some(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Opens the reroll modal, because the player can name the dice to throw again."""
        await interaction.response.send_modal(RerollModal(self))
    @discord.ui.button(label=BUTTON_KEEP, style=discord.ButtonStyle.secondary)
    async def keep_hand(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Resolves the hand with no reroll, because the player can stand on the dice they have."""
        await self.resolve(interaction, [])

