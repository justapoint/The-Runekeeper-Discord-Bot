# Maps level 25 to its role and holds the title words. Copy a line to add level 50, because a chat level has to grant a role and a title, and those gates are edited without touching the xp formula.

# What to do: replace every "" with your own sentence.
# Why it is empty: this copy ships without the author's wording, so you write yours.
# Why the bot still runs: a blank sentence is skipped, so that reply stays quiet.
# A list of "" is random variants. Copy a line to add one. Delete a line to remove one.
# Keep {curly} names exactly. The bot fills them. A renamed placeholder comes out blank.

import discord
from ids import (
    ROLE_COMM_LEVEL_25_ID,
    ROLE_COMM_LEVEL_50_ID,
    ROLE_COMM_LEVEL_75_ID,
    ROLE_COMM_LEVEL_100_ID,
)


# One level role. Copy a line to grant another role at a higher level.
# The ids for 50, 75, and 100 already exist in ids_roles.py. Paste one in here when you want it.
COMMUNICATION_LEVEL_ROLE_THRESHOLDS = [
    (25, ROLE_COMM_LEVEL_25_ID),
]


def get_target_communication_role_id(level: int):
    """Returns the role id for the highest threshold at or below this level, because a member should hold the level role for the highest threshold they have reached."""
    target_role_id = None
    for min_level, role_id in COMMUNICATION_LEVEL_ROLE_THRESHOLDS:
        if role_id and level >= min_level:
            target_role_id = role_id
    return target_role_id


async def sync_communication_level_role(member: discord.Member, level: int):
    """Removes the other level roles and adds the role for this level, because after a level change the member's level role has to match the new level."""
    managed_role_ids = {role_id for _, role_id in COMMUNICATION_LEVEL_ROLE_THRESHOLDS if role_id}
    if not managed_role_ids:
        return

    target_role_id = get_target_communication_role_id(level)
    member_level_roles = [role for role in member.roles if role.id in managed_role_ids]
    roles_to_remove = [role for role in member_level_roles if role.id != target_role_id]
    member_role_ids = {role.id for role in member.roles}

    role_to_add = None
    if target_role_id and target_role_id not in member_role_ids:
        role_to_add = member.guild.get_role(target_role_id)

    if roles_to_remove:
        await member.remove_roles(
            *roles_to_remove,
            reason="",  # Audit-log note for this role change. Write it in the quotes. A blank note is allowed.
        )
    if role_to_add:
        await member.add_roles(
            role_to_add,
            reason="",  # Audit-log note for this role change. Write it in the quotes. A blank note is allowed.
        )


# One-word titles for chat level bands.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# The number is the first level that uses that title. 1 covers levels 1 to 4, then 5, 10, and so on. The title is shown on the rank card.
COMMUNICATION_LEVEL_TITLE_PRESETS = [
    (1, ""),
    (5, ""),
    (10, ""),
    (15, ""),
    (20, ""),
    (30, ""),
    (40, ""),
    (50, ""),
    (65, ""),
    (80, ""),
    (100, ""),
]


def get_communication_level_title(level: int) -> str:
    """Returns the title from the highest preset at or below this level, because the rank card shows a title word for the chat level."""
    title = COMMUNICATION_LEVEL_TITLE_PRESETS[0][1]
    for min_level, preset_title in COMMUNICATION_LEVEL_TITLE_PRESETS:
        if level >= min_level:
            title = preset_title
        else:
            break
    return title
