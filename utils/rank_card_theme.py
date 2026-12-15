# Returns the colors and the one background used for every level, because colors and the background file change by level, and the drawing code should ask for a theme instead of choosing files.

from pathlib import Path
from typing import Optional

# ============================================================================
# RANK CARD SIZES AND POSITIONS
# ============================================================================

# Size of the whole image.
CANVAS_WIDTH = 900
CANVAS_HEIGHT = 300

# Avatar on the left.
AVATAR_SIZE = 170
AVATAR_X = 40
AVATAR_Y = 40

# Font sizes.
FONT_NAME_SIZE = 70
FONT_SMALL_SIZE = 40
# Digits are a bit smaller than letters, about 80%.
FONT_NUMERIC_SIZE = 32
# letters.otf draws words. digits.otf draws numbers. symbols.ttf is the fallback.
# Put your own files in fonts/ under these names, or change the three paths.
FONT_PATH = 'fonts/letters.otf'
FONT_NUMERIC_PATH = 'fonts/digits.otf'
FONT_SYMBOL_PATH = 'fonts/symbols.ttf'
RANK_CARD_FONT_PATH = FONT_PATH
RANK_CARD_NUMERIC_FONT_PATH = FONT_NUMERIC_PATH
RANK_CARD_SYMBOL_FONT_PATH = FONT_SYMBOL_PATH

# Name and title, above the divider.
NAME_X = 280
NAME_Y = 70

# Tier title on the right, above the divider, aligned with the top of the name.
TITLE_TEXT_X = 850
TITLE_TEXT_Y = 70
NAME_TITLE_GAP = 24

# Divider under the name.
SEPARATOR_LINE_X = 260
SEPARATOR_LINE_Y = 125
SEPARATOR_LINE_WIDTH = 590
SEPARATOR_LINE_HEIGHT = 3

# One vertical gap in pixels, from the name down to the line and on to the place line, and from the xp text down to the bar.
SEPARATOR_TEXT_GAP = 24

# Place and level text under the line. The Y position is measured from the ink.
RANK_TEXT_X = 280

# Progress bar along the bottom.
PROGRESS_BAR_X = 35
PROGRESS_BAR_Y = 240
PROGRESS_BAR_WIDTH = 830
PROGRESS_BAR_HEIGHT = 30
PROGRESS_BAR_RADIUS = 20

# Xp text on the right, above the bar.
COMM_XP_TEXT_X = 850

# Shadow offset. A black copy sits under the main text.
TEXT_SHADOW_OFFSET_X = 2
TEXT_SHADOW_OFFSET_Y = 2


# Colors for the rank card, chosen by chat level.

BASE_RANK_CARD_THEME = {
    "background_color": "#1A1A1A",
    "text_color": "#FFFFFF",
    "dark_circle_color": "#2A2A2A",
    "progress_bar_background": "#555555",
    "progress_bar_fill_communication": "#CFCFCF",
    "separator_line_color": "#CFCFCF",
}

# Theme presets by chat level, from min_level to colors.
# Levels 1 to 4 use grey and white. Each later preset starts one threshold higher than the old set.
# The old 5 starts at 10, and the old 80 starts at 100.
COMMUNICATION_LEVEL_THEME_PRESETS = [
    (1, {
        "background_color": "#1A1A1A",
        "text_color": "#FFFFFF",
        "dark_circle_color": "#2A2A2A",
        "progress_bar_background": "#555555",
        "progress_bar_fill_communication": "#CFCFCF",
        "separator_line_color": "#CFCFCF",
    }),
    (5, {
        "background_color": "#1A1A1A",
        "text_color": "#FFFFFF",
        "dark_circle_color": "#2A2A2A",
        "progress_bar_background": "#555555",
        "progress_bar_fill_communication": "#CFCFCF",
        "separator_line_color": "#CFCFCF",
    }),
    (10, {
        "background_color": "#1E1A14",
        "text_color": "#FFF7E6",
        "dark_circle_color": "#2D2418",
        "progress_bar_background": "#5E5142",
        "progress_bar_fill_communication": "#C78F3B",
        "separator_line_color": "#C78F3B",
    }),
    (15, {
        "background_color": "#14232B",
        "text_color": "#EAF8FF",
        "dark_circle_color": "#1E313A",
        "progress_bar_background": "#4A6772",
        "progress_bar_fill_communication": "#58CFE6",
        "separator_line_color": "#58CFE6",
    }),
    (20, {
        "background_color": "#23140F",
        "text_color": "#FFEBDD",
        "dark_circle_color": "#341E16",
        "progress_bar_background": "#6A4A40",
        "progress_bar_fill_communication": "#D97B4A",
        "separator_line_color": "#D97B4A",
    }),
    (30, {
        "background_color": "#1F1630",
        "text_color": "#F3EBFF",
        "dark_circle_color": "#2B2140",
        "progress_bar_background": "#5A4D73",
        "progress_bar_fill_communication": "#A88CFF",
        "separator_line_color": "#A88CFF",
    }),
    (40, {
        "background_color": "#122630",
        "text_color": "#E8F9FF",
        "dark_circle_color": "#1C3945",
        "progress_bar_background": "#4F6A75",
        "progress_bar_fill_communication": "#5EC8E5",
        "separator_line_color": "#5EC8E5",
    }),
    (50, {
        "background_color": "#2E1A1A",
        "text_color": "#FFECEC",
        "dark_circle_color": "#3E2424",
        "progress_bar_background": "#7D5959",
        "progress_bar_fill_communication": "#FF8A8A",
        "separator_line_color": "#FF8A8A",
    }),
    (65, {
        "background_color": "#15242E",
        "text_color": "#EAF8FF",
        "dark_circle_color": "#203540",
        "progress_bar_background": "#4E6574",
        "progress_bar_fill_communication": "#6BB5E0",
        "separator_line_color": "#6BB5E0",
    }),
    (80, {
        "background_color": "#1A1530",
        "text_color": "#F0EAFF",
        "dark_circle_color": "#262043",
        "progress_bar_background": "#5B537A",
        "progress_bar_fill_communication": "#8F79E9",
        "separator_line_color": "#8F79E9",
    }),
    (100, {
        "background_color": "#2E1420",
        "text_color": "#FFF0F6",
        "dark_circle_color": "#3D1D2B",
        "progress_bar_background": "#7A4F61",
        "progress_bar_fill_communication": "#D36C9A",
        "separator_line_color": "#D36C9A",
    }),
]


def get_rank_card_theme(communication_level: int):
    """Returns the base theme updated by every preset at or below this level, because the card colors change as the chat level rises."""
    theme = dict(BASE_RANK_CARD_THEME)
    for min_level, preset in COMMUNICATION_LEVEL_THEME_PRESETS:
        if communication_level >= min_level:
            theme.update(preset)
    return theme


# Folder of rank-card background images.
RANK_CARD_BACKGROUNDS_DIR = Path('assets/rank_card_backgrounds')

# Chat-level bands, and the one background file for each band.
# The bands follow the role tiers: 1 to 4, then 5, 10, 15, 20, 30, 40, 50, 65, 80, and 100.
# One background for every level. Copy this dict, set min_level, and the higher band replaces it from that level up.
# max_level None means "this picture stays for every level above min_level until a later preset".
COMMUNICATION_LEVEL_BACKGROUND_PRESETS = [
    {
        'min_level': 1,
        'max_level': None,
        'filename': 'comm_level_1_4.png',
    },
]


def get_rank_card_background_filename(level: int) -> Optional[str]:
    """Returns the filename whose level band contains this level, because the card looks up one background file for the member's level."""
    for preset in COMMUNICATION_LEVEL_BACKGROUND_PRESETS:
        min_level = preset['min_level']
        max_level = preset['max_level']
        if level < min_level:
            continue
        if max_level is None or level <= max_level:
            return preset.get('filename')
    return None


def get_rank_card_background_path(level: int) -> Optional[Path]:
    """Returns the background path for this level, or None when no file is set, because the painter needs a path, and a level with no file should skip the image."""
    background_filename = get_rank_card_background_filename(level)
    if not background_filename:
        return None
    return RANK_CARD_BACKGROUNDS_DIR / background_filename
