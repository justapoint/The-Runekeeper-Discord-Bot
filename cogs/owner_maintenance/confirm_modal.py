# This is that password modal, because the confirm step asks for a password in a modal, which is a different object from the view around it.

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
    OWNER_CONFIRM_MODAL_MATH_LABEL,
    OWNER_CONFIRM_MODAL_MATH_PLACEHOLDER,
    OWNER_CONFIRM_MODAL_PASSWORD_LABEL,
    OWNER_CONFIRM_MODAL_PASSWORD_PLACEHOLDER,
)
from utils.random_utils import randint
from utils.settings import OWNER_PURGE_CONFIRM_TIMEOUT_SECONDS

from .global_ops import extract_spoiler_password

if TYPE_CHECKING:
    from .owner_maintenance import OwnerMaintenance

ExecuteCallback = Callable[[discord.Interaction, discord.Message | None], Awaitable[None]]


def _parse_math_answer(raw: str) -> int | None:
    text = (raw or '').strip().replace(' ', '')
    if not text:
        return None
    try:
        return int(text)
    except ValueError:
        return None


class OwnerConfirmModal(discord.ui.Modal):
    def __init__(
        self,
        view: 'OwnerConfirmView',
        *,
        title: str,
        math_wrong_text: str,
        password_wrong_text: str,
    ):
        super().__init__(title=title)
        self.confirm_view = view
        self.math_wrong_text = math_wrong_text
        self.password_wrong_text = password_wrong_text
        self.answer_input = discord.ui.TextInput(
            label=OWNER_CONFIRM_MODAL_MATH_LABEL.format(a=view.math_a, b=view.math_b),
            placeholder=OWNER_CONFIRM_MODAL_MATH_PLACEHOLDER,
            min_length=1,
            max_length=8,
            required=True,
        )
        self.password_input = discord.ui.TextInput(
            label=OWNER_CONFIRM_MODAL_PASSWORD_LABEL,
            placeholder=OWNER_CONFIRM_MODAL_PASSWORD_PLACEHOLDER,
            style=discord.TextStyle.short,
            min_length=1,
            max_length=100,
            required=True,
        )
        self.add_item(self.answer_input)
        self.add_item(self.password_input)

    async def on_submit(self, interaction: discord.Interaction):
        view = self.confirm_view
        if view.resolved:
            await interaction.response.send_message(
                OWNER_CONFIRM_ERROR_EXPIRED,
                ephemeral=True,
            )
            return
        if interaction.user.id != view.user_id:
            await interaction.response.send_message(
                OWNER_CONFIRM_ERROR_OWNER,
                ephemeral=True,
            )
            return

        answer = _parse_math_answer(str(self.answer_input.value))
        if answer is None or answer != view.math_answer:
            await interaction.response.send_message(
                self.math_wrong_text,
                ephemeral=True,
            )
            return

        raw_password = str(self.password_input.value).strip()
        password_value = extract_spoiler_password(raw_password) or raw_password
        if password_value != view.password_expected:
            await interaction.response.send_message(
                self.password_wrong_text,
                ephemeral=True,
            )
            return

        view.resolved = True
        view._disable()
        await interaction.response.defer()
        prompt = interaction.message or view.message
        await view.on_confirmed(interaction, prompt)
