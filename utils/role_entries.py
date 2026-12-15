# Lists the two buttons on the role panel and the tool roles removed with the guild role, because role buttons need labels and emojis next to the role ids, and those labels are edited more often than the ids.

# Role button tables. The lists below are what members click.
# ids_roles.py holds the Discord ids. This file holds the label and the emoji.

import time

from ids import (
    ROLE_1_PYTHON_ID,
    ROLE_INTERESTS_DUELIST_ID,
    GUILD_ROLE_PROGRAMMING_ID,
)
from utils.settings import ROLE_BUTTON_COOLDOWN

_cooldowns: dict[int, float] = {}


def check_role_button_cooldown(user_id: int) -> float | None:
    """Returns the seconds still left on an early click, stores an allowed click and returns None, and uses ROLE_BUTTON_COOLDOWN from utils/settings.py, because two fast clicks on a role button would race."""
    now = time.monotonic()
    until = _cooldowns.get(user_id, 0.0)
    if now < until:
        return until - now
    _cooldowns[user_id] = now + ROLE_BUTTON_COOLDOWN
    return None


# One working set of role buttons. Each tuple is (label, role id, emoji).
# Copy a tuple to add another button on the same panel.
# A blank label with an emoji still shows. A blank label and no emoji hides the button.
# Role id 0 still shows the button. The click says the role is not set. The panel itself still posts.
ROLE_CHANNEL_1_ENTRIES = [
    ('Python', ROLE_1_PYTHON_ID, '🐍'),
    ('Duelist', ROLE_INTERESTS_DUELIST_ID, '⚔️'),
]


def _role_ids_from_entries(entries):
    """Returns the role ids stored in those entries, because guild cleanup needs the role ids from a button list."""
    return [role_id for _, role_id, *_ in entries if role_id]


# Tool roles removed together with a guild role.
# Leaving the programming guild also takes off the language buttons, so the member does not keep the tools without the guild.
# Writing has no tool buttons, so its list is empty.
# Leaving the one guild role also takes off the tool buttons from ROLE_CHANNEL_1_ENTRIES.
# Copy a line when you add another guild and want its tool roles to leave with it.
GUILD_SECONDARY_ROLE_IDS = {
    GUILD_ROLE_PROGRAMMING_ID: [
        role_id for role_id in _role_ids_from_entries(ROLE_CHANNEL_1_ENTRIES)
        if role_id != ROLE_INTERESTS_DUELIST_ID
    ],
}
