# Polls the stores, filters the listings, and builds the embed the cog sends, because the giveaway post needs a fetcher that knows which store listings are real games.

import asyncio
import re
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

import aiohttp
import discord
from ids import CHANNEL_FREE_GAMES_NOTIFICATIONS_ID
from utils.database import db
from utils.messages import FREE_GAMES_NOTIFICATION_EMBED_TITLE
from utils.settings import FREE_GAMES_POLL_INTERVAL_SECONDS

GAMERPOWER_ENDPOINTS = {
    'epic-games-store': 'https://www.gamerpower.com/api/giveaways?platform=epic-games-store&type=game',
    'steam': 'https://www.gamerpower.com/api/giveaways?platform=steam&type=game',
}
STORE_NAMES = {'epic-games-store': 'Epic Games Store', 'steam': 'Steam'}


def _is_real_game_giveaway(item: dict) -> bool:
    """Returns True when the giveaway is a full game, because dLC, soundtracks, and add-ons should not be announced as free games."""
    giveaway_type = str(item.get('type') or '').strip().lower()
    if giveaway_type != 'game':
        return False

    text = ' '.join(
        [
            str(item.get('title') or ''),
            str(item.get('description') or ''),
        ]
    ).lower()
    blocked_keywords = (
        ' dlc',
        'dlc ',
        'add-on',
        'addon',
        'soundtrack',
        'expansion',
    )
    return not any(keyword in text for keyword in blocked_keywords)


async def _fetch_store_giveaways(session: aiohttp.ClientSession, store_key: str):
    """Returns the current game giveaways, an empty list when the store has none, or None when the request failed, because each store is polled from its GamerPower endpoint."""
    url = GAMERPOWER_ENDPOINTS[store_key]
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=20)) as resp:
            if resp.status == 201:
                return []
            if resp.status != 200:
                return None
            data = await resp.json()
    except (aiohttp.ClientError, asyncio.TimeoutError):
        return None
    if not isinstance(data, list):
        return []
    return [
        item
        for item in data
        if isinstance(item, dict)
        and item.get('id') is not None
        and _is_real_game_giveaway(item)
    ]


def _get_primary_game_url(game: dict) -> str:
    """Returns the first non-empty game url, because the embed needs one link, and the feed offers several fields."""
    candidates = (
        game.get('game_url'),
        game.get('direct_url'),
        game.get('open_giveaway_url'),
        game.get('open_giveaway'),
    )
    for url in candidates:
        value = (url or '').strip()
        if value:
            return value
    return ''


def _is_store_url(url: str, store_key: str) -> bool:
    """Returns True when the host matches Steam or Epic for this store, because a giveaway link should land on the store page, not on a tracker."""
    host = (urlparse(url).netloc or '').lower()
    if store_key == 'steam':
        return 'steampowered.com' in host
    if store_key == 'epic-games-store':
        return 'epicgames.com' in host
    return False


async def _resolve_store_game_url(
    session: aiohttp.ClientSession,
    initial_url: str,
    store_key: str,
) -> str:
    """Returns the store url, following one redirect when the first link is not already there, because tracker links redirect, and the embed should use the store address."""
    if not initial_url:
        return ''
    if _is_store_url(initial_url, store_key):
        return initial_url
    try:
        async with session.get(
            initial_url,
            timeout=aiohttp.ClientTimeout(total=20),
            allow_redirects=True,
        ) as resp:
            final_url = str(resp.url)
            if _is_store_url(final_url, store_key):
                return final_url
    except (aiohttp.ClientError, asyncio.TimeoutError):
        return initial_url
    return initial_url


def _format_end_date(value: str) -> str | None:
    """Returns that timestamp for a real date, or None when the feed has no end, because the end date is shown as a Discord timestamp."""
    if not value or value == 'N/A':
        return None
    try:
        dt_utc = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError:
        return None
    if dt_utc.tzinfo is None:
        dt_utc = dt_utc.replace(tzinfo=timezone.utc)
    moscow_tz = timezone(timedelta(hours=3))
    dt_msk = dt_utc.astimezone(moscow_tz)
    ts = int(dt_msk.timestamp())
    return f'<t:{ts}:d>'


def _normalize_game_title(title: str) -> str:
    """Returns the game name with that trailer removed, because feed titles repeat the store and the word giveaway."""
    raw = (title or '').strip()
    if not raw:
        return FREE_GAMES_NOTIFICATION_EMBED_TITLE
    cleaned = re.sub(r'\s*\((steam|epic)[^)]*\)\s*giveaway\s*$', '', raw, flags=re.IGNORECASE)
    cleaned = re.sub(r'\s*[-:]\s*(steam|epic).*$','', cleaned, flags=re.IGNORECASE)
    return cleaned.strip() or raw


def _build_game_embed(game: dict, store_key: str, game_url: str) -> discord.Embed:
    """Returns the embed with the title, the old price, the end date, the store link, and the image, because a free game is announced as one embed."""
    title = _normalize_game_title(game.get('title') or '')
    worth = game.get('worth') or ""
    end_date = _format_end_date(game.get('end_date', '')) or ""
    compact_line = f'~~{worth}~~   {end_date}'
    store_name = STORE_NAMES.get(store_key, "")
    link_text = f'**[   {store_name}]({game_url})**' if game_url else f'**   {store_name}**'

    embed = discord.Embed(
        title=title,
        description=f'{compact_line}\n{link_text}',
        color=discord.Color.from_rgb(20, 22, 40),
    )

    image_url = game.get('image') or game.get('thumbnail')
    if image_url:
        embed.set_image(url=image_url)
    return embed


class FreeGamesPollMixin:

    async def _ensure_state_loaded(self):
        """Loads the seen ids for every store into memory, because the first poll has to know which giveaways were already announced."""
        if self._state_loaded:
            return
        loaded = {}
        for store_key in GAMERPOWER_ENDPOINTS:
            loaded[store_key] = sorted(await db.get_free_games_seen_ids(store_key))
        self._state = loaded
        self._state_loaded = True

    async def _poll_loop(self):
        """Waits until ready, then checks the stores and sleeps between passes, because new giveaways should be checked on an interval for as long as the bot runs."""
        await self.bot.wait_until_ready()
        await self._ensure_state_loaded()
        async with aiohttp.ClientSession() as session:
            while True:
                try:
                    await self._check_stores(session)
                except asyncio.CancelledError:
                    break
                except Exception as e:
                    print(f'Free games poll error: {e}')
                await asyncio.sleep(FREE_GAMES_POLL_INTERVAL_SECONDS)

    async def _persist_store_ids(self, store_key: str, ids: set[str]):
        """Remembers the ids and writes the new ones to the database, because seen ids have to survive a restart or the same game is announced again."""
        sorted_ids = sorted(ids)
        previous = set(self._state.get(store_key, []))
        new_ids = [giveaway_id for giveaway_id in sorted_ids if giveaway_id not in previous]
        self._state[store_key] = sorted_ids
        if new_ids:
            await db.add_free_games_seen_ids(store_key, new_ids)

    async def _check_stores(self, session: aiohttp.ClientSession):
        """Records the current ids on the first sight, then announces each new game, because only giveaways that appeared after the bot first saw a store should be posted."""
        channel = self.bot.get_channel(CHANNEL_FREE_GAMES_NOTIFICATIONS_ID)
        if not channel or not isinstance(channel, discord.TextChannel):
            return

        for store_key in GAMERPOWER_ENDPOINTS:
            giveaways = await _fetch_store_giveaways(session, store_key)
            if giveaways is None:
                continue

            current_ids = {str(item['id']) for item in giveaways}
            known_ids = set(self._state.get(store_key, []))

            if not known_ids:
                await self._persist_store_ids(store_key, current_ids)
                continue

            new_items = [item for item in giveaways if str(item['id']) not in known_ids]
            for game in new_items:
                was_sent = await self._send_game_notification(channel, game, store_key, session)
                if was_sent:
                    known_ids.add(str(game['id']))
                    await self._persist_store_ids(store_key, known_ids)

            merged_ids = known_ids | current_ids
            if merged_ids != set(self._state.get(store_key, [])):
                await self._persist_store_ids(store_key, merged_ids)

    async def _fetch_latest_games_from_state(self, session: aiohttp.ClientSession):
        """Returns those games, newest published date first, because the debug command shows games the bot has already seen."""
        await self._ensure_state_loaded()
        latest_games = []
        for store_key in GAMERPOWER_ENDPOINTS:
            giveaways = await _fetch_store_giveaways(session, store_key)
            if giveaways is None:
                continue
            known_ids = set(self._state.get(store_key, []))
            for game in giveaways:
                if str(game['id']) in known_ids:
                    latest_games.append((store_key, game))
        latest_games.sort(key=lambda x: str(x[1].get('published_date') or ''), reverse=True)
        return latest_games

    async def _send_game_notification(
        self,
        channel: discord.TextChannel,
        game: dict,
        store_key: str,
        session: aiohttp.ClientSession,
    ):
        """Resolves the store link, sends the embed, and returns whether Discord accepted it, because one giveaway becomes one message in the free-games channel."""
        primary_url = _get_primary_game_url(game)
        game_url = await _resolve_store_game_url(session, primary_url, store_key)
        embed = _build_game_embed(game, store_key, game_url)
        try:
            await channel.send(embed=embed)
            return True
        except discord.HTTPException as e:
            print(f'Free games send error: {e}')
            return False
