# Listens for those Discord events and posts them into the audit channels from .env, because moderators need a written trail of joins, bans, role edits, nicknames, avatars, and voice moves.

"""Audit log: joins, leaves, roles, and voice."""

import asyncio
import sys
from datetime import datetime

import discord
from discord.ext import commands

from ids import AUDIT_AVATAR_NICK_ID, AUDIT_JOIN_ID, AUDIT_BAN_LEAVE_ID, AUDIT_ROLES_PERMISSIONS_ID, AUDIT_VOICE_ID
from utils.settings import AUDIT_MIN_INTERVAL_SECONDS


class AuditMemberMixin:

    @commands.Cog.listener()
    async def on_member_update(self, before, after):
        """Posts an embed when a member's avatar changes, because avatar and nickname changes belong in the audit channel."""
        if before.avatar != after.avatar:
            if AUDIT_AVATAR_NICK_ID:
                embed = discord.Embed(
                    title="",
                    color=discord.Color.blue(),
                    timestamp=datetime.utcnow()
                )
                embed.add_field(name="", value=f'{after.mention} ({after.id})', inline=False)
                if before.avatar:
                    old_url = str(before.avatar.replace(size=256))
                    embed.set_thumbnail(url=old_url)
                    embed.add_field(name="", value=f'[]({old_url})', inline=False)
                else:
                    embed.add_field(name="", value="", inline=False)
                if after.avatar:
                    new_url = str(after.avatar.replace(size=256))
                    embed.set_image(url=new_url)
                    embed.add_field(name="", value=f'[]({new_url})', inline=False)
                else:
                    embed.add_field(name="", value="", inline=False)
                await self.send_audit_log(AUDIT_AVATAR_NICK_ID, embed)

        if before.display_name != after.display_name:
            if AUDIT_AVATAR_NICK_ID:
                embed = discord.Embed(
                    title="",
                    color=discord.Color.blue(),
                    timestamp=datetime.utcnow()
                )
                embed.add_field(name="", value=f'{after.mention} ({after.id})', inline=False)
                embed.add_field(name="", value=before.display_name or "", inline=True)
                embed.add_field(name="", value=after.display_name or "", inline=True)
                await self.send_audit_log(AUDIT_AVATAR_NICK_ID, embed)

        if before.roles != after.roles:
            if AUDIT_ROLES_PERMISSIONS_ID:
                added_roles = [role for role in after.roles if role not in before.roles]
                removed_roles = [role for role in before.roles if role not in after.roles]

                if added_roles or removed_roles:
                    embed = discord.Embed(
                        title="",
                        color=discord.Color.blue(),
                        timestamp=datetime.utcnow()
                    )
                    embed.add_field(name="", value=f'{after.mention} ({after.id})', inline=False)

                    if added_roles:
                        roles_list = ', '.join([role.mention for role in added_roles])
                        embed.add_field(name="", value=roles_list, inline=False)

                    if removed_roles:
                        roles_list = ', '.join([role.mention for role in removed_roles])
                        embed.add_field(name="", value=roles_list, inline=False)

                    try:
                        async for entry in after.guild.audit_logs(limit=5, action=discord.AuditLogAction.member_role_update):
                            if entry.target.id == after.id:
                                if entry.user:
                                    embed.add_field(name="", value=f'{entry.user.mention} ({entry.user.id})', inline=False)
                                break
                    except Exception as e:
                        print(f'Audit on_member_update audit_logs failed: {e}', file=sys.stderr)

                    await self.send_audit_log(AUDIT_ROLES_PERMISSIONS_ID, embed)

    @commands.Cog.listener()
    async def on_member_join(self, member):
        """Posts the new member, their account date, and the member count, because joins are a separate audit stream from leaves."""
        if not AUDIT_JOIN_ID:
            return

        embed = discord.Embed(
            title="",
            color=discord.Color.green(),
            timestamp=datetime.utcnow()
        )
        embed.add_field(name="", value=f'{member.mention} ({member.id})', inline=False)
        embed.add_field(name="", value=member.created_at.strftime('%d.%m.%Y %H:%M'), inline=True)
        embed.add_field(name="", value=member.guild.member_count, inline=True)
        
        if member.avatar:
            embed.set_thumbnail(url=str(member.avatar.replace(size=256)))

        await self.send_audit_log(AUDIT_JOIN_ID, embed)

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        """Posts the member, their dates, the member count, and their roles, because a leave should keep who left and which roles they held."""
        if not AUDIT_BAN_LEAVE_ID:
            return

        embed = discord.Embed(
            title="",
            color=discord.Color.orange(),
            timestamp=datetime.utcnow()
        )
        embed.add_field(name="", value=f'{member.display_name} ({member.id})', inline=False)
        embed.add_field(name="", value=member.created_at.strftime('%d.%m.%Y %H:%M') if member.created_at else '-', inline=True)
        embed.add_field(name="", value=member.joined_at.strftime('%d.%m.%Y %H:%M') if member.joined_at else '-', inline=True)
        embed.add_field(name="", value=member.guild.member_count, inline=True)
        
        roles = [role.mention for role in member.roles[1:]] if len(member.roles) > 1 else [""]
        embed.add_field(name="", value=', '.join(roles[:10]) if len(roles) <= 10 else ', '.join(roles[:10]) + f'   {len(roles) - 10}', inline=False)
        
        if member.avatar:
            embed.set_thumbnail(url=str(member.avatar.replace(size=256)))

        await self.send_audit_log(AUDIT_BAN_LEAVE_ID, embed)

    @commands.Cog.listener()
    async def on_member_ban(self, guild, user):
        """Posts the banned user and the ban reason when Discord still has it, because a ban is recorded apart from an ordinary leave."""
        if not AUDIT_BAN_LEAVE_ID:
            return

        embed = discord.Embed(
            title="",
            color=discord.Color.red(),
            timestamp=datetime.utcnow()
        )
        embed.add_field(name="", value=f'{user} ({user.id})', inline=False)
        try:
            embed.add_field(name="", value=user.created_at.strftime('%d.%m.%Y %H:%M'), inline=True)
        except Exception:
            pass
        if user.avatar:
            embed.set_thumbnail(url=str(user.avatar.replace(size=256)))
        try:
            ban_entry = await guild.fetch_ban(user)
            if ban_entry.reason:
                embed.add_field(name="", value=ban_entry.reason, inline=False)
        except Exception as e:
            print(f'Audit on_member_ban fetch_ban failed: {e}', file=sys.stderr)

        await self.send_audit_log(AUDIT_BAN_LEAVE_ID, embed)


class AuditVoiceMixin:

    @commands.Cog.listener()
    async def on_guild_channel_create(self, channel):
        """Posts the new voice channel and the creator stored by the voice cog, because a new personal voice room should say who opened it."""
        if not AUDIT_VOICE_ID or not isinstance(channel, discord.VoiceChannel):
            return

        if channel.name.startswith(""):
            await asyncio.sleep(0.5)
            creator_id = None
            cog = self.bot.get_cog('VoiceChannels')
            if cog and channel.id in getattr(cog, 'created_channels', {}):
                creator_id = cog.created_channels[channel.id].get('creator_id')

            embed = discord.Embed(
                title="",
                color=discord.Color.green(),
                timestamp=datetime.utcnow()
            )
            embed.add_field(name="", value=f'{channel.name} ({channel.id})', inline=False)

            if creator_id:
                creator = self.bot.get_user(creator_id)
                embed.add_field(name="", value=f'{creator.mention if creator else ""} ({creator_id})', inline=False)

            embed.add_field(name="", value=channel.category.name if channel.category else "", inline=True)
            embed.add_field(name="", value=channel.user_limit or "", inline=True)
            await self.send_audit_log(AUDIT_VOICE_ID, embed)

    @commands.Cog.listener()
    async def on_guild_channel_update(self, before, after):
        """Posts the channel when its category changed, because moving a personal room between categories is an audit event."""
        if not AUDIT_VOICE_ID or not isinstance(after, discord.VoiceChannel):
            return

        if after.name.startswith(""):
            changes = []
            if before.category != after.category:
                old_cat = before.category.name if before.category else ""
                new_cat = after.category.name if after.category else ""
                changes.append(f'**:** {old_cat} → {new_cat}')

            if changes:
                embed = discord.Embed(
                    title="",
                    color=discord.Color.blue(),
                    timestamp=datetime.utcnow()
                )
                embed.add_field(name="", value=f'{after.name} ({after.id})', inline=False)
                embed.add_field(name="", value='\n'.join(changes), inline=False)
                await self.send_audit_log(AUDIT_VOICE_ID, embed)

    @commands.Cog.listener()
    async def on_guild_role_update(self, before, after):
        """Posts each of those changes on the role, because role name, color, and permission edits need their own audit channel."""
        if not AUDIT_ROLES_PERMISSIONS_ID:
            return

        changes = []

        if before.name != after.name:
            changes.append(f'**:** {before.name} → {after.name}')

        if before.color != after.color:
            changes.append(f'**:** {before.color} → {after.color}')

        if before.permissions != after.permissions:
            added_perms = []
            removed_perms = []

            all_permissions = [
                'administrator', 'manage_guild', 'manage_roles', 'manage_channels',
                'manage_messages', 'manage_nicknames', 'manage_emojis', 'manage_webhooks',
                'kick_members', 'ban_members', 'moderate_members', 'view_audit_log',
                'create_instant_invite', 'change_nickname', 'send_messages', 'send_messages_in_threads',
                'embed_links', 'attach_files', 'read_message_history', 'mention_everyone',
                'use_external_emojis', 'add_reactions', 'connect', 'speak', 'mute_members',
                'deafen_members', 'move_members', 'use_voice_activation', 'priority_speaker'
            ]

            for perm in all_permissions:
                before_perm = getattr(before.permissions, perm, False)
                after_perm = getattr(after.permissions, perm, False)
                
                if before_perm != after_perm:
                    perm_name = perm.replace('_', ' ').title()
                    if after_perm:
                        added_perms.append(perm_name)
                    else:
                        removed_perms.append(perm_name)

            if added_perms:
                changes.append(f'** :** {", ".join(added_perms[:10])}')
            if removed_perms:
                changes.append(f'** :** {", ".join(removed_perms[:10])}')

        if before.hoist != after.hoist:
            changes.append(f'** :** {"" if after.hoist else ""}')

        if before.mentionable != after.mentionable:
            changes.append(f'**:** {"" if after.mentionable else ""}')

        if changes:
            embed = discord.Embed(
                title="",
                color=discord.Color.orange(),
                timestamp=datetime.utcnow()
            )
            embed.add_field(name="", value=f'{after.mention} ({after.id})', inline=False)
            embed.add_field(name="", value='\n'.join(changes), inline=False)

            try:
                async for entry in after.guild.audit_logs(limit=5, action=discord.AuditLogAction.role_update):
                    if entry.target.id == after.id:
                        if entry.user:
                            embed.add_field(name="", value=f'{entry.user.mention} ({entry.user.id})', inline=False)
                        break
            except Exception as e:
                print(f'Audit on_guild_role_update audit_logs failed: {e}', file=sys.stderr)

            await self.send_audit_log(AUDIT_ROLES_PERMISSIONS_ID, embed)


class Audit(AuditMemberMixin, AuditVoiceMixin, commands.Cog):

    def __init__(self, bot):
        """Stores the bot and the last send time for each audit channel, because audit posts have to be paced so Discord does not rate-limit the channels."""
        self.bot = bot
        self._last_send_ts = {}

    async def send_audit_log(self, channel_id, embed):
        """Waits out the interval and sends the embed to that channel, because every audit event shares one send path with a minimum gap."""
        if not channel_id:
            return
        channel = self.bot.get_channel(channel_id)
        if channel:
            try:
                now = asyncio.get_event_loop().time()
                last = self._last_send_ts.get(channel_id, 0.0)
                delta = now - last
                if delta < AUDIT_MIN_INTERVAL_SECONDS:
                    await asyncio.sleep(AUDIT_MIN_INTERVAL_SECONDS - delta)
                await channel.send(embed=embed)
                self._last_send_ts[channel_id] = asyncio.get_event_loop().time()
            except Exception as e:
                print(f'Audit send_audit_log failed: {e}', file=sys.stderr)


async def setup(bot):
    """Adds the Audit cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(Audit(bot))
