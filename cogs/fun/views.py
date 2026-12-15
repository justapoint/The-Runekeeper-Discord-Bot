# Builds the opponent menu and the rematch button, because picking an opponent and asking for a rematch are clicks, so they need views of their own.

from __future__ import annotations

from typing import TYPE_CHECKING

import discord

from utils.messages import (
    DUEL_ERROR_GUILD_ONLY,
    DUEL_REMATCH_BUTTON,
    DUEL_REMATCH_NOT_YOURS,
    DUEL_REMATCH_OPPONENT_GONE,
    DUEL_SELECT_PLACEHOLDER,
)
from utils.settings import DUEL_RESULT_DELETE_AFTER
from utils.temp_messages import send_temp_message

if TYPE_CHECKING:
    from .fun import Fun


class DuelVictimSelect(discord.ui.Select):
    def __init__(self, cog: 'Fun', challenger_id: int, options: list[discord.SelectOption]):
        """Builds that select and remembers who may use it, because the challenger picks one opponent from a menu."""
        super().__init__(
            placeholder=DUEL_SELECT_PLACEHOLDER,
            min_values=1,
            max_values=1,
            options=options,
        )
        self.cog = cog
        self.challenger_id = challenger_id

    async def callback(self, interaction: discord.Interaction):
        """Checks the challenger, deletes the menu, and runs the duel against the chosen member, because choosing a name should start the fight against that member."""
        if interaction.user.id != self.challenger_id:
            await interaction.response.send_message("", ephemeral=True)
            return
        guild = interaction.guild
        if guild is None:
            await send_temp_message(interaction, DUEL_ERROR_GUILD_ONLY)
            return
        try:
            opponent_id = int(self.values[0])
        except (TypeError, ValueError):
            await interaction.response.defer()
            return
        opponent = guild.get_member(opponent_id)
        if opponent is None:
            await send_temp_message(interaction, DUEL_REMATCH_OPPONENT_GONE)
            return
        self.view.stop()
        if not interaction.response.is_done():
            await interaction.response.defer()
        selector = interaction.message
        if selector is not None:
            try:
                await selector.delete()
            except (discord.Forbidden, discord.HTTPException, discord.NotFound):
                pass
        await self.cog._run_duel(
            interaction,
            interaction.user,
            skip_cooldown=True,
            forced_opponent=opponent,
        )


class DuelVictimView(discord.ui.View):
    def __init__(self, cog: 'Fun', challenger_id: int, options: list[discord.SelectOption]):
        """Adds the opponent select and sets the timeout, because the select needs a view so Discord can keep the menu on the message."""
        super().__init__(timeout=float(DUEL_RESULT_DELETE_AFTER))
        self.add_item(DuelVictimSelect(cog, challenger_id, options))


class DuelRematchView(discord.ui.View):


    def __init__(
        self,
        cog: 'Fun',
        *,
        defender_id: int,
        attacker_id: int,
        timeout: float,
    ):
        """Stores who may press the button and who they will fight, because the loser of the last fight can call a rematch from the result."""
        super().__init__(timeout=timeout)
        self.cog = cog
        self.defender_id = defender_id
        self.attacker_id = attacker_id
        self._used = False

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """Allows that defender and tells anyone else the button is not theirs, because only the member who was just beaten may call the rematch."""
        if interaction.user.id != self.defender_id:
            await interaction.response.send_message(
                DUEL_REMATCH_NOT_YOURS,
                ephemeral=True,
            )
            return False
        return True

    @discord.ui.button(label=DUEL_REMATCH_BUTTON, style=discord.ButtonStyle.primary)
    async def rematch_button(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ):
        """Disables the button and runs that duel, because a rematch skips the cooldown and fights the previous attacker."""
        if self._used:
            await interaction.response.defer()
            return
        self._used = True
        button.disabled = True
        self.stop()
        await interaction.response.edit_message(view=self)

        guild = interaction.guild
        if guild is None:
            await send_temp_message(interaction, DUEL_ERROR_GUILD_ONLY)
            return

        opponent = guild.get_member(self.attacker_id)
        if opponent is None:
            await send_temp_message(interaction, DUEL_REMATCH_OPPONENT_GONE)
            return

        await self.cog._run_duel(
            interaction,
            interaction.user,
            skip_cooldown=True,
            forced_opponent=opponent,
        )
