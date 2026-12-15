# Describes one panel message and hashes the list, because a panel is a list of messages, pictures, and buttons, and two refreshes must detect when that list changed.

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import discord


@dataclass
class PanelMessageSpec:
    """One message in a panel."""

    content: str | None = None
    embed: discord.Embed | None = None
    file_path: Path | str | None = None
    view: discord.ui.View | None = None
    allowed_mentions: discord.AllowedMentions | None = None
    # Extra material for the hash. Button custom ids already live on the view.
    extra_hash: str = ''

    def hash_material(self) -> str:
        parts: list[str] = []
        if self.content is not None:
            parts.append(f'c:{self.content}')
        if self.embed is not None:
            parts.append(
                'e:'
                + json.dumps(self.embed.to_dict(), sort_keys=True, ensure_ascii=False)
            )
        if self.file_path is not None:
            parts.append(f'f:{_file_fingerprint(Path(self.file_path))}')
        if self.view is not None:
            view_bits: list[str] = []
            for item in self.view.children:
                view_bits.append(
                    f'{getattr(item, "custom_id", None)}:'
                    f'{getattr(item, "label", None)}:'
                    f'{_emoji_key(getattr(item, "emoji", None))}'
                )
            parts.append('v:' + '|'.join(view_bits))
        if self.extra_hash:
            parts.append(f'x:{self.extra_hash}')
        return '\n'.join(parts)


def _emoji_key(emoji: Any) -> str:
    if emoji is None:
        return ''
    if isinstance(emoji, str):
        return emoji
    name = getattr(emoji, 'name', None) or ''
    emoji_id = getattr(emoji, 'id', None)
    if emoji_id:
        return f'{name}:{emoji_id}'
    return str(name)


def _file_fingerprint(path: Path) -> str:
    """Hash of the file bytes, because file mtime changes on every Docker or Railway deploy."""
    if not path.is_file():
        return f'{path.name}:missing'
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    return f'{path.name}:{len(data)}:{digest}'


def content_hash(specs: list[PanelMessageSpec]) -> str:
    blob = '\n---\n'.join(spec.hash_material() for spec in specs)
    return hashlib.sha256(blob.encode('utf-8')).hexdigest()
