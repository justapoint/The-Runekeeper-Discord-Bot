# Defines the bonk template and pastes avatars onto it, because meme templates describe where an avatar sits, and the command should only ask for a template by name.

# What to do: replace every "" with your own sentence.
# Why it is empty: this copy ships without the author's wording, so you write yours.
# Why the bot still runs: a blank sentence is skipped, so that reply stays quiet.
# A list of "" is random variants. Copy a line to add one. Delete a line to remove one.
# Keep {curly} names exactly. The bot fills them. A renamed placeholder comes out blank.

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from easy_pil import Editor, load_image_async
from PIL import Image

from utils.keyboard_layout import en_to_ru, ru_to_en

MEMES_DIR = Path('assets/memes')

SHAPE_CIRCLE = 'circle'
SHAPE_ROUNDED = 'rounded'

SLOT_X = 'x'
SLOT_Y = 'y'


@dataclass(frozen=True)
class AvatarSlot:
    """One avatar slot on a meme template. cx and cy are the center in source pixels, size is the square before the mask, and shape is SHAPE_CIRCLE or SHAPE_ROUNDED."""

    key: str
    cx: int
    cy: int
    size: int
    shape: str = SHAPE_CIRCLE


@dataclass(frozen=True)
class MemeTemplate:
    key: str
    title_en: str
    title_ru: str
    filename: str
    slots: tuple[AvatarSlot, ...]
    aliases: tuple[str, ...] = ()
    guide: str = ''

    @property
    def image_path(self) -> Path:
        return MEMES_DIR / self.filename

    @property
    def display_name(self) -> str:
        return f'{self.title_en} ({self.title_ru})'


MEMES: dict[str, MemeTemplate] = {
    'bonk': MemeTemplate(
        key='bonk',
        title_en='Bonk',
        title_ru="",
        filename='bonk.png',
        aliases=("",),
        slots=(
            AvatarSlot(SLOT_X, cx=690, cy=230, size=416, shape=SHAPE_CIRCLE),
            AvatarSlot(SLOT_Y, cx=1380, cy=520, size=200, shape=SHAPE_CIRCLE),
        ),
        guide=(
            ""
            ""
            ""
            ""
        ),
    ),
}


def _name_variants(value: str) -> set[str]:
    text = (value or '').strip().lower()
    if not text:
        return set()
    return {text, en_to_ru(text).lower(), ru_to_en(text).lower()}


def _build_lookup() -> dict[str, str]:
    lookup: dict[str, str] = {}
    for key, meme in MEMES.items():
        names = {key, meme.title_en, meme.title_ru, *meme.aliases}
        for name in names:
            for variant in _name_variants(name):
                lookup[variant] = key
    return lookup


_MEME_LOOKUP = _build_lookup()


def list_meme_names() -> list[str]:
    """A readable meme list for hints."""
    return [f'`{m.key}`/`{m.title_ru.lower()}`' for m in MEMES.values()]


def resolve_meme(name: str | None) -> MemeTemplate | None:
    if not name:
        return None
    key = _MEME_LOOKUP.get(name.strip().lower())
    if not key:
        # Try again by treating the whole word as typed on the other keyboard layout.
        for variant in _name_variants(name):
            key = _MEME_LOOKUP.get(variant)
            if key:
                break
    if not key:
        return None
    return MEMES[key]


def _prepare_avatar(editor: Editor, size: int, shape: str) -> Editor:
    avatar = editor.resize((size, size))
    if shape == SHAPE_CIRCLE:
        return avatar.circle_image()
    if shape == SHAPE_ROUNDED:
        return avatar.rounded_corners(radius=max(4, size // 5))
    return avatar


async def load_user_avatar_image(user) -> Image.Image:
    url = str(user.display_avatar.replace(size=256).url)
    picture = await load_image_async(url)
    return picture.convert('RGBA')


def map_users_to_slots(
    meme: MemeTemplate,
    caller,
    other=None,
) -> dict[str, object]:
    """X is always the caller. Y is the other member, or the caller again."""
    mapping: dict[str, object] = {}
    for slot in meme.slots:
        if slot.key == SLOT_Y:
            mapping[slot.key] = other or caller
        else:
            mapping[slot.key] = caller
    return mapping


def _compose_meme_sync(
    meme: MemeTemplate,
    avatar_by_slot: dict[str, Image.Image],
) -> BytesIO:
    """Builds the meme on the CPU. Call it through asyncio.to_thread."""
    with Image.open(meme.image_path) as raw:
        base = raw.convert('RGBA')

    canvas = Editor(base)
    for slot in meme.slots:
        avatar = avatar_by_slot[slot.key]
        prepared = _prepare_avatar(
            Editor(avatar.copy()),
            slot.size,
            slot.shape,
        )
        paste_x = slot.cx - slot.size // 2
        paste_y = slot.cy - slot.size // 2
        canvas.paste(prepared, (paste_x, paste_y))

    buffer = BytesIO()
    canvas.image.save(buffer, format='PNG')
    buffer.seek(0)
    return buffer


async def render_meme(meme: MemeTemplate, users_by_slot: dict[str, object]) -> BytesIO:
    avatar_cache: dict[int, Image.Image] = {}
    avatar_by_slot: dict[str, Image.Image] = {}

    for slot in meme.slots:
        user = users_by_slot[slot.key]
        user_id = getattr(user, 'id', id(user))
        if user_id not in avatar_cache:
            avatar_cache[user_id] = await load_user_avatar_image(user)
        avatar_by_slot[slot.key] = avatar_cache[user_id]

    return await asyncio.to_thread(_compose_meme_sync, meme, avatar_by_slot)
