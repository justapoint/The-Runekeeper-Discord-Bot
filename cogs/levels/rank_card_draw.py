# Paints those pieces onto the rank card, because shadows, mixed fonts, and pixel positions are drawing details the card builder calls from here.

"""Low-level rank card drawing: fonts, shadows, mixed text."""

from __future__ import annotations
from PIL import Image, ImageDraw
from utils.mixed_fonts import iter_font_runs
from utils.rank_card_theme import TEXT_SHADOW_OFFSET_X, TEXT_SHADOW_OFFSET_Y

def truncate_text_to_width(text: str, font, max_width: int) -> str:
    """Shortens the text and adds an ellipsis until the pixel width fits, because a name that is wider than its box would spill over the card."""
    if max_width <= 0:
        return ''
    if font.getlength(text) <= max_width:
        return text
    ellipsis = '...'
    if font.getlength(ellipsis) > max_width:
        return ''
    trimmed = text
    while trimmed and font.getlength(f'{trimmed}{ellipsis}') > max_width:
        trimmed = trimmed[:-1]
    return f'{trimmed}{ellipsis}' if trimmed else ellipsis

def mixed_text_width(text: str, *, text_font, text_path: str, numeric_font, numeric_path: str, symbol_font, symbol_path: str, size: int) -> float:
    """Returns the pixel width of the text after splitting it across the letter, digit, and symbol fonts, because the name is shrunk until it fits, and the width has to count every font in the string."""
    runs = _mixed_text_runs(
        text,
        text_font=text_font,
        text_path=text_path,
        numeric_font=numeric_font,
        numeric_path=numeric_path,
        symbol_font=symbol_font,
        symbol_path=symbol_path,
        size=size,
    )
    return float(sum(font.getlength(chunk) for font, chunk in runs))


def _mixed_text_runs(text: str, *, text_font, text_path: str, numeric_font, numeric_path: str, symbol_font, symbol_path: str, size: int) -> list[tuple]:
    """Returns the font and substring runs for this text, because drawing and measuring must split the string the same way."""
    return list(iter_font_runs(text, text_font=text_font, text_path=text_path, numeric_font=numeric_font, numeric_path=numeric_path, symbol_font=symbol_font, symbol_path=symbol_path, size=size))

def _mixed_chunk_y(y: float, font, chunk: str, ref_center: float, ref_bottom: float) -> float:
    """Shifts a chunk so digits share the letter center and dots sit on the bottom, because digits and ellipsis dots sit on a different vertical line than letters."""
    try:
        box = font.getbbox(chunk)
    except Exception:
        return y
    top, bottom = (box[1], box[3])
    if chunk and all((ch in '.…·' for ch in chunk)):
        return y + (ref_bottom - bottom)
    chunk_center = (top + bottom) / 2.0
    return y + (ref_center - chunk_center)

def mixed_text_ink_offsets(text: str, *, text_font, text_path: str, numeric_font, numeric_path: str, symbol_font, symbol_path: str, size: int) -> tuple[int, int]:
    """Returns how far the ink extends above and below the anchor, because the gap around the divider is measured from visible ink, so the line stays clear of tall letters."""
    runs = _mixed_text_runs(text, text_font=text_font, text_path=text_path, numeric_font=numeric_font, numeric_path=numeric_path, symbol_font=symbol_font, symbol_path=symbol_path, size=size)
    if not runs:
        return (0, size)
    try:
        ref_box = text_font.getbbox('А')
    except Exception:
        ref_box = (0, 0, size, size)
    ref_top, ref_bottom = (ref_box[1], ref_box[3])
    ref_center = (ref_top + ref_bottom) / 2.0
    total_width = int(sum((font.getlength(chunk) for font, chunk in runs))) + 16
    probe_h = max(64, size * 4)
    probe = Image.new('L', (max(64, total_width), probe_h), 255)
    draw = ImageDraw.Draw(probe)
    origin_y = probe_h // 3
    cursor_x = 8.0
    for font, chunk in runs:
        draw.text((cursor_x, _mixed_chunk_y(origin_y, font, chunk, ref_center, ref_bottom)), chunk, font=font, fill=0)
        cursor_x += font.getlength(chunk)
    ink = probe.point(lambda pixel: 255 if pixel < 128 else 0)
    box = ink.getbbox()
    if box is None:
        return (0, size)
    return (int(box[1] - origin_y), int(box[3] - origin_y))

def draw_text_with_shadow(editor, position, text, font, color, align='left'):
    """Draws a black copy offset by the shadow, then the text in the main color, because card text needs a shadow so it stays readable on the background."""
    x, y = position
    shadow_pos = (x + TEXT_SHADOW_OFFSET_X, y + TEXT_SHADOW_OFFSET_Y)
    editor.text(shadow_pos, text, font=font, color='#000000', align=align)
    editor.text(position, text, font=font, color=color, align=align)

def draw_mixed_text_with_shadow(editor, position, text: str, *, text_font, text_path: str, numeric_font, numeric_path: str, symbol_font, symbol_path: str, size: int, color: str, align: str='left') -> None:
    """Draws the shadow and the text in font runs, with digits centered on the letters and ellipsis dots along the bottom, because a name mixes letters and digits, and each part uses its own font and the same shadow."""
    runs = _mixed_text_runs(text, text_font=text_font, text_path=text_path, numeric_font=numeric_font, numeric_path=numeric_path, symbol_font=symbol_font, symbol_path=symbol_path, size=size)
    if not runs:
        return
    total_width = sum((font.getlength(chunk) for font, chunk in runs))
    x, y = position
    if align == 'right':
        x -= total_width
    elif align == 'center':
        x -= total_width / 2
    try:
        ref_box = text_font.getbbox('А')
    except Exception:
        ref_box = (0, 0, size, size)
    ref_top, ref_bottom = (ref_box[1], ref_box[3])
    ref_center = (ref_top + ref_bottom) / 2.0
    draw = ImageDraw.Draw(editor.image)
    for pass_color, dx, dy in (('#000000', TEXT_SHADOW_OFFSET_X, TEXT_SHADOW_OFFSET_Y), (color, 0, 0)):
        cursor_x = x
        for font, chunk in runs:
            draw.text((cursor_x + dx, _mixed_chunk_y(y, font, chunk, ref_center, ref_bottom) + dy), chunk, font=font, fill=pass_color)
            cursor_x += font.getlength(chunk)
