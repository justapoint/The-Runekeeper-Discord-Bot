# Parses a channel preview into text and attachment urls, because telegram pages are HTML, and the Discord post needs plain text and links pulled out of that HTML.

from __future__ import annotations

import html as html_lib
import re
from datetime import datetime, timezone


_EMBED_DESCRIPTION_MAX = 4096
_EMBED_MESSAGE_TEXT_MAX = 6000
_MAX_CATCHUP_PAGES = 10
_DISCORD_EMBEDS_PER_MESSAGE = 10
_DISCORD_FILES_PER_MESSAGE = 10
_SENTENCE_END = re.compile(r'[.!?][»")\]]?(?:\s+|$)')


def _username_from_url(value: str) -> str:
    """Pulls a username from https://t.me/name, t.me/s/name, or @name."""
    value = (value or '').strip()
    if not value:
        return ''
    value = value.lstrip('@')
    m = re.search(r'(?:t\.me/s/|t\.me/)([A-Za-z0-9_]+)', value)
    if m:
        return m.group(1)
    if re.fullmatch(r'[A-Za-z0-9_]+', value):
        return value
    return ''


def _preview_url(username: str, before_id: int | None = None) -> str:
    url = f'https://t.me/s/{username}'
    if before_id is not None:
        url = f'{url}?before={before_id}'
    return url


def _parse_iso_dt(value: str) -> datetime | None:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def _html_to_text(raw_html: str) -> str:
    """Strips HTML from a post taken from the web preview."""
    text = re.sub(r'<br\s*/?>', '\n', raw_html, flags=re.IGNORECASE)
    text = re.sub(r'</p\s*>', '\n', text, flags=re.IGNORECASE)
    text = re.sub(r'<[^>]+>', '', text)
    text = html_lib.unescape(text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


_PHOTO_URL_PATTERNS = (
    r'class="[^"]*tgme_widget_message_photo[^"]*"[^>]*style="[^"]*background-image:url\(\'([^\']+)\'\)',
    r'style="[^"]*background-image:url\(\'([^\']+)\'\)"[^>]*class="[^"]*tgme_widget_message_photo',
)
_IMAGE_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp')
_FILE_URL_PATTERNS = (
    r'<video[^>]+src="([^"]+)"',
    r'<audio[^>]+src="([^"]+)"',
    r'<a class="[^"]*tgme_widget_message_document_wrap[^"]*"[^>]+href="(https://[^"]+)"',
    r'class="[^"]*tgme_widget_message_document[^"]*"[^>]*>.*?href="(https://cdn[^"]+)"',
)


def _extract_message_photo_urls(part: str) -> list[str]:
    """Every photo URL in the post body, including grouped media, leaving the author avatar out."""
    urls: list[str] = []
    seen: set[str] = set()
    for pattern in _PHOTO_URL_PATTERNS:
        for match in re.finditer(pattern, part):
            url = match.group(1)
            if url and url not in seen:
                seen.add(url)
                urls.append(url)
    return urls


def _extract_message_photo_url(part: str) -> str | None:
    urls = _extract_message_photo_urls(part)
    return urls[0] if urls else None


def _extract_message_file_urls(part: str, photo_urls: list[str] | None = None) -> list[str]:
    """Post attachments other than pictures, such as videos and documents."""
    skip = set(photo_urls or [])
    urls: list[str] = []
    seen: set[str] = set()
    for pattern in _FILE_URL_PATTERNS:
        for match in re.finditer(pattern, part, flags=re.DOTALL | re.IGNORECASE):
            url = match.group(1)
            if not url or url in skip or url in seen:
                continue
            if any(url.lower().split('?', 1)[0].endswith(ext) for ext in _IMAGE_EXTENSIONS):
                continue
            seen.add(url)
            urls.append(url)
    return urls


def _find_split_index(window: str) -> int | None:
    """A chunk ends at a blank line, the end of a sentence, or a single line break."""
    idx = window.rfind('\n\n')
    if idx != -1:
        return idx + 2
    last_sentence = 0
    for match in _SENTENCE_END.finditer(window):
        last_sentence = match.end()
    if last_sentence > 0:
        return last_sentence
    idx = window.rfind('\n')
    if idx != -1:
        return idx + 1
    idx = window.rfind(' ')
    if idx > 0:
        return idx + 1
    return None


def split_post_text(text: str, max_len: int) -> list[str]:
    """Splits a post so each piece fits Discord's length limit."""
    rest = (text or '').strip()
    if not rest:
        return []
    if max_len < 1:
        return [rest]
    chunks: list[str] = []
    while rest:
        if len(rest) <= max_len:
            chunks.append(rest)
            break
        window = rest[:max_len]
        cut = _find_split_index(window) or max_len
        if cut < 1:
            cut = max_len
        piece = rest[:cut].rstrip()
        rest = rest[cut:].lstrip()
        if piece:
            chunks.append(piece)
            continue
        chunks.append(rest[:max_len])
        rest = rest[max_len:].lstrip()
    return chunks


def _is_unsupported_message(part: str) -> bool:
    """Polls and service messages, such as a pin, stay out of the repost."""
    if 'tgme_widget_message_poll' in part:
        return True
    if 'service_message' in part:
        return True
    return False


def _parse_posts_from_html(page_html: str, username: str) -> list[dict]:
    """Reads tgme_widget_message blocks from the channel preview HTML."""
    parts = re.split(r'(?=<div class="tgme_widget_message )', page_html)
    posts: list[dict] = []
    for part in parts:
        post_m = re.search(r'data-post="([^"]+)"', part)
        if not post_m:
            continue
        data_post = post_m.group(1)
        if '/' not in data_post:
            continue
        channel_part, id_part = data_post.split('/', 1)
        if channel_part.lower() != username.lower():
            continue
        try:
            message_id = int(id_part)
        except ValueError:
            continue

        dt_m = re.search(r'<time[^>]*datetime="([^"]+)"', part)
        published_at = _parse_iso_dt(dt_m.group(1) if dt_m else '')
        if published_at is None:
            continue

        text_m = re.search(
            r'class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>',
            part,
            re.DOTALL,
        )
        text = _html_to_text(text_m.group(1)) if text_m else ''
        photo_urls = _extract_message_photo_urls(part)
        photo_url = photo_urls[0] if photo_urls else None
        file_urls = _extract_message_file_urls(part, photo_urls)
        skip = _is_unsupported_message(part) or (not text and not photo_urls and not file_urls)

        posts.append(
            {
                'message_id': message_id,
                'username': username,
                'url': f'https://t.me/{username}/{message_id}',
                'published_at': published_at,
                'text': text,
                'photo_url': photo_url,
                'photo_urls': photo_urls,
                'file_urls': file_urls,
                'skip': skip,
            }
        )
    return posts
