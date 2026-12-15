# Turns each role name from .env into an integer. 0 means that button or level gate does nothing, because role numbers differ on every server, so they belong in .env and only one file should read them.

import os


def _env_int(name: str, default: int) -> int:
    # Same rule as ids_channels.py. Empty .env value becomes 0. The button still appears, and the click says the role is not set.
    # A missing role must not grant a random role or crash the click.
    """Returns that integer, or the default when the value is empty or not a number, because role ids come from .env as text, and a blank value means that role gate stays off."""
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError:
        return default


# Role ids. Put the number in .env under the same name.
# How to copy an id: Developer Mode, right click the role, Copy Role ID.
# The button label and emoji live in utils/role_entries.py. This file is only the Discord id.
# To add a role button: add a name here, import it in ids.py, add the key to .env, then add one tuple in role_entries.py.

# Moderator role. Commands marked moderator_only check this role. 0 means nobody passes that check.
MODERATOR_ROLE_ID = _env_int("MODERATOR_ROLE_ID", 0)

# One sample button role. Copy the line to add another button role.
ROLE_1_PYTHON_ID = _env_int("ROLE_1_PYTHON_ID", 0)

# Required for !duel. The button that grants it sits on the one role panel.
ROLE_INTERESTS_DUELIST_ID = _env_int("ROLE_INTERESTS_DUELIST_ID", 0)

# One guild role. Copy the line when you add another guild button.
GUILD_ROLE_PROGRAMMING_ID = _env_int("GUILD_ROLE_PROGRAMMING_ID", 0)

# Chat level roles. The bot gives the highest one the member has reached and removes the lower ones.
# 25, 50, 75, and 100 are the level gates. The title words for those bands live in communication_levels.py.
# 0 means that gate gives no role.
ROLE_COMM_LEVEL_25_ID = _env_int("ROLE_COMM_LEVEL_25_ID", 0)
ROLE_COMM_LEVEL_50_ID = _env_int("ROLE_COMM_LEVEL_50_ID", 0)
ROLE_COMM_LEVEL_75_ID = _env_int("ROLE_COMM_LEVEL_75_ID", 0)
ROLE_COMM_LEVEL_100_ID = _env_int("ROLE_COMM_LEVEL_100_ID", 0)
