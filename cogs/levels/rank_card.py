# Builds the rank-card image for one member, because drawing a rank card is slow image work, so the command only asks for the finished picture.

"""Builds the rank-card image."""

from __future__ import annotations

import asyncio
import sys
import traceback
from io import BytesIO

import discord
from PIL import Image
from easy_pil import Canvas, Editor

from utils.communication_levels import get_communication_level_title
from utils.database import db
from utils.economy_gates import has_duelist_role
from utils.levels import get_xp_required_for_next_level
from utils.messages import GUEST_BOOK_NEED_INTRO, LEVELS_ERROR_TRY_LATER
from utils.mixed_fonts import load_font
from utils.rank_card_theme import *

from .rank_card_draw import (
    draw_mixed_text_with_shadow,
    draw_text_with_shadow,
    mixed_text_ink_offsets,
    mixed_text_width,
    truncate_text_to_width,
)


def clamp_bar_percentage(raw_percentage):
    """Clamps the raw percentage between 4 and 100, because the progress bar library expects a percentage it can draw, including a visible sliver at the start."""
    return max(4, min(100, raw_percentage))


def crop_background_to_canvas(source, fill_color):
    """Crops the image from the center to the canvas and pads with the fill color when the source is smaller, because a background should keep its original pixels and still match the card size."""
    src_w, src_h = source.size
    crop_w = min(src_w, CANVAS_WIDTH)
    crop_h = min(src_h, CANVAS_HEIGHT)
    left = max(0, (src_w - crop_w) // 2)
    top = max(0, (src_h - crop_h) // 2)
    cropped = source.crop((left, top, left + crop_w, top + crop_h))

    if crop_w == CANVAS_WIDTH and crop_h == CANVAS_HEIGHT:
        return cropped

    canvas = Image.new('RGBA', (CANVAS_WIDTH, CANVAS_HEIGHT), fill_color)
    paste_x = (CANVAS_WIDTH - crop_w) // 2
    paste_y = (CANVAS_HEIGHT - crop_h) // 2
    canvas.paste(cropped, (paste_x, paste_y))
    return canvas


def create_rank_card_background(theme, background_path=None):
    """Uses the background image cropped to the canvas, or a flat theme color when the file is missing, because the card needs a backdrop before any text is drawn."""
    fallback_background = Editor(Canvas((CANVAS_WIDTH, CANVAS_HEIGHT), color=theme['background_color']))
    if not background_path or not background_path.exists():
        return fallback_background

    try:
        with Image.open(background_path) as bg_image:
            source = bg_image.convert('RGBA')
        cropped = crop_background_to_canvas(source, theme['background_color'])
        return Editor(cropped)
    except Exception as e:
        print(f'Levels _create_rank_card_background error: {e}', file=sys.stderr)
        return fallback_background


def draw_rank_card_identity(background, *, theme, display_name, level, profile_picture):
    """Pastes the avatar, shrinks the name until it fits, and draws the title and the line, because the name, title, avatar, and divider are one block the rest of the card sits around."""
    font_small = load_font(RANK_CARD_FONT_PATH, FONT_SMALL_SIZE)
    font_small_num = load_font(RANK_CARD_NUMERIC_FONT_PATH, FONT_NUMERIC_SIZE)
    font_small_sym = load_font(RANK_CARD_SYMBOL_FONT_PATH, FONT_NUMERIC_SIZE)

    title_text = get_communication_level_title(level)
    title_width = font_small.getlength(title_text)
    name_max_width = max(0, TITLE_TEXT_X - NAME_X - NAME_TITLE_GAP - title_width)

    name_size = FONT_NAME_SIZE
    name = display_name
    font_big = load_font(RANK_CARD_FONT_PATH, name_size)
    font_big_sym = load_font(RANK_CARD_SYMBOL_FONT_PATH, name_size)
    while name_size > 36:
        width = mixed_text_width(
            name,
            text_font=font_big,
            text_path=RANK_CARD_FONT_PATH,
            numeric_font=font_big_sym,
            numeric_path=RANK_CARD_SYMBOL_FONT_PATH,
            symbol_font=font_big_sym,
            symbol_path=RANK_CARD_SYMBOL_FONT_PATH,
            size=name_size,
        )
        if width <= name_max_width:
            break
        name_size -= 4
        font_big = load_font(RANK_CARD_FONT_PATH, name_size)
        font_big_sym = load_font(RANK_CARD_SYMBOL_FONT_PATH, name_size)
    name = truncate_text_to_width(name, font_big, name_max_width)

    if profile_picture is not None:
        profile = Editor(profile_picture).resize((AVATAR_SIZE, AVATAR_SIZE)).circle_image()
    else:
        profile = Editor(
            Canvas((AVATAR_SIZE, AVATAR_SIZE), color=theme['dark_circle_color'])
        ).circle_image()
    background.paste(profile, (AVATAR_X, AVATAR_Y))

    gap = SEPARATOR_TEXT_GAP
    _name_top, name_bottom = mixed_text_ink_offsets(
        name,
        text_font=font_big,
        text_path=RANK_CARD_FONT_PATH,
        numeric_font=font_big_sym,
        numeric_path=RANK_CARD_SYMBOL_FONT_PATH,
        symbol_font=font_big_sym,
        symbol_path=RANK_CARD_SYMBOL_FONT_PATH,
        size=name_size,
    )
    name_y = SEPARATOR_LINE_Y - gap - name_bottom
    draw_mixed_text_with_shadow(
        background,
        (NAME_X, name_y),
        name,
        text_font=font_big,
        text_path=RANK_CARD_FONT_PATH,
        numeric_font=font_big_sym,
        numeric_path=RANK_CARD_SYMBOL_FONT_PATH,
        symbol_font=font_big_sym,
        symbol_path=RANK_CARD_SYMBOL_FONT_PATH,
        size=name_size,
        color=theme['text_color'],
    )
    draw_text_with_shadow(
        background,
        (TITLE_TEXT_X, name_y),
        title_text,
        font_small,
        theme['progress_bar_fill_communication'],
        align='right',
    )
    background.rectangle(
        (SEPARATOR_LINE_X, SEPARATOR_LINE_Y),
        width=SEPARATOR_LINE_WIDTH,
        height=SEPARATOR_LINE_HEIGHT,
        fill=theme['separator_line_color'],
    )
    return font_small, font_small_num, font_small_sym


def compose_rank_card_bytes(*, theme, background_path, display_name, level, current_xp_in_level, xp_needed_for_next, comm_place, profile_picture, danger_level=1, show_danger=True):
    """Draws the identity, the place and level line, the progress bar, and the xp text, then returns the image bytes, because building the picture is CPU work and runs off the event loop."""
    from utils.danger_level import to_roman
    background = create_rank_card_background(theme, background_path)
    font_small, font_small_num, font_small_sym = draw_rank_card_identity(
        background,
        theme=theme,
        display_name=display_name,
        level=level,
        profile_picture=profile_picture,
    )
    progress_percentage = current_xp_in_level / xp_needed_for_next * 100 if xp_needed_for_next > 0 else 100
    progress_percentage = clamp_bar_percentage(progress_percentage)
    gap = SEPARATOR_TEXT_GAP
    rank_text = f'{int(comm_place)}  | {int(level)} '
    if show_danger:
        rank_text = f'{rank_text} | {to_roman(danger_level)}'
    rank_top, _rank_bottom = mixed_text_ink_offsets(rank_text, text_font=font_small, text_path=RANK_CARD_FONT_PATH, numeric_font=font_small_num, numeric_path=RANK_CARD_NUMERIC_FONT_PATH, symbol_font=font_small_sym, symbol_path=RANK_CARD_SYMBOL_FONT_PATH, size=FONT_SMALL_SIZE)
    rank_y = SEPARATOR_LINE_Y + SEPARATOR_LINE_HEIGHT + gap - rank_top
    draw_mixed_text_with_shadow(background, (RANK_TEXT_X, rank_y), rank_text, text_font=font_small, text_path=RANK_CARD_FONT_PATH, numeric_font=font_small_num, numeric_path=RANK_CARD_NUMERIC_FONT_PATH, symbol_font=font_small_sym, symbol_path=RANK_CARD_SYMBOL_FONT_PATH, size=FONT_SMALL_SIZE, color=theme['text_color'])
    background.rectangle((PROGRESS_BAR_X, PROGRESS_BAR_Y), width=PROGRESS_BAR_WIDTH, height=PROGRESS_BAR_HEIGHT, color=theme['progress_bar_background'], radius=PROGRESS_BAR_RADIUS)
    background.bar((PROGRESS_BAR_X, PROGRESS_BAR_Y), max_width=PROGRESS_BAR_WIDTH, height=PROGRESS_BAR_HEIGHT, percentage=progress_percentage, color=theme['progress_bar_fill_communication'], radius=PROGRESS_BAR_RADIUS)
    comm_xp_text = f'{int(current_xp_in_level)} / {int(xp_needed_for_next)} XP'
    _xp_top, xp_bottom = mixed_text_ink_offsets(comm_xp_text, text_font=font_small, text_path=RANK_CARD_FONT_PATH, numeric_font=font_small_num, numeric_path=RANK_CARD_NUMERIC_FONT_PATH, symbol_font=font_small_sym, symbol_path=RANK_CARD_SYMBOL_FONT_PATH, size=FONT_SMALL_SIZE)
    xp_y = PROGRESS_BAR_Y - gap - xp_bottom
    draw_mixed_text_with_shadow(background, (COMM_XP_TEXT_X, xp_y), comm_xp_text, text_font=font_small, text_path=RANK_CARD_FONT_PATH, numeric_font=font_small_num, numeric_path=RANK_CARD_NUMERIC_FONT_PATH, symbol_font=font_small_sym, symbol_path=RANK_CARD_SYMBOL_FONT_PATH, size=FONT_SMALL_SIZE, color=theme['text_color'], align='right')
    raw = background.image_bytes
    if hasattr(raw, 'seek'):
        raw.seek(0)
        return raw
    buf = BytesIO(raw)
    buf.seek(0)
    return buf


async def _load_member_avatar(member) -> Image.Image | None:
    """Downloads the display avatar as a PNG and returns a Pillow image, because the card shows the member's picture, and Discord serves it as a separate download."""
    asset = getattr(member, 'display_avatar', None)
    if asset is None:
        return None
    try:
        data = await asset.replace(format='png', size=256).read()
        return Image.open(BytesIO(data)).convert('RGBA')
    except Exception:
        return None


async def build_rank_card(guild, member):
    """Loads the member's xp, theme, rank, and avatar, composes the image, and returns the Discord file or an error message, because commands ask for one file and an error sentence, and the drawing stays in this module."""
    try:
        user_data = await db.get_user_data(member.id)
        if not user_data:
            return None, GUEST_BOOK_NEED_INTRO

        level = user_data['level']
        xp = user_data['xp']
        theme = get_rank_card_theme(level)
        xp_needed_for_next = get_xp_required_for_next_level(level)
        current_xp_in_level = xp
        comm_place = await db.get_user_rank(member.id)

        profile_picture = await _load_member_avatar(member)

        display_name = member.display_name
        background_path = get_rank_card_background_path(level)
        try:
            danger_level = await db.get_danger_level(member.id)
        except Exception:
            danger_level = 1

        show_danger = has_duelist_role(member)

        def _compose():
            """Calls compose_rank_card_bytes with the member's already loaded data, because pillow drawing blocks the event loop, so the card is composed off the Discord thread."""
            return compose_rank_card_bytes(
                theme=theme,
                background_path=background_path,
                display_name=display_name,
                level=level,
                current_xp_in_level=current_xp_in_level,
                xp_needed_for_next=xp_needed_for_next,
                comm_place=comm_place,
                profile_picture=profile_picture,
                danger_level=danger_level,
                show_danger=show_danger,
            )

        image_bytes = await asyncio.to_thread(_compose)
        payload = image_bytes.getvalue() if hasattr(image_bytes, 'getvalue') else bytes(image_bytes)
        buf = BytesIO(payload)
        buf.seek(0)
        file = discord.File(fp=buf, filename='levelcard.png')
        return (file, None)
    except Exception as e:
        print(f'Levels _build_rank_card error: {e}', file=sys.stderr)
        traceback.print_exc()
        return (None, LEVELS_ERROR_TRY_LATER)


__all__ = [
    'build_rank_card',
    'clamp_bar_percentage',
    'compose_rank_card_bytes',
    'create_rank_card_background',
    'crop_background_to_canvas',
    'truncate_text_to_width',
]
