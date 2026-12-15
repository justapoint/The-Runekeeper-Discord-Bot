# Builds those suggestion buttons for the listener in events.py, because a typo hint is more useful as a button that runs the guessed command than as plain text.

import discord
from discord.ext import commands

from config import COMMAND_PREFIX
from utils.command_suggestions import invoke_corrected_command
from utils.messages import COMMAND_TYPO_NO, COMMAND_TYPO_NOT_YOURS, COMMAND_TYPO_YES


async def _safe_delete(message: discord.Message | None) -> None:
    """Deletes the message and stays quiet when Discord refuses, because suggestion buttons delete their own hint, and a missing message is fine."""
    if message is None:
        return
    try:
        await message.delete()
    except (discord.Forbidden, discord.HTTPException, discord.NotFound):
        pass


class _TypoSuggestViewBase(discord.ui.View):
    def __init__(self, bot: commands.Bot, *, author_id: int, original: discord.Message, timeout: float):
        """Stores the bot, the author, and the message that will be rerun, because yes and no buttons share the author check and the original message."""
        super().__init__(timeout=timeout)
        self.bot = bot
        self.author_id = author_id
        self.original = original
        self.hint_message: discord.Message | None = None
        self._resolved = False

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """Allows that author and tells anyone else the hint is not theirs, because only the member who typed the command may accept the suggestion."""
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(COMMAND_TYPO_NOT_YOURS, ephemeral=True)
            return False
        return True

    async def _cleanup(self) -> None:
        """Marks the view finished and deletes the hint message, because a declined or expired hint should leave the channel."""
        self._resolved = True
        self.stop()
        await _safe_delete(self.hint_message)

    async def _accept(self, interaction: discord.Interaction, suggested_name: str) -> None:
        """Removes the hint and invokes the original message under the corrected name, because accepting a suggestion should run the command the member meant."""
        if self._resolved:
            await interaction.response.defer()
            return
        self._resolved = True
        self.stop()
        await interaction.response.defer()
        await _safe_delete(interaction.message)
        self.hint_message = None
        await invoke_corrected_command(self.bot, self.original, suggested_name)

    async def _decline(self, interaction: discord.Interaction) -> None:
        """Acknowledges the press and cleans up the hint, because declining means the member wants the hint gone and the command left unrun."""
        if self._resolved:
            await interaction.response.defer()
            return
        await interaction.response.defer()
        await self._cleanup()

    async def on_timeout(self) -> None:
        """Cleans up the view when nobody pressed a button, because an ignored suggestion should disappear with the other hints."""
        if not self._resolved:
            await self._cleanup()


class CommandTypoView(_TypoSuggestViewBase):
    def __init__(self, bot: commands.Bot, *, author_id: int, original: discord.Message, suggested_name: str, timeout: float):
        """Stores that one suggested command name, because a single close match is a yes or no question."""
        super().__init__(bot, author_id=author_id, original=original, timeout=timeout)
        self.suggested_name = suggested_name

    @discord.ui.button(label=COMMAND_TYPO_YES, style=discord.ButtonStyle.success)
    async def yes_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Accepts the view with that name, because yes means run the suggested command."""
        await self._accept(interaction, self.suggested_name)

    @discord.ui.button(label=COMMAND_TYPO_NO, style=discord.ButtonStyle.secondary)
    async def no_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Declines the view, because no means leave the typed command alone."""
        await self._decline(interaction)


class CommandMultiSuggestView(_TypoSuggestViewBase):
    def __init__(self, bot: commands.Bot, *, author_id: int, original: discord.Message, suggestions: list[str], timeout: float):
        """Adds a button per suggestion and a decline button, because several close matches are shown as one button each."""
        super().__init__(bot, author_id=author_id, original=original, timeout=timeout)
        for name in suggestions:
            self.add_item(_SuggestionButton(name))
        self.add_item(_DeclineButton())


class _SuggestionButton(discord.ui.Button):
    def __init__(self, command_name: str):
        """Stores that command name and sets the label, because each suggestion button is labeled with the command the member would run."""
        label = f'{COMMAND_PREFIX}{command_name}'
        super().__init__(label=label if len(label) <= 80 else command_name[:80], style=discord.ButtonStyle.primary)
        self.command_name = command_name

    async def callback(self, interaction: discord.Interaction):
        """Accepts the parent view with this button's command name, because pressing a suggestion runs that command."""
        if isinstance(self.view, CommandMultiSuggestView):
            await self.view._accept(interaction, self.command_name)


class _DeclineButton(discord.ui.Button):
    def __init__(self):
        """Creates the decline button, because the member needs a way to dismiss every suggestion at once."""
        super().__init__(label=COMMAND_TYPO_NO, style=discord.ButtonStyle.secondary)

    async def callback(self, interaction: discord.Interaction):
        """Declines the parent view, because decline on a list of suggestions does the same cleanup as a single no."""
        if isinstance(self.view, CommandMultiSuggestView):
            await self.view._decline(interaction)
