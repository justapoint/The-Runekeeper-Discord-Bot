# Computes how much xp the next level needs and whether that level is announced, because the xp curve and the question of whether a level-up is announced are shared by voice, chat, and the rank card.

from pathlib import Path

from utils.settings import LEVEL_BASE, LEVEL_MULTIPLIER, LEVEL_UP_NOTIFY_THRESHOLDS


def get_xp_required_for_next_level(level: int) -> int:
    """Returns how much xp the current level still needs, from LEVEL_BASE and LEVEL_MULTIPLIER, because chat, voice, and the rank card all need the same cost for the next level."""
    safe_level = max(1, level)
    return int(LEVEL_BASE * (LEVEL_MULTIPLIER ** (safe_level - 1)))


def get_xp_for_level(level: int) -> int:
    """Sums the xp required for every level before this one, because some displays want the xp spent to reach a level, separate from the xp still inside it."""
    if level <= 1:
        return 0
    total_xp = 0
    for lvl in range(1, level):
        total_xp += int(LEVEL_BASE * (LEVEL_MULTIPLIER ** (lvl - 1)))
    return total_xp


def should_announce_level_up(level: int) -> bool:
    """Returns True when this level lands on the announce step from LEVEL_UP_NOTIFY_THRESHOLDS, because announcing every level would flood the channel, so only some steps are posted."""
    safe_level = max(1, int(level))
    for upper_bound, interval in LEVEL_UP_NOTIFY_THRESHOLDS:
        if upper_bound is None or safe_level <= upper_bound:
            step = max(1, int(interval))
            return safe_level % step == 0
    return True


LEADERBOARD_BACKGROUND_PATH = Path('assets/rank_card_backgrounds/levels_podium.png')

CANVAS_WIDTH = 1024
CANVAS_HEIGHT = 1008

# Ink color on the parchment.
INK_COLOR = '#1B0601'

FONT_HEADER_SIZE = 38
FONT_CELL_SIZE = 30
FONT_RANK_SIZE = 29  # Digits are about 20% smaller than the old 36.
TEXT_STROKE_WIDTH = 0

# Column content bounds, the inner edges of the double grid lines.
# Rank: 194-245; XP: 254-446; GOLD: 458-651; POWER: 665-853
COL_CONTENT_BOUNDS = (
    (194, 245),
    (254, 446),
    (458, 651),
    (665, 853),
)

# Horizontal lines of the data rows, from the top of rank 1 to the bottom of rank 10.
DATA_ROW_LINES = (234, 297, 364, 428, 495, 563, 630, 697, 766, 834, 905)

# Top and bottom of the XP, GOLD, and POWER header band.
HEADER_BAND_TOP = 168
HEADER_BAND_BOTTOM = 213

HEADERS = ('', 'XP', 'GOLD', 'POWER')

# Text padding inside a cell.
CELL_PAD_X = 6


def _centers_from_bounds(bounds: tuple[tuple[int, int], ...]) -> tuple[int, ...]:
    """Returns the midpoint of each left and right bound, because leaderboard text is centered in each column of the podium image."""
    return tuple((left + right) // 2 for left, right in bounds)


def _centers_from_lines(lines: tuple[int, ...]) -> tuple[int, ...]:
    """Returns the midpoint of each pair of neighboring lines, because each podium row sits between two horizontal lines."""
    return tuple((lines[i] + lines[i + 1]) // 2 for i in range(len(lines) - 1))


COL_CENTERS = _centers_from_bounds(COL_CONTENT_BOUNDS)
ROW_CENTERS = _centers_from_lines(DATA_ROW_LINES)  # Indexes 0 through 9 are places 1 through 10.

# A little below the geometric center of the band, so the header sits right on the parchment.
HEADER_CENTER_Y = (HEADER_BAND_TOP + HEADER_BAND_BOTTOM) // 2 + 2

# Leaderboard fonts. letters.otf is words, digits.otf is numbers, symbols.ttf is the fallback.
# Put your own files in fonts/ under these names, or change the three paths.
FONT_PATH = 'fonts/letters.otf'
FONT_NUMERIC_PATH = 'fonts/digits.otf'
FONT_SYMBOL_PATH = 'fonts/symbols.ttf'
LEADERBOARD_FONT_PATH = FONT_PATH
LEADERBOARD_NUMERIC_FONT_PATH = FONT_NUMERIC_PATH
LEADERBOARD_SYMBOL_FONT_PATH = FONT_SYMBOL_PATH


def col_max_width(col_index: int) -> int:
    """Returns the pixel width inside that column after the cell padding, because a nickname has to be cut to the width of its column."""
    left, right = COL_CONTENT_BOUNDS[col_index]
    return max(8, right - left - CELL_PAD_X * 2)
