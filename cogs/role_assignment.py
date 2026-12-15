# Posts one message, one picture, and the role buttons, and it refreshes that panel when duels lock, because on startup the bot has to post the role panel, because the buttons only exist on a message the bot sent.

import discord
from discord.ext import commands
from pathlib import Path
from ids import ROLE_CHANNEL_PROGRAMMING_ID, ROLE_INTERESTS_DUELIST_ID
from utils.messages import (
    ROLE_CHANNEL_1_HEADER,
    ROLE_CHANNEL_EXPLANATION,
    ROLE_ERROR_NOT_CONFIGURED,
    ROLE_ERROR_NOT_FOUND,
    ROLE_ERROR_NO_PERMISSIONS, ROLE_ERROR_ROLE_ASSIGN, ROLE_ERROR_USER_INFO,
    ROLE_ERROR_GUILD_INFO, ROLE_ERROR_ON_COOLDOWN,
    ROLE_SUCCESS_ADDED, ROLE_SUCCESS_REMOVED
)
from utils.panel_sync import PanelMessageSpec, ensure_channel_panel
from utils.role_entries import (
    ROLE_CHANNEL_1_ENTRIES,
    check_role_button_cooldown,
)
from utils.temp_messages import send_temp_message

# One role panel: a message, a picture, then buttons.
# Copy this dict to post the same kind of panel in another channel.
# channel_id 0 skips the panel. entries is the button list in utils/role_entries.py.
ROLE_PANELS = [
    {
        'key': 'roles_main',
        'channel_id': ROLE_CHANNEL_PROGRAMMING_ID,
        'image': Path('assets/code lang.png'),
        'header': ROLE_CHANNEL_1_HEADER,
        'entries': ROLE_CHANNEL_1_ENTRIES,
        'label': 'Roles',
    },
]


def _visible_entries(entries):
    # The duelist button is hidden while duels are locked, so the panel matches the feature.
    """Returns the button rows, without the duelist role while duels are locked, because the duelist button is hidden while duels are locked, so the panel matches the feature."""
    from utils.economy_gates import duels_enabled
    if duels_enabled():
        return entries
    return [row for row in entries if row[1] != ROLE_INTERESTS_DUELIST_ID]


class DynamicRoleView(discord.ui.View):
    """One view for every role button."""
    def __init__(self, bot, role_entries):
        """Adds a persistent button for each entry that has a label or an emoji, because every role button on the panel is built from the entry list."""
        super().__init__(timeout=None)
        self.bot = bot
        for label, role_id, emoji in role_entries:
            shown = (label or "").strip() or None
            if shown is None and not emoji:
                continue
            button_key = str(role_id) if role_id else (shown or "role").encode('utf-8').hex()[:24]
            button = discord.ui.Button(
                label=shown,
                emoji=emoji,
                style=discord.ButtonStyle.primary,
                custom_id=f'dyn_role_{button_key}',
            )
            button.callback = self.make_callback(role_id)
            self.add_item(button)

    def make_callback(self, role_id):
        """Returns the click handler for that role, because each button closes over its own role id."""
        async def callback(interaction: discord.Interaction):
            """Checks the cooldown, then adds or removes the role and confirms in a short message, because a click grants the role or takes it off."""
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
                    await interaction.user.remove_roles(role)
                    await send_temp_message(interaction, ROLE_SUCCESS_REMOVED.format(mention=role.mention))
                else:
                    from utils.economy_gates import duels_enabled
                    if role_id == ROLE_INTERESTS_DUELIST_ID and not duels_enabled():
                        await send_temp_message(interaction, ROLE_ERROR_NOT_FOUND.format(role_id=role_id))
                        return
                    await interaction.user.add_roles(role)
                    if role_id == ROLE_INTERESTS_DUELIST_ID:
                        from utils.database import db
                        try:
                            await db.start_afk_clock_if_idle(interaction.user.id)
                        except Exception as exc:
                            print(f'AFK clock on role button failed ({interaction.user.id}): {exc}')
                    await send_temp_message(interaction, ROLE_SUCCESS_ADDED.format(mention=role.mention))
            except discord.Forbidden:
                await send_temp_message(interaction, ROLE_ERROR_NO_PERMISSIONS)
            except discord.HTTPException as e:
                await send_temp_message(interaction, ROLE_ERROR_ROLE_ASSIGN.format(error=e))
        return callback


class RoleAssignmentReadyMixin:
    @commands.Cog.listener()
    async def on_ready(self):
        """Posts each role panel on startup, because the role buttons only exist on a message the bot posted."""
        for panel in ROLE_PANELS:
            await self._setup_channel(
                panel['key'],
                panel['channel_id'],
                panel['image'],
                panel['header'],
                _visible_entries(panel['entries']),
                panel['label'],
            )


class RoleAssignment(RoleAssignmentReadyMixin, commands.Cog):
    def __init__(self, bot):
        """Stores both, because the panel cog needs the bot and the folder where pictures live."""
        self.bot = bot
        self.base_path = Path(__file__).resolve().parent.parent

    async def _setup_channel(
        self,
        panel_key: str,
        channel_id,
        image_rel_path,
        header,
        entries,
        label: str,
        *,
        force: bool = False,
    ):
        """Posts that panel, and force rebuilds it when the button list changed, because one panel is a header, a picture, and the buttons, kept in sync with the channel."""
        if not channel_id:
            return
        channel = self.bot.get_channel(channel_id)
        if not channel or not isinstance(channel, discord.TextChannel):
            return

        image_path = self.base_path / image_rel_path
        view = DynamicRoleView(self.bot, entries)
        specs: list[PanelMessageSpec] = [
            PanelMessageSpec(content=header),
        ]
        if image_path.is_file():
            specs.append(PanelMessageSpec(file_path=image_path))
        specs.append(
            PanelMessageSpec(content=ROLE_CHANNEL_EXPLANATION, view=view)
        )

        try:
            await ensure_channel_panel(
                bot=self.bot,
                panel_key=panel_key,
                channel=channel,
                specs=specs,
                label=label,
                force=force,
                await_now=force,
            )
        except Exception:
            pass

    async def refresh_interests_panel(self) -> None:
        # Relocking duels hides or shows the duelist button on every role panel.
        """Rebuilds every role panel, because locking duels has to hide or show the duelist button without a restart."""
        for panel in ROLE_PANELS:
            await self._setup_channel(
                panel['key'],
                panel['channel_id'],
                panel['image'],
                panel['header'],
                _visible_entries(panel['entries']),
                panel['label'],
                force=True,
            )


async def setup(bot):
    """Adds the RoleAssignment cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(RoleAssignment(bot))
