# Builds a persistent button per guild tuple and toggles that role on click, because the guild button has to survive a restart, so its click handler cannot live only inside the message send.

import discord

from utils.messages import (
    ROLE_ERROR_NOT_CONFIGURED,
    ROLE_ERROR_NOT_FOUND,
    ROLE_ERROR_NO_PERMISSIONS,
    ROLE_ERROR_ROLE_ASSIGN,
    ROLE_ERROR_USER_INFO,
    ROLE_ERROR_GUILD_INFO,
    ROLE_ERROR_ON_COOLDOWN,
    ROLE_SUCCESS_ADDED,
    ROLE_SUCCESS_REMOVED,
    ROLE_SUCCESS_REMOVED_WITH_SECONDARY,
)
from utils.role_entries import check_role_button_cooldown, GUILD_SECONDARY_ROLE_IDS
from utils.temp_messages import send_temp_message


class GuildsRoleView(discord.ui.View):
    """Buttons that grant and remove guild roles."""

    def __init__(self, bot, entries):
        # entries come from GUILD_ENTRIES. One tuple is one button. Copy a tuple to add another guild.
        """Builds a persistent button for every entry that has a label and an id, because each guild tuple is one button, and the buttons have to survive a restart."""
        super().__init__(timeout=None)
        self.bot = bot
        for _filename, _text, role_id, label, custom_id in entries:
            shown = (label or "").strip() or None
            if shown is None or not custom_id:
                continue
            button = discord.ui.Button(
                label=shown,
                style=discord.ButtonStyle.primary,
                custom_id=custom_id,
            )
            button.callback = self._make_callback(role_id)
            self.add_item(button)

    def _make_callback(self, role_id):
        """Returns the click handler for that role, because each button closes over its own role id."""
        async def callback(interaction: discord.Interaction):
            """Toggles that role for the member who clicked, because discord calls the button with the interaction, and the role id is already chosen."""
            await self._toggle_role(interaction, role_id)
        return callback

    async def _toggle_role(self, interaction: discord.Interaction, role_id: int | None):
        """Checks the cooldown, then adds the role or removes it together with its secondary roles, because a click grants the guild role or takes it off, and leaving the guild also takes the tool roles."""
        remaining = check_role_button_cooldown(interaction.user.id)
        if remaining is not None:
            await send_temp_message(interaction, ROLE_ERROR_ON_COOLDOWN.format(seconds=remaining))
            return
        if not role_id:
            await send_temp_message(interaction, ROLE_ERROR_NOT_CONFIGURED)
            return
        if not isinstance(interaction.user, discord.Member):
            await send_temp_message(interaction, ROLE_ERROR_USER_INFO)
            return
        guild = interaction.guild
        if not guild:
            await send_temp_message(interaction, ROLE_ERROR_GUILD_INFO)
            return
        role = guild.get_role(role_id)
        if not role:
            await send_temp_message(interaction, ROLE_ERROR_NOT_FOUND.format(role_id=role_id))
            return
        try:
            if role in interaction.user.roles:
                roles_to_remove = [role]
                member_role_ids = {r.id for r in interaction.user.roles}
                for secondary_id in GUILD_SECONDARY_ROLE_IDS.get(role_id, []):
                    if secondary_id in member_role_ids:
                        secondary_role = guild.get_role(secondary_id)
                        if secondary_role:
                            roles_to_remove.append(secondary_role)
                await interaction.user.remove_roles(*roles_to_remove)
                if len(roles_to_remove) > 1:
                    await send_temp_message(
                        interaction,
                        ROLE_SUCCESS_REMOVED_WITH_SECONDARY.format(mention=role.mention),
                    )
                else:
                    await send_temp_message(interaction, ROLE_SUCCESS_REMOVED.format(mention=role.mention))
            else:
                await interaction.user.add_roles(role)
                await send_temp_message(interaction, ROLE_SUCCESS_ADDED.format(mention=role.mention))
        except discord.Forbidden:
            await send_temp_message(interaction, ROLE_ERROR_NO_PERMISSIONS)
        except discord.HTTPException as e:
            await send_temp_message(interaction, ROLE_ERROR_ROLE_ASSIGN.format(error=e))

