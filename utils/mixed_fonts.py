# Renders one string with those fonts, because the rank card draws letters and digits in different fonts, and that split is used by the card painter.

"""Renders text, digits, and symbols with different fonts."""

from __future__ import annotations

from functools import lru_cache

from PIL import ImageFont


@lru_cache(maxsize=32)
def load_font(path: str, size: int):
    """Loads a TrueType font at the given size and caches it, because opening the same font file on every glyph is slow."""
    return ImageFont.truetype(font=path, size=size)


@lru_cache(maxsize=32)
def _notdef_mask(path: str, size: int) -> bytes:
    """Loads the font and returns the cached mask bytes of the missing-glyph placeholder, because a missing glyph looks like the font's empty box, so that box has to be known."""
    font = load_font(path, size)
    return bytes(font.getmask('\ufffe'))


def font_has_glyph(font, path: str, size: int, ch: str) -> bool:
    """Returns False when the glyph is missing, including the typical empty box, because a font that lacks a character would draw an empty box."""
    if not ch or ch.isspace():
        return True
    actual_size = int(getattr(font, 'size', size) or size)
    try:
        mask = font.getmask(ch)
        if mask.getbbox() is None:
            return False
        return bytes(mask) != _notdef_mask(path, actual_size)
    except Exception:
        return True


def pick_font_for_char(
    ch: str,
    *,
    text_font,
    text_path: str,
    numeric_font,
    numeric_path: str,
    symbol_font,
    symbol_path: str,
    size: int,
):
    """Chooses the font that can draw this character, because letters, digits, and symbols each have their own font file."""
    # Ellipsis dots use the symbol font. The letter font draws them too low.
    if ch in '.…·':
        if font_has_glyph(symbol_font, symbol_path, size, ch):
            return symbol_font
        if font_has_glyph(numeric_font, numeric_path, size, ch):
            return numeric_font
        return symbol_font
    # Danger-level roman numerals (I, V, X) use the digit font.
    if ch in 'IVXLCDM':
        if font_has_glyph(numeric_font, numeric_path, size, ch):
            return numeric_font
        if font_has_glyph(symbol_font, symbol_path, size, ch):
            return symbol_font
        return numeric_font
    if ch.isalpha() or ch.isspace():
        return text_font
    if ch.isdigit():
        if font_has_glyph(numeric_font, numeric_path, size, ch):
            return numeric_font
        return symbol_font
    if font_has_glyph(numeric_font, numeric_path, size, ch):
        return numeric_font
    if font_has_glyph(symbol_font, symbol_path, size, ch):
        return symbol_font
    return numeric_font


def iter_font_runs(
    text: str,
    *,
    text_font,
    text_path: str,
    numeric_font,
    numeric_path: str,
    symbol_font,
    symbol_path: str,
    size: int,
):
    """Yields (font, substring) runs for drawing in order, because the card painter draws one font at a time."""
    if not text:
        return
    current_font = pick_font_for_char(
        text[0],
        text_font=text_font,
        text_path=text_path,
        numeric_font=numeric_font,
        numeric_path=numeric_path,
        symbol_font=symbol_font,
        symbol_path=symbol_path,
        size=size,
    )
    buf = [text[0]]
    for ch in text[1:]:
        font = pick_font_for_char(
            ch,
            text_font=text_font,
            text_path=text_path,
            numeric_font=numeric_font,
            numeric_path=numeric_path,
            symbol_font=symbol_font,
            symbol_path=symbol_path,
            size=size,
        )
        if font is current_font:
            buf.append(ch)
            continue
        yield current_font, ''.join(buf)
        current_font = font
        buf = [ch]
    yield current_font, ''.join(buf)
