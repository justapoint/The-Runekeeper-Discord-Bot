# Runs those two operations after the password check, because wiping the economy or purging members can destroy the server's data, so the steps stay isolated.

"""Global member purge and economy wipe."""
from __future__ import annotations
import asyncio
import discord
from config import GLOBAL_ECONOMY_WIPE_PASSWORD, GLOBAL_PURGE_PASSWORD
from utils.database import db
from utils.messages import OWNER_ECONOMY_WIPE_BACKUP_FAILED, OWNER_ECONOMY_WIPE_BACKUP_OK, OWNER_ECONOMY_WIPE_BUSY, OWNER_ECONOMY_WIPE_CANCELLED, OWNER_ECONOMY_WIPE_DONE, OWNER_ECONOMY_WIPE_MATH_WRONG, OWNER_ECONOMY_WIPE_MODAL_TITLE, OWNER_ECONOMY_WIPE_PASSWORD_WRONG, OWNER_ECONOMY_WIPE_STARTED, OWNER_ECONOMY_WIPE_STEP_CONFIRM, OWNER_ECONOMY_WIPE_TIMEOUT, OWNER_ONLY_GUILD, OWNER_PURGE_BUSY, OWNER_PURGE_CANCELLED, OWNER_PURGE_DONE, OWNER_PURGE_MATH_WRONG, OWNER_PURGE_MODAL_TITLE, OWNER_PURGE_PASSWORD_WRONG, OWNER_PURGE_STARTED, OWNER_PURGE_STEP_CONFIRM, OWNER_PURGE_TIMEOUT
from utils.settings import ECONOMY_WIPE_COINS, OWNER_PURGE_KICK_DELAY_SECONDS
from utils.temp_messages import send_temp_message

import re

from ids import OWNER_ID

_SPOILER_RE = re.compile(r'^\|\|(.+)\|\|$', re.DOTALL)


def is_server_owner(member: discord.Member) -> bool:
    if not member or not member.guild:
        return False
    if member.id == member.guild.owner_id:
        return True
    if OWNER_ID and member.id == OWNER_ID:
        return True
    return False


def is_purge_protected(member: discord.Member) -> bool:
    if member.bot:
        return True
    if member.id == member.guild.owner_id:
        return True
    if OWNER_ID and member.id == OWNER_ID:
        return True
    return False


def extract_spoiler_password(raw: str) -> str:
    """Pulls the password out of spoiler bars. A plain password is handled by the caller, so this returns an empty string."""
    spoiler_match = _SPOILER_RE.match((raw or '').strip())
    return spoiler_match.group(1).strip() if spoiler_match else ''

class GlobalOpsMixin:
    """Dangerous global operations: the purge and the economy wipe."""

    async def _handle_global_purge(self, ctx):
        if not ctx.guild:
            return
        if not isinstance(ctx.author, discord.Member) or not is_server_owner(ctx.author):
            await send_temp_message(ctx, OWNER_ONLY_GUILD)
            return
        if self._purge_running:
            await send_temp_message(ctx, OWNER_PURGE_BUSY)
            return

        async def on_confirmed(interaction: discord.Interaction, prompt: discord.Message | None) -> None:
            await self._execute_global_purge(interaction, prompt)
        await self._send_owner_confirm_prompt(ctx, prompt_text=OWNER_PURGE_STEP_CONFIRM, modal_title=OWNER_PURGE_MODAL_TITLE, password_expected=GLOBAL_PURGE_PASSWORD, math_wrong_text=OWNER_PURGE_MATH_WRONG, password_wrong_text=OWNER_PURGE_PASSWORD_WRONG, cancel_text=OWNER_PURGE_CANCELLED, timeout_text=OWNER_PURGE_TIMEOUT, on_confirmed=on_confirmed)

    async def _execute_global_purge(self, interaction: discord.Interaction, prompt: discord.Message | None) -> None:
        if self._purge_running:
            await interaction.followup.send(OWNER_PURGE_BUSY, ephemeral=True)
            return
        if interaction.guild is None:
            return
        self._purge_running = True
        try:
            if prompt is not None:
                await prompt.edit(content=OWNER_PURGE_STARTED, view=None)
            else:
                await interaction.followup.send(OWNER_PURGE_STARTED)
            result = await self._run_global_purge(interaction.guild)
            done = OWNER_PURGE_DONE.format(kicked=result['kicked'], kick_failed=result['kick_failed'])
            if prompt is not None:
                await prompt.edit(content=done, view=None)
            else:
                await interaction.followup.send(done)
        except Exception as e:
            text = f'  : {e}'
            try:
                if prompt is not None:
                    await prompt.edit(content=text, view=None)
                else:
                    await interaction.followup.send(text)
            except discord.HTTPException:
                pass
        finally:
            self._purge_running = False

    async def _handle_economy_wipe(self, ctx):
        if not ctx.guild:
            return
        if not isinstance(ctx.author, discord.Member) or not is_server_owner(ctx.author):
            await send_temp_message(ctx, OWNER_ONLY_GUILD)
            return
        if self._economy_wipe_running:
            await send_temp_message(ctx, OWNER_ECONOMY_WIPE_BUSY)
            return

        async def on_confirmed(interaction: discord.Interaction, prompt: discord.Message | None) -> None:
            await self._execute_economy_wipe(interaction, prompt)
        await self._send_owner_confirm_prompt(ctx, prompt_text=OWNER_ECONOMY_WIPE_STEP_CONFIRM.format(coins=ECONOMY_WIPE_COINS), modal_title=OWNER_ECONOMY_WIPE_MODAL_TITLE, password_expected=GLOBAL_ECONOMY_WIPE_PASSWORD, math_wrong_text=OWNER_ECONOMY_WIPE_MATH_WRONG, password_wrong_text=OWNER_ECONOMY_WIPE_PASSWORD_WRONG, cancel_text=OWNER_ECONOMY_WIPE_CANCELLED, timeout_text=OWNER_ECONOMY_WIPE_TIMEOUT, on_confirmed=on_confirmed)

    async def _execute_economy_wipe(self, interaction: discord.Interaction, prompt: discord.Message | None) -> None:
        if self._economy_wipe_running:
            await interaction.followup.send(OWNER_ECONOMY_WIPE_BUSY, ephemeral=True)
            return
        self._economy_wipe_running = True

        async def _set_status(text: str) -> None:
            if prompt is not None:
                await prompt.edit(content=text, view=None)
            else:
                await interaction.followup.send(text)
        try:
            await _set_status(OWNER_ECONOMY_WIPE_STARTED)
            backup_cog = self.bot.get_cog('DatabaseBackup')
            if backup_cog is None:
                await _set_status(OWNER_ECONOMY_WIPE_BACKUP_FAILED.format(reason=""))  # Extra reason text. A blank reason leaves that spot empty.
                return
            backup_result = await backup_cog._run_backup_cycle()
            if backup_result != 'sent':
                reason_map = {'channel_missing': "", 'error': ""}
                reason = reason_map.get(backup_result, backup_result or 'неизвестно')
                await _set_status(OWNER_ECONOMY_WIPE_BACKUP_FAILED.format(reason=reason))
                return
            await _set_status(OWNER_ECONOMY_WIPE_BACKUP_OK)
            result = await db.wipe_economy_duel_data(ECONOMY_WIPE_COINS)
            await _set_status(OWNER_ECONOMY_WIPE_DONE.format(**result))
        except Exception as e:
            try:
                await _set_status(f'  : {e}')
            except discord.HTTPException:
                pass
        finally:
            self._economy_wipe_running = False

    async def _run_global_purge(self, guild: discord.Guild) -> dict:
        tracked_ids = await db.get_all_tracked_user_ids()
        kick_targets: list[discord.Member] = []
        for member in list(guild.members):
            if is_purge_protected(member):
                continue
            if member.id not in tracked_ids:
                kick_targets.append(member)
        kicked = 0
        kick_failed = 0
        for member in kick_targets:
            try:
                await member.kick(reason="")  # Audit-log note on the kick. A blank note is allowed.
                kicked += 1
            except (discord.Forbidden, discord.HTTPException) as e:
                kick_failed += 1
            await asyncio.sleep(OWNER_PURGE_KICK_DELAY_SECONDS)
        return {'kicked': kicked, 'kick_failed': kick_failed}
