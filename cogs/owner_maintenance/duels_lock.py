# Flips that lock, hides the duelist button, and unloads the duel commands, because duels sometimes have to stop without deleting inventories or history.

"""Duel switch: hides the role and the mini-games while the stored data stays."""

from __future__ import annotations

import asyncio

import discord
from discord.ext import commands

from config import GLOBAL_ECONOMY_WIPE_PASSWORD
from ids import ROLE_INTERESTS_DUELIST_ID
from utils.database import db
from utils.economy_gates import (
    DuelsLocked,
    apply_prefix_command_lock,
    duels_enabled,
    restore_locked_slash_commands,
    strip_locked_slash_commands,
)
from utils.messages import (
    OWNER_DUELS_LOCK_BUSY,
    OWNER_DUELS_LOCK_CANCELLED,
    OWNER_DUELS_LOCK_DONE,
    OWNER_DUELS_LOCK_MATH_WRONG,
    OWNER_DUELS_LOCK_MODAL_TITLE,
    OWNER_DUELS_LOCK_PASSWORD_WRONG,
    OWNER_DUELS_LOCK_STARTED,
    OWNER_DUELS_LOCK_STEP_CONFIRM,
    OWNER_DUELS_LOCK_TIMEOUT,
    OWNER_DUELS_UNLOCK_DONE,
    OWNER_DUELS_UNLOCK_STARTED,
    OWNER_DUELS_UNLOCK_STEP_CONFIRM,
    OWNER_ONLY_GUILD,
)
from utils.settings import OWNER_SYNC_DELAY_SECONDS
from utils.temp_messages import send_temp_message

from .global_ops import is_server_owner


class DuelsLockMixin:
    async def cog_load(self):
        self.bot.add_check(self._duels_lock_check)

    async def cog_unload(self):
        self.bot.remove_check(self._duels_lock_check)

    async def _duels_lock_check(self, ctx: commands.Context) -> bool:
        if ctx.command is None:
            return True
        from utils.economy_gates import LOCKED_PREFIX_COMMANDS
        if ctx.command.name in LOCKED_PREFIX_COMMANDS and not duels_enabled():
            raise DuelsLocked()
        return True

    @commands.Cog.listener()
    async def on_ready(self):
        apply_prefix_command_lock(self.bot, enabled=duels_enabled())

    async def _handle_duels_lock(self, ctx):
        if not ctx.guild:
            return
        if not isinstance(ctx.author, discord.Member) or not is_server_owner(ctx.author):
            await send_temp_message(ctx, OWNER_ONLY_GUILD)
            return
        if self._duels_lock_running:
            await send_temp_message(ctx, OWNER_DUELS_LOCK_BUSY)
            return

        currently_enabled = await db.get_duels_enabled()
        prompt = (
            OWNER_DUELS_LOCK_STEP_CONFIRM if currently_enabled
            else OWNER_DUELS_UNLOCK_STEP_CONFIRM
        )

        async def on_confirmed(interaction: discord.Interaction, prompt_msg: discord.Message | None) -> None:
            await self._execute_duels_lock(interaction, prompt_msg)

        await self._send_owner_confirm_prompt(
            ctx,
            prompt_text=prompt,
            modal_title=OWNER_DUELS_LOCK_MODAL_TITLE,
            password_expected=GLOBAL_ECONOMY_WIPE_PASSWORD,
            math_wrong_text=OWNER_DUELS_LOCK_MATH_WRONG,
            password_wrong_text=OWNER_DUELS_LOCK_PASSWORD_WRONG,
            cancel_text=OWNER_DUELS_LOCK_CANCELLED,
            timeout_text=OWNER_DUELS_LOCK_TIMEOUT,
            on_confirmed=on_confirmed,
        )

    async def _execute_duels_lock(
        self,
        interaction: discord.Interaction,
        prompt: discord.Message | None,
    ) -> None:
        if self._duels_lock_running:
            await interaction.followup.send(OWNER_DUELS_LOCK_BUSY, ephemeral=True)
            return
        self._duels_lock_running = True

        async def _set_status(text: str) -> None:
            if prompt is not None:
                await prompt.edit(content=text, view=None)
            else:
                await interaction.followup.send(text)

        try:
            currently_enabled = await db.get_duels_enabled()
            enable = not currently_enabled
            await _set_status(
                OWNER_DUELS_UNLOCK_STARTED if enable else OWNER_DUELS_LOCK_STARTED
            )
            await db.set_duels_enabled(enable)
            apply_prefix_command_lock(self.bot, enabled=enable)
            if enable:
                await restore_locked_slash_commands(self.bot)
            else:
                strip_locked_slash_commands(self.bot)
            try:
                from main import sync_app_commands
                await sync_app_commands(self.bot)
            except Exception as e:
                print(f'Duels lock: slash sync failed: {e}')

            roles_removed = 0
            roles_failed = 0
            if not enable and interaction.guild is not None:
                roles_removed, roles_failed = await self._strip_duelist_roles(
                    interaction.guild,
                )

            await self._refresh_duels_lock_panels()
            if enable:
                await _set_status(OWNER_DUELS_UNLOCK_DONE)
            else:
                await _set_status(OWNER_DUELS_LOCK_DONE.format(
                    roles_removed=roles_removed,
                    roles_failed=roles_failed,
                ))
        except Exception as e:
            try:
                await _set_status(f'  : {e}')
            except discord.HTTPException:
                pass
        finally:
            self._duels_lock_running = False

    async def _strip_duelist_roles(self, guild: discord.Guild) -> tuple[int, int]:
        role = guild.get_role(ROLE_INTERESTS_DUELIST_ID)
        if role is None:
            return 0, 0
        removed = 0
        failed = 0
        for member in list(role.members):
            try:
                # Audit-log note for removing the duelist role. Write it inside reason="". A blank note is allowed.
                await member.remove_roles(role, reason="")
                removed += 1
            except (discord.Forbidden, discord.HTTPException):
                failed += 1
            await asyncio.sleep(OWNER_SYNC_DELAY_SECONDS)
        return removed, failed

    async def _refresh_duels_lock_panels(self) -> None:
        roles_cog = self.bot.get_cog('RoleAssignment')
        if roles_cog is not None and hasattr(roles_cog, 'refresh_interests_panel'):
            await roles_cog.refresh_interests_panel()
        commands_cog = self.bot.get_cog('BotCommandsChannel')
        if commands_cog is not None and hasattr(commands_cog, 'refresh_panel'):
            await commands_cog.refresh_panel()
        list_cog = self.bot.get_cog('CommandsList')
        if list_cog is not None and hasattr(list_cog, 'refresh_panel'):
            await list_cog.refresh_panel()
