# Holds the one lobby list and those steps. Copy a lobby dict to add a second lobby, because creating a room, moving the member, deleting an empty room, and restoring owners after restart are the mechanics.

"""Runtime helpers and mixins for personal voice channels."""

import asyncio
from datetime import datetime
from pathlib import Path

import discord
from discord.ext import commands

from ids import (
    AUDIT_VOICE_ID,
    CATEGORY_VOICE_CHANNELS_ID,
    CHANNEL_TEXT_ID,
    CHANNEL_VOICE_ID,
    MODERATOR_ROLE_ID,
    OWNER_ID,
)
from utils.database import db
from utils.messages import (
    VOICE_CHANNEL_EMBED_DESCRIPTION,
    VOICE_CHANNEL_EMBED_TITLE,
    VOICE_CHANNEL_ERROR_CREATE,
    VOICE_CHANNEL_ERROR_NO_PERMISSIONS_CREATE,
)
from utils.panel_sync import PanelMessageSpec, ensure_channel_panel
from utils.random_utils import choice
from utils.settings import VOICE_CHANNELS_CLEANUP_INTERVAL

# One lobby. People join lobby_id, the bot makes a room in category_id and moves them in.
# The room name is prefix plus a number. Copy this dict to add a second lobby.
# category_id 0 means "use the category the lobby already sits in".
VOICE_LOBBIES = [
    {
        'lobby_id': CHANNEL_VOICE_ID,
        'category_id': CATEGORY_VOICE_CHANNELS_ID,
        'prefix': 'Room ',
    },
]


def lobby_by_id(channel_id: int):
    for lobby in VOICE_LOBBIES:
        if lobby.get('lobby_id') and int(lobby['lobby_id']) == int(channel_id):
            return lobby
    return None


def matches_room_prefix(name: str) -> bool:
    return any(lobby.get('prefix') and name.startswith(lobby['prefix']) for lobby in VOICE_LOBBIES)


def all_lobby_ids() -> set[int]:
    return {int(lobby['lobby_id']) for lobby in VOICE_LOBBIES if lobby.get('lobby_id')}


def _category_for_lobby(bot, lobby):
    category = bot.get_channel(lobby['category_id']) if lobby.get('category_id') else None
    if isinstance(category, discord.CategoryChannel):
        return category
    template = bot.get_channel(lobby['lobby_id']) if lobby.get('lobby_id') else None
    fallback = getattr(template, 'category', None)
    if isinstance(fallback, discord.CategoryChannel):
        return fallback
    return None

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
VOICE_CHANNEL_PANEL_IMAGE_PATH = _PROJECT_ROOT / 'assets' / 'voice_channel_panel_bard.png'


def _send_voice_audit(bot, embed):
    """Sends the audit embed in the background so the panel stays responsive."""
    if not AUDIT_VOICE_ID:
        return

    async def _do_send():
        try:
            ch = bot.get_channel(AUDIT_VOICE_ID)
            if ch is None:
                ch = await bot.fetch_channel(AUDIT_VOICE_ID)
            if ch:
                await ch.send(embed=embed)
        except Exception:
            pass

    asyncio.create_task(_do_send())


def is_privileged(member: discord.Member) -> bool:
    if not isinstance(member, discord.Member):
        return False
    if OWNER_ID and member.id == OWNER_ID:
        return True
    if MODERATOR_ROLE_ID and any(role.id == MODERATOR_ROLE_ID for role in member.roles):
        return True
    return False


def user_can_manage_channel(bot: commands.Bot, member: discord.Member, channel: discord.VoiceChannel) -> bool:
    """The creator, a moderator, and the owner can all edit the channel while they are in it."""
    if not isinstance(member, discord.Member):
        return False
    voice = member.voice
    if voice is None or voice.channel is None or voice.channel.id != channel.id:
        return False
    if is_privileged(member):
        return True
    cog = bot.get_cog('VoiceChannels')
    if not cog:
        return False
    if getattr(cog, 'user_channels', {}).get(member.id) == channel.id:
        return True
    info = getattr(cog, 'created_channels', {}).get(channel.id) or {}
    return info.get('creator_id') == member.id


class VoiceChannelCleanupMixin:
    async def _delete_managed_channel(self, channel: discord.VoiceChannel) -> None:
        channel_name, channel_id = channel.name, channel.id
        await channel.delete()
        if AUDIT_VOICE_ID:
            embed = discord.Embed(title="", color=discord.Color.red(), timestamp=datetime.utcnow())
            embed.add_field(name="", value=f'{channel_name} ({channel_id})', inline=False)
            _send_voice_audit(self.bot, embed)
        self.created_channels.pop(channel_id, None)
        self.channel_banned_users.pop(channel_id, None)
        for user_id, owned_channel_id in list(self.user_channels.items()):
            if owned_channel_id == channel_id:
                self.user_channels.pop(user_id, None)
        await db.clear_voice_channel_owner_by_channel(channel_id)

    async def periodic_cleanup(self):
        await self.bot.wait_until_ready()
        while True:
            try:
                await asyncio.sleep(VOICE_CHANNELS_CLEANUP_INTERVAL)
                deleted = 0
                seen = set()
                for lobby in VOICE_LOBBIES:
                    category = _category_for_lobby(self.bot, lobby)
                    if category is None or category.id in seen:
                        continue
                    seen.add(category.id)
                    for channel in [channel for channel in category.voice_channels if channel.id in self.created_channels and not channel.members]:
                        try:
                            await self._delete_managed_channel(channel)
                            deleted += 1
                        except Exception:
                            pass
                if deleted:
                    print(f'Voice:  -  {deleted} ')
            except asyncio.CancelledError:
                break
            except Exception as error:
                print(f'Voice cleanup error: {error}')


class VoiceChannelCreateMixin:
    def is_channel_managed(self, channel) -> bool:
        return (
            channel is not None
            and isinstance(channel, discord.VoiceChannel)
            and channel.id not in all_lobby_ids()
            and channel.id in self.created_channels
        )

    def get_next_channel_number(self, guild, prefix: str):
        existing_numbers = {data['channel_number'] for data in self.created_channels.values() if data.get('channel_number')}
        for channel in guild.voice_channels:
            if prefix and channel.name.startswith(prefix):
                try:
                    existing_numbers.add(int(channel.name.replace(prefix, '', 1)))
                except ValueError:
                    pass
        number = 1
        while number in existing_numbers:
            number += 1
        return number

    async def create_channel_for_member(self, member: discord.Member, lobby: dict):
        lobby_id = int(lobby.get('lobby_id') or 0)
        if not lobby_id or not isinstance(member, discord.Member) or member.bot:
            return
        async with self.channel_creation_lock:
            if not member.voice or not member.voice.channel or member.voice.channel.id != lobby_id:
                return
            template = self.bot.get_channel(lobby_id)
            if not isinstance(template, discord.VoiceChannel):
                return
            guild = template.guild
            existing_channel_id = self.user_channels.get(member.id)
            if existing_channel_id:
                existing_channel = guild.get_channel(existing_channel_id)
                if self.is_channel_managed(existing_channel):
                    try:
                        await member.move_to(existing_channel)
                    except (discord.Forbidden, discord.HTTPException):
                        pass
                    return
                self.user_channels.pop(member.id, None)
                await db.clear_voice_channel_owner_by_user(member.id)
            prefix = lobby.get('prefix') or ''
            channel_number = self.get_next_channel_number(guild, prefix)
            category = _category_for_lobby(self.bot, lobby) or template.category
            try:
                new_channel = await guild.create_voice_channel(
                    name=f'{prefix}{channel_number}',
                    category=category,
                    bitrate=template.bitrate,
                    user_limit=template.user_limit,
                )
            except (discord.Forbidden, discord.HTTPException) as error:
                print(VOICE_CHANNEL_ERROR_NO_PERMISSIONS_CREATE if isinstance(error, discord.Forbidden) else VOICE_CHANNEL_ERROR_CREATE.format(error=error))
                return
            self.created_channels[new_channel.id] = {'creator_id': member.id, 'channel_number': channel_number}
            self.user_channels[member.id] = new_channel.id
            await db.set_voice_channel_owner(member.id, new_channel.id)
            try:
                await member.move_to(new_channel)
            except (discord.Forbidden, discord.HTTPException):
                pass


class VoiceChannelStateMixin:
    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        lobby = lobby_by_id(after.channel.id) if isinstance(member, discord.Member) and not member.bot and after.channel else None
        if lobby and (not before.channel or before.channel.id != after.channel.id):
            await self.create_channel_for_member(member, lobby)
        if not before.channel or before.channel.id not in self.created_channels:
            return
        # A mute, a stream, or another person joining still counts the creator as present.
        if after.channel is not None and after.channel.id == before.channel.id:
            return
        channel_id = before.channel.id
        try:
            was_owner = isinstance(member, discord.Member) and (
                self.user_channels.get(member.id) == channel_id
                or self.created_channels.get(channel_id, {}).get('creator_id') == member.id
            )
            still_inside = any(getattr(person, 'id', None) == member.id for person in before.channel.members)
            if was_owner and still_inside:
                return
            if was_owner:
                self.user_channels.pop(member.id, None)
            if was_owner and before.channel.members:
                creator_id = self.created_channels.get(channel_id, {}).get('creator_id')
                creator_present = any(getattr(person, 'id', None) == creator_id for person in before.channel.members)
                if creator_present and creator_id:
                    self.user_channels[creator_id] = channel_id
                else:
                    candidates = [
                        candidate for candidate in before.channel.members
                        if isinstance(candidate, discord.Member)
                        and not candidate.bot
                        and candidate.id != member.id
                        and candidate.id not in self.user_channels
                    ]
                    pool = candidates or [
                        candidate for candidate in before.channel.members
                        if isinstance(candidate, discord.Member) and not candidate.bot and candidate.id != member.id
                    ]
                    new_owner = choice(pool) if pool else None
                    if isinstance(new_owner, discord.Member):
                        self.user_channels[new_owner.id] = channel_id
                        self.created_channels.setdefault(channel_id, {'creator_id': new_owner.id, 'channel_number': 0})['creator_id'] = new_owner.id
                        await db.set_voice_channel_owner(new_owner.id, channel_id)
                    else:
                        await db.clear_voice_channel_owner_by_channel(channel_id)
            elif was_owner:
                await db.clear_voice_channel_owner_by_user(member.id)
            if not before.channel.members:
                channel_name, deleted_channel_id = before.channel.name, before.channel.id
                try:
                    await before.channel.delete()
                except (discord.Forbidden, discord.HTTPException):
                    return
                if AUDIT_VOICE_ID:
                    embed = discord.Embed(title="", color=discord.Color.red(), timestamp=datetime.utcnow())
                    embed.add_field(name="", value=f'{channel_name} ({deleted_channel_id})', inline=False)
                    _send_voice_audit(self.bot, embed)
                self.created_channels.pop(channel_id, None)
                self.channel_banned_users.pop(channel_id, None)
                for user_id, owned_channel_id in list(self.user_channels.items()):
                    if owned_channel_id == channel_id:
                        self.user_channels.pop(user_id, None)
                await db.clear_voice_channel_owner_by_channel(channel_id)
        except Exception as error:
            print(f'Voice state error: {error}')


class VoiceChannelRestoreMixin:
    async def _restore_channel_owners(self) -> tuple[int, int]:
        self.created_channels.clear()
        self.user_channels.clear()
        self.channel_banned_users.clear()
        restored = stale_removed = 0
        try:
            owners = await db.get_all_voice_channel_owners()
            for user_id, channel_id in owners.items():
                channel = self.bot.get_channel(channel_id)
                if not isinstance(channel, discord.VoiceChannel) or channel.id in all_lobby_ids():
                    await db.clear_voice_channel_owner_by_channel(channel_id)
                    stale_removed += 1
                    continue
                channel_number = 0
                for prefix in (lobby.get('prefix') or '' for lobby in VOICE_LOBBIES):
                    if prefix and channel.name.startswith(prefix):
                        try:
                            channel_number = int(channel.name.replace(prefix, '', 1))
                        except ValueError:
                            channel_number = 0
                        break
                self.created_channels[channel_id] = {'creator_id': user_id, 'channel_number': channel_number}
                self.user_channels[user_id] = channel_id
                restored += 1
            seen_categories = set()
            for lobby in VOICE_LOBBIES:
                category = _category_for_lobby(self.bot, lobby)
                if category is None or category.id in seen_categories:
                    continue
                seen_categories.add(category.id)
                prefix = lobby.get('prefix') or ''
                for channel in category.voice_channels:
                    if channel.id in all_lobby_ids() or channel.id in self.created_channels or not prefix or not channel.name.startswith(prefix):
                        continue
                    humans = [member for member in channel.members if isinstance(member, discord.Member) and not member.bot]
                    if not humans:
                        continue
                    owner = next((member for member in humans if member.id not in self.user_channels), humans[0])
                    try:
                        channel_number = int(channel.name.replace(prefix, '', 1))
                    except ValueError:
                        channel_number = 0
                    self.created_channels[channel.id] = {'creator_id': owner.id, 'channel_number': channel_number}
                    self.user_channels[owner.id] = channel.id
                    await db.set_voice_channel_owner(owner.id, channel.id)
                    restored += 1
        except Exception:
            pass
        return restored, stale_removed

    async def _ensure_voice_panel(self) -> bool:
        from .main_panel import MainChannelView

        if not CHANNEL_TEXT_ID:
            return False
        text_channel = self.bot.get_channel(CHANNEL_TEXT_ID)
        if not isinstance(text_channel, discord.TextChannel):
            return False
        embed = discord.Embed(title=VOICE_CHANNEL_EMBED_TITLE, description=VOICE_CHANNEL_EMBED_DESCRIPTION, color=discord.Color.purple())
        image_path = VOICE_CHANNEL_PANEL_IMAGE_PATH
        if image_path.exists():
            embed.set_image(url=f'attachment://{image_path.name}')
            specs = [PanelMessageSpec(embed=embed, file_path=image_path, view=MainChannelView(self.bot))]
        else:
            print(f'Voice:   : {image_path.name}')
            specs = [PanelMessageSpec(embed=embed, view=MainChannelView(self.bot))]
        try:
            await ensure_channel_panel(bot=self.bot, panel_key='voice_panel', channel=text_channel, specs=specs, label='Voice')
        except Exception:
            pass
        return True
