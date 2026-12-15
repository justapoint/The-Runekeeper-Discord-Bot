# Drives that view and only then calls the dangerous operation, because a wipe waits for a confirm view and a password before it runs.

"""Confirms dangerous owner actions with a view and a modal, the same way a level-up does."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import TYPE_CHECKING

import discord

from utils.messages import (
    OWNER_CONFIRM_BUTTON_CANCEL,
    OWNER_CONFIRM_BUTTON_CONFIRM,
    OWNER_CONFIRM_ERROR_EXPIRED,
    OWNER_CONFIRM_ERROR_OWNER,
)
from utils.random_utils import randint
from utils.settings import OWNER_PURGE_CONFIRM_TIMEOUT_SECONDS

if TYPE_CHECKING:
    from .owner_maintenance import OwnerMaintenance

ExecuteCallback = Callable[[discord.Interaction, discord.Message | None], Awaitable[None]]


class OwnerConfirmView(discord.ui.View):
    def __init__(
        self,
        *,
        user_id: int,
        password_expected: str,
        modal_title: str,
        math_wrong_text: str,
        password_wrong_text: str,
        cancel_text: str,
        timeout_text: str,
        on_confirmed: ExecuteCallback,
    ):
        super().__init__(timeout=float(OWNER_PURGE_CONFIRM_TIMEOUT_SECONDS))
        self.user_id = user_id
        self.password_expected = password_expected
        self.modal_title = modal_title
        self.math_wrong_text = math_wrong_text
        self.password_wrong_text = password_wrong_text
        self.cancel_text = cancel_text
        self.timeout_text = timeout_text
        self.on_confirmed = on_confirmed
        self.resolved = False
        self.message: discord.Message | None = None
        self.math_a = randint(2, 12)
        self.math_b = randint(2, 12)
        self.math_answer = self.math_a * self.math_b

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.user_id:
            await interaction.response.send_message(
                OWNER_CONFIRM_ERROR_OWNER,
                ephemeral=True,
            )
            return False
        return True

    async def on_timeout(self):
        if self.resolved:
            return
        self.resolved = True
        self._disable()
        if self.message is not None:
            try:
                await self.message.edit(content=self.timeout_text, view=self)
            except Exception:
                pass

    def _disable(self):
        for child in self.children:
            child.disabled = True

    @discord.ui.button(
        label=OWNER_CONFIRM_BUTTON_CONFIRM,
        style=discord.ButtonStyle.danger,
    )
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.resolved:
            await interaction.response.send_message(
                OWNER_CONFIRM_ERROR_EXPIRED,
                ephemeral=True,
            )
            return
        await interaction.response.send_modal(
            OwnerConfirmModal(
                self,
                title=self.modal_title,
                math_wrong_text=self.math_wrong_text,
                password_wrong_text=self.password_wrong_text,
            )
        )

    @discord.ui.button(
        label=OWNER_CONFIRM_BUTTON_CANCEL,
        style=discord.ButtonStyle.secondary,
    )
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.resolved:
            return
        self.resolved = True
        self._disable()
        await interaction.response.edit_message(
            content=self.cancel_text,
            view=self,
        )


class ConfirmFlowMixin:
    async def _send_owner_confirm_prompt(
        self: 'OwnerMaintenance',
        ctx,
        *,
        prompt_text: str,
        modal_title: str,
        password_expected: str,
        math_wrong_text: str,
        password_wrong_text: str,
        cancel_text: str,
        timeout_text: str,
        on_confirmed: ExecuteCallback,
    ) -> None:
        view = OwnerConfirmView(
            user_id=ctx.author.id,
            password_expected=password_expected,
            modal_title=modal_title,
            math_wrong_text=math_wrong_text,
            password_wrong_text=password_wrong_text,
            cancel_text=cancel_text,
            timeout_text=timeout_text,
            on_confirmed=on_confirmed,
        )
        msg = await ctx.send(prompt_text, view=view)
        view.message = msg

from .confirm_modal import OwnerConfirmModal
