# Turns a channel id or a link into uploads and lists new videos, because the YouTube Data API speaks in channel ids and playlist pages, and the cog needs that translated before it can post.

# YouTube Data API helpers for new-video polling.

import asyncio
import re

import aiohttp

YOUTUBE_CHANNELS_URL = 'https://www.googleapis.com/youtube/v3/channels'
YOUTUBE_PLAYLIST_ITEMS_URL = 'https://www.googleapis.com/youtube/v3/playlistItems'
_RECENT_VIDEO_COUNT = 5
_UPLOADS_PLAYLISTS: dict[str, str] = {}
_SKIPPED_TITLES = frozenset({'Deleted video', 'Private video'})


def _channel_id_from_url(value: str) -> str:
    """Pulls a UC channel id out of a channel link, and returns an id that is already in that form."""
    value = (value or '').strip()
    if not value:
        return ''
    m = re.search(r'youtube\.com/channel/([A-Za-z0-9_-]{20,})', value)
    if m:
        return m.group(1)
    if value.startswith('UC') and len(value) >= 24:
        return value
    return value


def _channel_handle_from_value(value: str) -> str:
    """Pulls a handle without the @ from a URL or from text like @handle."""
    value = (value or '').strip()
    if not value:
        return ''
    m = re.search(r'youtube\.com/@([A-Za-z0-9._-]+)', value)
    if m:
        return m.group(1)
    if value.startswith('@') and len(value) > 1:
        return value[1:]
    return ''


async def _resolve_channel_id(session: aiohttp.ClientSession, raw_value: str, api_key: str) -> str:
    """Turns an id, a link, or a handle into a UC channel id."""
    parsed = _channel_id_from_url(raw_value)
    if parsed.startswith('UC') and len(parsed) >= 24:
        return parsed

    handle = _channel_handle_from_value(raw_value)
    if not handle:
        return ''

    params = {
        'part': 'id',
        'forHandle': handle,
        'key': api_key,
        'maxResults': 1,
    }
    try:
        async with session.get(YOUTUBE_CHANNELS_URL, params=params, timeout=aiohttp.ClientTimeout(total=15)) as resp:
            if resp.status != 200:
                return ''
            data = await resp.json()
    except (aiohttp.ClientError, asyncio.TimeoutError):
        return ''

    items = data.get('items') or []
    if not items:
        return ''
    return str(items[0].get('id') or '')


async def _uploads_playlist_id(session: aiohttp.ClientSession, channel_id: str, api_key: str) -> str:
    """The channel uploads playlist. A dated search often returns videos that already went out."""
    cached = _UPLOADS_PLAYLISTS.get(channel_id)
    if cached:
        return cached
    params = {
        'part': 'contentDetails',
        'id': channel_id,
        'key': api_key,
    }
    try:
        async with session.get(YOUTUBE_CHANNELS_URL, params=params, timeout=aiohttp.ClientTimeout(total=15)) as resp:
            if resp.status != 200:
                return ''
            data = await resp.json()
    except (aiohttp.ClientError, asyncio.TimeoutError):
        return ''
    items = data.get('items') or []
    if not items:
        return ''
    playlist_id = (
        (items[0].get('contentDetails') or {})
        .get('relatedPlaylists', {})
        .get('uploads')
        or ''
    )
    playlist_id = str(playlist_id)
    if playlist_id:
        _UPLOADS_PLAYLISTS[channel_id] = playlist_id
    return playlist_id


async def _fetch_recent_videos(session: aiohttp.ClientSession, channel_id: str, api_key: str):
    """The latest videos from the uploads playlist, newest first."""
    playlist_id = await _uploads_playlist_id(session, channel_id, api_key)
    if not playlist_id:
        return []
    params = {
        'part': 'snippet',
        'playlistId': playlist_id,
        'maxResults': _RECENT_VIDEO_COUNT,
        'key': api_key,
    }
    try:
        async with session.get(
            YOUTUBE_PLAYLIST_ITEMS_URL,
            params=params,
            timeout=aiohttp.ClientTimeout(total=15),
        ) as resp:
            if resp.status != 200:
                _UPLOADS_PLAYLISTS.pop(channel_id, None)
                return []
            data = await resp.json()
    except (aiohttp.ClientError, asyncio.TimeoutError):
        return []
    videos = []
    for item in data.get('items') or []:
        snippet = item.get('snippet') or {}
        title = snippet.get('title') or ''
        if title in _SKIPPED_TITLES:
            continue
        video_id = (snippet.get('resourceId') or {}).get('videoId')
        if not video_id:
            continue
        videos.append({
            'video_id': str(video_id),
            'title': title,
            'channel_title': snippet.get('channelTitle', ''),
            'published_at': snippet.get('publishedAt', ''),
        })
    return videos
