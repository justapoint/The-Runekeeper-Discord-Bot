# Paints the podium image, because the leaderboard is a picture of many members, and that layout is separate from a single rank card.

"""Builds the leaderboard image."""

from __future__ import annotations

import asyncio
from io import BytesIO

import discord
from PIL import Image, ImageDraw
from easy_pil import Editor

from utils.database import db
from utils.items import duel_power_sort_key
from utils.levels import *
from utils.mixed_fonts import iter_font_runs, load_font
from utils.settings import DEFAULT_USER_COINS

from .rank_card import truncate_text_to_width


def format_leaderboard_cell(name: str, font, max_width: int) -> str:
    """Returns the name cut to the pixel width of the cell, because a nickname has to fit the column or it spills into the next one."""
    return truncate_text_to_width(name, font, max_width)


def display_name(guild, user_id: int) -> str:
    """Returns the member's display name, or the user id when they are gone, because the podium shows a name, and the member may have left the server."""
    member = guild.get_member(user_id)
    if member is not None:
        return member.display_name or str(member)
    return f' {user_id}'


async def collect_leaderboard_columns(guild) -> tuple[list[str], list[str], list[str]]:
    """Returns the top 10 names for xp, for gold, and for duel power, because the podium has three rankings, and each one is sorted on its own."""
    xp_rows = await db.get_top_users(10)
    gold_rows = await db.get_top_users_by_coins(10)
    inventories = await db.get_all_user_item_counts_map()
    coins_map = await db.get_all_user_coins_map()
    danger_map = await db.get_all_user_danger_levels_map()

    candidate_ids = set(inventories.keys()) | set(coins_map.keys())
    power_ranked = sorted(
        candidate_ids,
        key=lambda uid: duel_power_sort_key(
            inventories.get(uid, {}),
            coins_map.get(uid, DEFAULT_USER_COINS),
            danger_map.get(uid, 1),
        ),
        reverse=True,
    )[:10]

    font = load_font(LEADERBOARD_FONT_PATH, FONT_CELL_SIZE)
    xp_width = col_max_width(1)
    gold_width = col_max_width(2)
    power_width = col_max_width(3)

    xp_cells = [
        format_leaderboard_cell(
            display_name(guild, int(row['user_id'])),
            font,
            xp_width,
        )
        for row in xp_rows
    ]
    gold_cells = [
        format_leaderboard_cell(
            display_name(guild, int(row['user_id'])),
            font,
            gold_width,
        )
        for row in gold_rows
    ]
    power_cells = [
        format_leaderboard_cell(
            display_name(guild, uid),
            font,
            power_width,
        )
        for uid in power_ranked
    ]

    return xp_cells, gold_cells, power_cells


def draw_leaderboard_text(
    image: Image.Image,
    center: tuple[float, float],
    text: str,
    font,
    color: str,
    *,
    stroke_width: int = TEXT_STROKE_WIDTH,
) -> None:
    """Draws the text so the visible ink sits on the given center, because centering by the font box leaves the ink looking off on this type."""
    if not text:
        return
    probe_w = max(64, int(font.size) * (len(text) + 4))
    probe_h = max(64, int(font.size) * 4)
    probe = Image.new('L', (probe_w, probe_h), 255)
    probe_draw = ImageDraw.Draw(probe)
    probe_cx, probe_cy = probe_w / 2, probe_h / 2
    probe_draw.text(
        (probe_cx, probe_cy),
        text,
        font=font,
        fill=0,
        anchor='mm',
        **(
            {'stroke_width': stroke_width, 'stroke_fill': 0}
            if stroke_width > 0
            else {}
        ),
    )
    ink_mask = probe.point(lambda pixel: 255 if pixel < 128 else 0)
    ink_box = ink_mask.getbbox()
    if ink_box is not None:
        left, top, right, bottom = ink_box
        pixels = ink_mask.load()
        ink_sum_x = 0
        ink_sum_y = 0
        ink_count = 0
        for y in range(top, bottom):
            for x in range(left, right):
                if pixels[x, y]:
                    ink_sum_x += x
                    ink_sum_y += y
                    ink_count += 1
        if ink_count:
            dx = probe_cx - ink_sum_x / ink_count
            dy = probe_cy - ink_sum_y / ink_count
        else:
            dx = dy = 0.0
    else:
        dx = dy = 0.0

    draw = ImageDraw.Draw(image)
    if stroke_width > 0:
        draw.text(
            (center[0] + dx, center[1] + dy),
            text,
            font=font,
            fill=color,
            anchor='mm',
            stroke_width=stroke_width,
            stroke_fill=color,
        )
    else:
        draw.text(
            (center[0] + dx, center[1] + dy),
            text,
            font=font,
            fill=color,
            anchor='mm',
        )


def draw_leaderboard_mixed_text(
    image: Image.Image,
    center: tuple[float, float],
    text: str,
    *,
    text_font,
    text_path: str,
    numeric_font,
    numeric_path: str,
    symbol_font,
    symbol_path: str,
    size: int,
    color: str,
    stroke_width: int = TEXT_STROKE_WIDTH,
) -> None:
    """Draws the text in font runs, centered on the visible ink, because a cell can mix letters and digits, and each part uses its own font."""
    if not text:
        return
    runs = list(
        iter_font_runs(
            text,
            text_font=text_font,
            text_path=text_path,
            numeric_font=numeric_font,
            numeric_path=numeric_path,
            symbol_font=symbol_font,
            symbol_path=symbol_path,
            size=size,
        )
    )
    if not runs:
        return

    if len({id(font) for font, _ in runs}) == 1:
        draw_leaderboard_text(
            image,
            center,
            text,
            runs[0][0],
            color,
            stroke_width=stroke_width,
        )
        return

    ascent, _descent = text_font.getmetrics()
    baseline_y = center[1] + ascent / 2.0

    total_w = sum(font.getlength(chunk) for font, chunk in runs)
    start_x = center[0] - total_w / 2.0

    draw = ImageDraw.Draw(image)
    draw_kwargs = (
        {'stroke_width': stroke_width, 'stroke_fill': color}
        if stroke_width > 0
        else {}
    )
    cursor_x = start_x
    for font, chunk in runs:
        draw.text(
            (cursor_x, baseline_y),
            chunk,
            font=font,
            fill=color,
            anchor='ls',
            **draw_kwargs,
        )
        cursor_x += font.getlength(chunk)


def compose_leaderboard_bytes(xp_cells, gold_cells, power_cells):
    """Draws the headers, the rank numbers, and the three name columns onto the background, because painting the podium is CPU work and runs off the event loop."""
    with Image.open(LEADERBOARD_BACKGROUND_PATH) as board_image:
        canvas = board_image.convert('RGBA')

    font_header = load_font(LEADERBOARD_FONT_PATH, FONT_HEADER_SIZE)
    font_rank = load_font(LEADERBOARD_NUMERIC_FONT_PATH, FONT_RANK_SIZE)
    font_cell = load_font(LEADERBOARD_FONT_PATH, FONT_CELL_SIZE)
    font_cell_num = load_font(LEADERBOARD_NUMERIC_FONT_PATH, max(1, int(FONT_CELL_SIZE * 0.8)))
    font_cell_sym = load_font(LEADERBOARD_SYMBOL_FONT_PATH, FONT_CELL_SIZE)

    for col_index, title in enumerate(HEADERS):
        if not title:
            continue
        draw_leaderboard_text(
            canvas,
            (COL_CENTERS[col_index], HEADER_CENTER_Y),
            title,
            font_header,
            INK_COLOR,
        )

    for rank in range(1, 11):
        draw_leaderboard_text(
            canvas,
            (COL_CENTERS[0], ROW_CENTERS[rank - 1]),
            str(rank),
            font_rank,
            INK_COLOR,
        )

    columns = (xp_cells, gold_cells, power_cells)
    for col_offset, cells in enumerate(columns, start=1):
        for rank_index, text in enumerate(cells):
            if rank_index >= len(ROW_CENTERS):
                break
            draw_leaderboard_mixed_text(
                canvas,
                (COL_CENTERS[col_offset], ROW_CENTERS[rank_index]),
                text,
                text_font=font_cell,
                text_path=LEADERBOARD_FONT_PATH,
                numeric_font=font_cell_num,
                numeric_path=LEADERBOARD_NUMERIC_FONT_PATH,
                symbol_font=font_cell_sym,
                symbol_path=LEADERBOARD_SYMBOL_FONT_PATH,
                size=FONT_CELL_SIZE,
                color=INK_COLOR,
            )

    editor = Editor(canvas)
    raw = editor.image_bytes
    if hasattr(raw, 'seek'):
        raw.seek(0)
        return raw
    buf = BytesIO(raw)
    buf.seek(0)
    return buf


async def build_leaderboard_image(guild):
    """Collects the three columns, paints the image, and returns it as leaderboard.png, because the command asks for one Discord file."""
    if not LEADERBOARD_BACKGROUND_PATH.exists():
        raise FileNotFoundError(f'Leaderboard background not found: {LEADERBOARD_BACKGROUND_PATH}')
    cells = await collect_leaderboard_columns(guild)
    image_bytes = await asyncio.to_thread(compose_leaderboard_bytes, *cells)
    return discord.File(fp=image_bytes, filename='leaderboard.png')
