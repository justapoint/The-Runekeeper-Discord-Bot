# Polls the channel from .env and sends new posts into the Telegram notification channel, because public Telegram posts should appear in Discord without someone copying them.

import asyncio
import io
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import aiohttp
import discord
from discord.ext import commands

from ids import CHANNEL_TELEGRAM_NOTIFICATIONS_ID
from utils.commands_registry import is_owner
from utils.keyboard_layout import command_aliases
from utils.messages import (
    ERROR_NOT_MODERATOR,
    TELEGRAM_NOTIFICATION_PHOTO_FILENAME,
    TELEGRAM_NOTIFICATION_SEPARATOR,
    TELEGRAM_REPOST_DEBUG_CHANNEL_MISSING,
    TELEGRAM_REPOST_DEBUG_EMPTY,
    TELEGRAM_REPOST_DEBUG_FETCH_FAILED,
    TELEGRAM_REPOST_DEBUG_NO_CHANNELS,
    TELEGRAM_REPOST_DEBUG_SENT,
)
from utils.settings import (
    STARTUP_QUEUE_WAIT_AFTER_READY_SECONDS,
    TELEGRAM_CATCHUP_DELAY_SECONDS,
    TELEGRAM_POLL_INTERVAL_SECONDS,
)
from utils.startup_queue import background_queue
from utils.temp_messages import send_temp_message

from .parse import (
    _DISCORD_EMBEDS_PER_MESSAGE,
    _DISCORD_FILES_PER_MESSAGE,
    _EMBED_DESCRIPTION_MAX,
    _EMBED_MESSAGE_TEXT_MAX,
    _MAX_CATCHUP_PAGES,
    _parse_iso_dt,
    _parse_posts_from_html,
    _preview_url,
    _username_from_url,
    split_post_text,
)

_NEWS_EMBED_COLOR = discord.Color.from_rgb(20, 22, 40)

TELEGRAM_CHANNEL_1_URL = os.environ.get("TELEGRAM_CHANNEL_1_URL", "")
TELEGRAM_CHANNEL_1_NAME = os.environ.get("TELEGRAM_CHANNEL_1_NAME", "")

# Channels to copy. Each row needs a public t.me url. An empty url is removed just below.
# To add a channel: copy the two os.environ lines, add the keys to .env, and append one dict here.
TELEGRAM_CHANNELS = [
    {'url': TELEGRAM_CHANNEL_1_URL, 'name': TELEGRAM_CHANNEL_1_NAME or None},
]
TELEGRAM_CHANNELS = [c for c in TELEGRAM_CHANNELS if c.get('url')]

_STATE_PATH = Path(__file__).resolve().parent.parent.parent / 'telegram_notifications_state.json'


def _load_state_sync() -> dict:
    if not _STATE_PATH.is_file():
        return {}
    try:
        with open(_STATE_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def _save_state_sync(state: dict) -> None:
    try:
        with open(_STATE_PATH, 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


async def fetch_preview_html(
    session: aiohttp.ClientSession,
    username: str,
    before_id: int | None = None,
) -> str | None:
    try:
        async with session.get(
            _preview_url(username, before_id),
            timeout=aiohttp.ClientTimeout(total=20),
        ) as response:
            return await response.text() if response.status == 200 else None
    except (aiohttp.ClientError, asyncio.TimeoutError):
        return None


async def fetch_new_posts(
    session: aiohttp.ClientSession,
    username: str,
    after_dt: datetime | None,
) -> list[dict]:
    collected: dict[int, dict] = {}
    before_id: int | None = None
    for _ in range(_MAX_CATCHUP_PAGES):
        page_html = await fetch_preview_html(session, username, before_id)
        if not page_html:
            break
        page_posts = _parse_posts_from_html(page_html, username)
        if not page_posts:
            break
        page_posts.sort(key=lambda post: post['message_id'])
        for post in page_posts:
            collected[post['message_id']] = post
        oldest = page_posts[0]
        if after_dt is None or oldest['published_at'] <= after_dt:
            break
        before_id = oldest['message_id']
    else:
        print(f'Telegram:      {username}')
    posts = sorted(collected.values(), key=lambda post: (post['published_at'], post['message_id']))
    if after_dt is None:
        return posts[-1:]
    return [post for post in posts if post['published_at'] > after_dt]


_IMAGE_CONTENT_TYPES = (
    'image/jpeg',
    'image/jpg',
    'image/png',
    'image/webp',
    'image/gif',
    'image/bmp',
)
_IMAGE_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp')


def _is_image_attachment(content_type: str, url: str, filename: str) -> bool:
    lowered = (content_type or '').split(';', 1)[0].strip().lower()
    if lowered in _IMAGE_CONTENT_TYPES or lowered.startswith('image/'):
        return True
    path = (filename or url or '').lower().split('?', 1)[0]
    return path.endswith(_IMAGE_EXTENSIONS)


def _attachment_filename(content_type: str, url: str, index: int, is_image: bool) -> str:
    suffix = f'_{index + 1}' if index else ''
    lowered = (content_type or '').lower()
    if is_image:
        if 'png' in lowered:
            return f'telegram_photo{suffix}.png'
        if 'webp' in lowered:
            return f'telegram_photo{suffix}.webp'
        if 'gif' in lowered:
            return f'telegram_photo{suffix}.gif'
        if 'bmp' in lowered:
            return f'telegram_photo{suffix}.bmp'
        base, ext = TELEGRAM_NOTIFICATION_PHOTO_FILENAME.rsplit('.', 1)
        return f'{base}{suffix}.{ext}'
    if 'mp4' in lowered or 'video' in lowered:
        return f'telegram_file{suffix}.mp4'
    if 'webm' in lowered:
        return f'telegram_file{suffix}.webm'
    if 'pdf' in lowered:
        return f'telegram_file{suffix}.pdf'
    path = (url or '').split('?', 1)[0]
    ext = path.rsplit('.', 1)[-1] if '.' in path.split('/')[-1] else 'bin'
    if not ext.isalnum() or len(ext) > 5:
        ext = 'bin'
    return f'telegram_file{suffix}.{ext}'


async def download_attachment(
    session: aiohttp.ClientSession,
    url: str,
    index: int = 0,
) -> tuple[discord.File, bool] | None:
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=30)) as resp:
            if resp.status != 200:
                return None
            data = await resp.read()
            if not data:
                return None
            content_type = (resp.headers.get('Content-Type') or '').lower()
            is_image = _is_image_attachment(content_type, url, '')
            filename = _attachment_filename(content_type, url, index, is_image)
            is_image = _is_image_attachment(content_type, url, filename)
            return discord.File(io.BytesIO(data), filename=filename), is_image
    except (aiohttp.ClientError, asyncio.TimeoutError):
        return None


def _post_urls(post: dict, key: str, fallback_key: str | None = None) -> list[str]:
    urls = post.get(key)
    collected: list[str] = []
    if isinstance(urls, list):
        collected.extend(url for url in urls if url)
    elif urls:
        collected.append(urls)
    if fallback_key:
        extra = post.get(fallback_key)
        if extra and extra not in collected:
            collected.append(extra)
    return collected


def _blank_message() -> dict:
    return {'embeds': [], 'files': [], 'text_len': 0}


def _text_messages(text: str) -> list[dict]:
    chunks = split_post_text(text, _EMBED_DESCRIPTION_MAX) if text else []
    messages: list[dict] = []
    current: dict | None = None
    for chunk in chunks:
        if (
            current is None
            or current['text_len'] + len(chunk) > _EMBED_MESSAGE_TEXT_MAX
            or len(current['embeds']) >= _DISCORD_EMBEDS_PER_MESSAGE
        ):
            current = _blank_message()
            messages.append(current)
        current['embeds'].append(discord.Embed(description=chunk, color=_NEWS_EMBED_COLOR))
        current['text_len'] += len(chunk)
    return messages


def _append_image_embed(msg: dict, image: discord.File) -> None:
    embed = discord.Embed(color=_NEWS_EMBED_COLOR)
    embed.set_image(url=f'attachment://{image.filename}')
    msg['embeds'].append(embed)
    msg['files'].append(image)


def _fill_message_images(msg: dict, pending: list[discord.File]) -> None:
    for embed in msg['embeds']:
        if not pending or len(msg['files']) >= _DISCORD_FILES_PER_MESSAGE:
            return
        image = pending.pop(0)
        embed.set_image(url=f'attachment://{image.filename}')
        msg['files'].append(image)
    while (
        pending
        and len(msg['embeds']) < _DISCORD_EMBEDS_PER_MESSAGE
        and len(msg['files']) < _DISCORD_FILES_PER_MESSAGE
    ):
        _append_image_embed(msg, pending.pop(0))


def _place_images(messages: list[dict], images: list[discord.File]) -> None:
    pending = list(images)
    if pending and not messages:
        messages.append(_blank_message())
    for msg in list(messages):
        if not pending:
            return
        _fill_message_images(msg, pending)
    while pending:
        msg = _blank_message()
        messages.append(msg)
        _fill_message_images(msg, pending)


def _place_other_files(messages: list[dict], others: list[discord.File]) -> None:
    pending = list(others)
    if pending and not messages:
        messages.append(_blank_message())
    for msg in list(messages):
        while pending and len(msg['files']) < _DISCORD_FILES_PER_MESSAGE:
            msg['files'].append(pending.pop(0))
    while pending:
        msg = _blank_message()
        messages.append(msg)
        while pending and len(msg['files']) < _DISCORD_FILES_PER_MESSAGE:
            msg['files'].append(pending.pop(0))


def _build_news_messages(text: str, image_files: list[discord.File], other_files: list[discord.File], post: dict) -> list[dict]:
    messages = _text_messages(text)
    _place_images(messages, image_files)
    _place_other_files(messages, other_files)
    published_at = post.get('published_at')
    if published_at is not None:
        for msg in messages:
            if msg['embeds']:
                msg['embeds'][0].timestamp = published_at
                break
    return [msg for msg in messages if msg['embeds'] or msg['files']]


async def send_post(
    session: aiohttp.ClientSession,
    channel: discord.TextChannel,
    post: dict,
) -> bool:
    text = (post.get('text') or '').strip()
    photo_urls = _post_urls(post, 'photo_urls', 'photo_url')
    file_urls = _post_urls(post, 'file_urls')
    if not text and not photo_urls and not file_urls:
        return False
    image_files: list[discord.File] = []
    other_files: list[discord.File] = []
    seen_urls: set[str] = set()
    all_urls: list[str] = []
    for url in photo_urls + file_urls:
        if url in seen_urls:
            continue
        seen_urls.add(url)
        all_urls.append(url)
    for index, url in enumerate(all_urls):
        downloaded = await download_attachment(session, url, index=index)
        if not downloaded:
            continue
        file, is_image = downloaded
        if is_image:
            image_files.append(file)
        else:
            other_files.append(file)
    messages = _build_news_messages(text, image_files, other_files, post)
    if not messages:
        return False
    try:
        for msg in messages:
            kwargs = {}
            if msg['embeds']:
                kwargs['embeds'] = msg['embeds']
            if msg['files']:
                kwargs['files'] = msg['files']
            await channel.send(**kwargs)
        return True
    except discord.HTTPException as error:
        print(f'Telegram send error: {error}')
        return False


async def fetch_latest_post(
    session: aiohttp.ClientSession,
    username: str,
) -> dict | None:
    page_html = await fetch_preview_html(session, username)
    if not page_html:
        return None
    posts = _parse_posts_from_html(page_html, username)
    if not posts:
        return None
    posts.sort(key=lambda post: post['message_id'])
    for post in reversed(posts):
        if not post.get('skip'):
            return post
    return posts[-1]


class TelegramNotifications(commands.Cog):
    """Polls public Telegram channels and reposts new posts into a Discord channel."""

    def __init__(self, bot):
        self.bot = bot
        self._state: dict[str, str] = {}
        self._task = None
        self._queued_ids: set[tuple[str, int]] = set()

    def _get_last_posted_at(self, username: str) -> datetime | None:
        return _parse_iso_dt(self._state.get(username, ''))

    def _set_last_posted_at(self, username: str, dt: datetime) -> None:
        self._state[username] = dt.astimezone(timezone.utc).isoformat()

    async def _load_state(self) -> None:
        self._state = await asyncio.to_thread(_load_state_sync)

    async def _save_state(self) -> None:
        await asyncio.to_thread(_save_state_sync, self._state)

    @commands.Cog.listener()
    async def on_ready(self):
        issues = []
        if not CHANNEL_TELEGRAM_NOTIFICATIONS_ID:
            issues.append(
                f'CHANNEL_TELEGRAM_NOTIFICATIONS_ID   (: {CHANNEL_TELEGRAM_NOTIFICATIONS_ID!r}). '
                ""
            )
        if not TELEGRAM_CHANNELS:
            issues.append(
                f'   Telegram-   (: {len(TELEGRAM_CHANNELS)} ). '
                ""
            )
        if issues:
            print(f'Telegram:  ({len(issues)} )')
            return
        if self._task and not self._task.done():
            return
        await self._load_state()
        self._task = self.bot.loop.create_task(self._poll_loop())
        print("")

    async def _poll_loop(self):
        await self.bot.wait_until_ready()
        await asyncio.sleep(STARTUP_QUEUE_WAIT_AFTER_READY_SECONDS + 1.0)
        headers = {'User-Agent': 'Mozilla/5.0 (compatible; RunekeepBot/1.0)'}
        async with aiohttp.ClientSession(headers=headers) as session:
            while True:
                try:
                    await self._check_channels(session)
                except asyncio.CancelledError:
                    break
                except Exception as e:
                    print(f'Telegram poll error: {e}')
                await asyncio.sleep(TELEGRAM_POLL_INTERVAL_SECONDS)

    async def _check_channels(self, session: aiohttp.ClientSession):
        channel = self.bot.get_channel(CHANNEL_TELEGRAM_NOTIFICATIONS_ID)
        if not channel or not isinstance(channel, discord.TextChannel):
            return

        for cfg in TELEGRAM_CHANNELS:
            username = _username_from_url(cfg.get('url') or '')
            if not username:
                continue
            display_name = (cfg.get('name') or '').strip() or username
            last_dt = self._get_last_posted_at(username)

            if last_dt is None:
                seed_posts = await fetch_new_posts(session, username, after_dt=None)
                if not seed_posts:
                    continue
                self._set_last_posted_at(username, seed_posts[0]['published_at'])
                await self._save_state()
                print(f'Telegram:  timestamp  {username} ({display_name})')
                continue

            new_posts = await fetch_new_posts(session, username, after_dt=last_dt)
            for post in new_posts:
                if post.get('skip'):
                    self._set_last_posted_at(username, post['published_at'])
                    await self._save_state()
                    continue

                key = (username, post['message_id'])
                if key in self._queued_ids:
                    continue
                self._queued_ids.add(key)

                async def _queued_send(
                    p=post,
                    uid=username,
                    ch=channel,
                    sess=session,
                    k=key,
                ):
                    try:
                        sent = await send_post(sess, ch, p)
                        if sent:
                            try:
                                await ch.send(content=TELEGRAM_NOTIFICATION_SEPARATOR)
                            except discord.HTTPException:
                                pass
                            self._set_last_posted_at(uid, p['published_at'])
                            await self._save_state()
                            await asyncio.sleep(TELEGRAM_CATCHUP_DELAY_SECONDS)
                        else:
                            self._queued_ids.discard(k)
                    except Exception:
                        self._queued_ids.discard(k)
                        raise

                background_queue.add_task(_queued_send)

    @commands.command(
        name='tgrepostdebug',
        aliases=command_aliases('tgrepostdebug', 'tgrd', 'тгрепост', exclude='tgrepostdebug'),
    )
    async def telegram_repost_debug_command(self, ctx):
        if not is_owner(ctx.author):
            await send_temp_message(ctx, ERROR_NOT_MODERATOR)
            return
        if not TELEGRAM_CHANNELS:
            await send_temp_message(ctx, TELEGRAM_REPOST_DEBUG_NO_CHANNELS)
            return
        channel = self.bot.get_channel(CHANNEL_TELEGRAM_NOTIFICATIONS_ID)
        if not channel or not isinstance(channel, discord.TextChannel):
            await send_temp_message(ctx, TELEGRAM_REPOST_DEBUG_CHANNEL_MISSING)
            return
        username = _username_from_url(TELEGRAM_CHANNELS[0].get('url') or '')
        if not username:
            await send_temp_message(ctx, TELEGRAM_REPOST_DEBUG_NO_CHANNELS)
            return
        headers = {'User-Agent': 'Mozilla/5.0 (compatible; RunekeepBot/1.0)'}
        async with aiohttp.ClientSession(headers=headers) as session:
            post = await fetch_latest_post(session, username)
            if not post:
                await send_temp_message(ctx, TELEGRAM_REPOST_DEBUG_FETCH_FAILED)
                return
            if post.get('skip'):
                await send_temp_message(ctx, TELEGRAM_REPOST_DEBUG_EMPTY)
                return
            sent = await send_post(session, channel, post)
        if not sent:
            await send_temp_message(ctx, TELEGRAM_REPOST_DEBUG_EMPTY)
            return
        try:
            await channel.send(content=TELEGRAM_NOTIFICATION_SEPARATOR)
        except discord.HTTPException:
            pass
        await send_temp_message(
            ctx,
            TELEGRAM_REPOST_DEBUG_SENT.format(url=post.get('url') or ''),
            delay=5,
        )


async def setup(bot):
    await bot.add_cog(TelegramNotifications(bot))
