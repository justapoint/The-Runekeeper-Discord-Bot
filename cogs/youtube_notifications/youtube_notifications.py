# Polls the one YouTube source from .env and posts fresh videos. Copy the dict to watch another channel, because new videos should show up in Discord without someone watching the channel.

import asyncio
import os
import re

import aiohttp
import discord
from discord.ext import commands

from config import YOUTUBE_API_KEY
from ids import CHANNEL_YOUTUBE_NOTIFICATIONS_ID
from utils.database import db
from utils.messages import YOUTUBE_NOTIFICATION_CONTENT
from utils.settings import YOUTUBE_POLL_INTERVAL_SECONDS

from .youtube_api import _fetch_recent_videos, _resolve_channel_id

_YOUTUBE_VIDEO_ID_RE = re.compile(
    r'(?:[?&]v=|youtu\.be/|youtube\.com/(?:shorts|embed|live)/)([A-Za-z0-9_-]{11})'
)

YOUTUBE_CHANNEL_1_ID = os.environ.get("YOUTUBE_CHANNEL_1_ID", "")
YOUTUBE_CHANNEL_1_NAME = os.environ.get("YOUTUBE_CHANNEL_1_NAME", "")

# One channel. Copy the two lines and the dict to watch another channel in the same Discord room.
YOUTUBE_CHANNELS = [
    {'id': YOUTUBE_CHANNEL_1_ID, 'name': YOUTUBE_CHANNEL_1_NAME or None},
]
YOUTUBE_CHANNELS = [c for c in YOUTUBE_CHANNELS if c.get('id')]


def _video_ids_from_message(message: discord.Message) -> set[str]:
    found = set(_YOUTUBE_VIDEO_ID_RE.findall(message.content or ''))
    for embed in message.embeds:
        found.update(_YOUTUBE_VIDEO_ID_RE.findall(embed.url or ''))
        found.update(_YOUTUBE_VIDEO_ID_RE.findall(embed.description or ''))
        found.update(_YOUTUBE_VIDEO_ID_RE.findall(embed.title or ''))
    return found


class YouTubeNotifications(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self._seen: set[str] = set()
        self._known_channels: set[str] = set()
        self._task = None
        self._state_loaded = False

    async def _ensure_state_loaded(self):
        if self._state_loaded:
            return
        self._seen, self._known_channels = await db.get_youtube_seen_state()
        self._state_loaded = True

    @commands.Cog.listener()
    async def on_ready(self):
        issues = []
        if not YOUTUBE_API_KEY:
            issues.append("")
        if not CHANNEL_YOUTUBE_NOTIFICATIONS_ID:
            issues.append(
                f'CHANNEL_YOUTUBE_NOTIFICATIONS_ID   (: {CHANNEL_YOUTUBE_NOTIFICATIONS_ID!r}). '
                ""
            )
        if not YOUTUBE_CHANNELS:
            issues.append(
                f'   YouTube-   (: {len(YOUTUBE_CHANNELS)} ). '
                ""
            )
        if issues:
            print(f'YouTube:  ({len(issues)} )')
            return
        if self._task and not self._task.done():
            return
        self._task = self.bot.loop.create_task(self._poll_loop())
        print("")

    async def _poll_loop(self):
        await self.bot.wait_until_ready()
        await self._ensure_state_loaded()
        await self._import_posted_videos()
        async with aiohttp.ClientSession() as session:
            while True:
                try:
                    await self._check_channels(session)
                except asyncio.CancelledError:
                    break
                except Exception as e:
                    print(f'YouTube poll error: {e}')
                await asyncio.sleep(YOUTUBE_POLL_INTERVAL_SECONDS)

    async def _notification_channel(self) -> discord.TextChannel | None:
        channel = self.bot.get_channel(CHANNEL_YOUTUBE_NOTIFICATIONS_ID)
        if channel is None:
            try:
                channel = await self.bot.fetch_channel(CHANNEL_YOUTUBE_NOTIFICATIONS_ID)
            except discord.HTTPException:
                return None
        if not isinstance(channel, discord.TextChannel):
            return None
        return channel

    async def _import_posted_videos(self):
        """Links the bot already posted count as seen."""
        channel = await self._notification_channel()
        if channel is None or self.bot.user is None:
            return
        found: set[str] = set()
        try:
            async for message in channel.history(limit=None):
                if message.author.id != self.bot.user.id:
                    continue
                found.update(_video_ids_from_message(message))
        except discord.HTTPException as error:
            print(f'YouTube history import error: {error}')
            return
        new_ids = [video_id for video_id in found if video_id not in self._seen]
        if not new_ids:
            return
        await db.add_youtube_seen_many(new_ids)
        self._seen.update(new_ids)
        print(f'YouTube:  {len(new_ids)}     ')

    async def _remember_video(self, yt_channel_id: str, video_id: str):
        self._known_channels.add(yt_channel_id)
        if not video_id or video_id in self._seen:
            return
        self._seen.add(video_id)
        await db.add_youtube_seen(yt_channel_id, video_id)

    async def _check_channels(self, session: aiohttp.ClientSession):
        channel = await self._notification_channel()
        if channel is None:
            return
        for cfg in YOUTUBE_CHANNELS:
            raw_id = cfg.get('id') or ''
            yt_channel_id = await _resolve_channel_id(session, raw_id, YOUTUBE_API_KEY)
            if not yt_channel_id:
                continue
            videos = await _fetch_recent_videos(session, yt_channel_id, YOUTUBE_API_KEY)
            if not videos:
                continue
            # The first time a channel is seen, remember videos that already exist and skip posting them.
            if yt_channel_id not in self._known_channels:
                for video in videos:
                    await self._remember_video(yt_channel_id, video['video_id'])
                continue
            fresh = [video for video in videos if video['video_id'] not in self._seen]
            fresh.sort(key=lambda video: video.get('published_at') or '')
            for video in fresh:
                video_id = video['video_id']
                url = f'https://www.youtube.com/watch?v={video_id}'
                content = YOUTUBE_NOTIFICATION_CONTENT.format(mention='@everyone', url=url)
                try:
                    await channel.send(content=content)
                except discord.HTTPException as error:
                    print(f'YouTube send error: {error}')
                    continue
                await self._remember_video(yt_channel_id, video_id)


async def setup(bot):
    await bot.add_cog(YouTubeNotifications(bot))
