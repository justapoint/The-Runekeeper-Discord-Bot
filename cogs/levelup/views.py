# Builds that confirmation view, because spending coins needs a confirm button and a cancel button that Discord can call back later.

from __future__ import annotations

import discord

from utils.messages import (
    LEVELUP_BUTTON_CANCEL,
    LEVELUP_BUTTON_CONFIRM,
    LEVELUP_BUTTON_RAISE,
    LEVELUP_ERROR_CANCELLED,
    LEVELUP_ERROR_EXPIRED,
    LEVELUP_ERROR_FAILED,
    LEVELUP_ERROR_MATH,
    LEVELUP_ERROR_OWNER,
    LEVELUP_MODAL_MATH_LABEL,
    LEVELUP_MODAL_PLACEHOLDER,
    LEVELUP_MODAL_TITLE,
)
from utils.random_utils import randint

CONFIRM_TIMEOUT_SECONDS = 60


def _parse_math_answer(raw: str) -> int | None:
    """Returns that integer, or None when the text is empty or not a number, because the confirm step asks for a small product, typed as text."""
    text = (raw or '').strip().replace(' ', '')
    if not text:
        return None
    try:
        return int(text)
    except ValueError:
        return None


class LevelUpConfirmModal(discord.ui.Modal):
    def __init__(self, view: 'LevelUpConfirmView'):
        """Builds that text field from the numbers on the view, because the purchase is confirmed by typing the product of two numbers."""
        super().__init__(title=LEVELUP_MODAL_TITLE)
        self.confirm_view = view
        self.answer_input = discord.ui.TextInput(
            label=LEVELUP_MODAL_MATH_LABEL.format(a=view.math_a, b=view.math_b),
            placeholder=LEVELUP_MODAL_PLACEHOLDER,
            min_length=1,
            max_length=8,
            required=True,
        )
        self.add_item(self.answer_input)

    async def on_submit(self, interaction: discord.Interaction):
        """Checks the owner and the product, then runs the purchase when the answer matches, because a wrong answer or the wrong member must not spend the coins."""
        view = self.confirm_view
        if view.resolved:
            await interaction.response.send_message(
                LEVELUP_ERROR_EXPIRED,
                ephemeral=True,
            )
            return
        if interaction.user.id != view.user_id:
            await interaction.response.send_message(
                LEVELUP_ERROR_OWNER,
                ephemeral=True,
            )
            return

        answer = _parse_math_answer(str(self.answer_input.value))
        if answer is None or answer != view.math_answer:
            await interaction.response.send_message(
                LEVELUP_ERROR_MATH,
                ephemeral=True,
            )
            return

        view.resolved = True
        view._disable()
        await interaction.response.defer()
        try:
            await view.cog._execute_levelup(interaction)
        except Exception as exc:
            try:
                await interaction.followup.send(LEVELUP_ERROR_FAILED, ephemeral=True)
            except discord.HTTPException:
                pass
        try:
            if interaction.message is not None:
                await interaction.message.delete()
            elif view.message is not None:
                await view.message.delete()
        except discord.HTTPException:
            try:
                target = interaction.message or view.message
                if target is not None:
                    await target.edit(view=view)
            except discord.HTTPException:
                pass


class LevelUpConfirmView(discord.ui.View):
    def __init__(self, cog: 'LevelUp', user_id: int):
        """Stores the buyer and rolls the multiplication, because each purchase gets its own two numbers so the confirm cannot be reused."""
        super().__init__(timeout=float(CONFIRM_TIMEOUT_SECONDS))
        self.cog = cog
        self.user_id = user_id
        self.resolved = False
        self.message: discord.Message | None = None
        self.math_a = randint(2, 9)
        self.math_b = randint(2, 9)
        self.math_answer = self.math_a * self.math_b

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """Allows that member, because only the member who opened the purchase may press the buttons."""
        if interaction.user.id != self.user_id:
            await interaction.response.send_message(
                LEVELUP_ERROR_OWNER,
                ephemeral=True,
            )
            return False
        return True

    async def on_timeout(self):
        """Disables the buttons and edits the message, because an ignored confirm should say it expired."""
        if self.resolved:
            return
        self.resolved = True
        self._disable()
        if self.message is not None:
            try:
                await self.message.edit(content=LEVELUP_ERROR_EXPIRED, view=self)
            except discord.HTTPException:
                pass

    def _disable(self):
        """Disables every button on the view, because a finished confirm should not accept another press."""
        for child in self.children:
            child.disabled = True

    @discord.ui.button(label=LEVELUP_BUTTON_CONFIRM, style=discord.ButtonStyle.danger)
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Shows the modal, because confirm opens the math question before any coins move."""
        if self.resolved:
            await interaction.response.send_message(
                LEVELUP_ERROR_EXPIRED,
                ephemeral=True,
            )
            return
        await interaction.response.send_modal(LevelUpConfirmModal(self))

    @discord.ui.button(label=LEVELUP_BUTTON_CANCEL, style=discord.ButtonStyle.secondary)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Disables the buttons and says the purchase was cancelled, because cancel leaves the danger level where it is."""
        if self.resolved:
            return
        self.resolved = True
        self._disable()
        await interaction.response.edit_message(
            content=LEVELUP_ERROR_CANCELLED,
            view=self,
        )


class DangerRankUpView(discord.ui.View):
    def __init__(self, cog: 'LevelUp', user_id: int):
        """Stores the cog and the member who may press it, because the stats card offers a button that starts the danger purchase."""
        super().__init__(timeout=120)
        self.cog = cog
        self.user_id = user_id

    def _disable(self):
        """Disables every button on the view, because the rank-up button is single use."""
        for child in self.children:
            child.disabled = True

    @discord.ui.button(
        label=LEVELUP_BUTTON_RAISE,
        emoji='⚡',
        style=discord.ButtonStyle.danger,
    )
    async def raise_rank(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Disables itself and starts that purchase for the member, because the stats button should open the same confirm as the level-up command."""
        if interaction.user.id != self.user_id:
            await interaction.response.send_message(
                LEVELUP_ERROR_OWNER,
                ephemeral=True,
            )
            return
        self._disable()
        await interaction.response.edit_message(view=self)
        await self.cog._run_levelup(interaction, interaction.user)
