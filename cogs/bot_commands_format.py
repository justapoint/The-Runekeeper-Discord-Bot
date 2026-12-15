# Turns the command registry into chunks of text the panel can send, because the short command panel has to fit Discord's message size, so the formatting is separate from the posting.

import discord
from utils.keyboard_layout import filter_layout_aliases
from utils.messages import BOT_COMMANDS_COMMAND_TEMPLATE

MESSAGE_MAX_LEN = 1800
ALLOWED_MENTIONS = discord.AllowedMentions(everyone=False, users=False, roles=False)

COMMUNICATION_COMMANDS = ('profile', 'leaderboard')
FUN_COMMANDS = ('ball', 'choose', 'roll', 'meme')
MINIGAME_COMMANDS = (
    'duel', 'status', 'loot', 'inventory', 'poker',
)
TAVERN_COMMANDS = ('help', 'appeal', 'suggestion', 'c')


def command_extra_notes() -> dict[str, str]:
    """Returns the extra notes, empty until a note is added, because some commands carry an extra line, and the formatter asks for that map in one place."""
    return {}


def format_example(example: str) -> str:
    """Joins the example lines with a dot separator, because examples are stored as several lines and shown as one italic line."""
    parts = [part.strip().replace('`', '') for part in example.split('\n') if part.strip()]
    return ' · '.join(f'*{part}*' for part in parts) if parts else ""


def format_command(command_name: str, cmd_info: dict, extra_notes: dict[str, str]) -> str:
    """Fills the template with the name, aliases, usage, description, and example, because each command in the panel uses the same template."""
    aliases = filter_layout_aliases(command_name, cmd_info.get('aliases', []))
    return BOT_COMMANDS_COMMAND_TEMPLATE.format(
        primary_name=f'!{command_name}',
        aliases=', '.join(f'`!{alias}`' for alias in aliases) if aliases else "",
        usage=cmd_info['usage'],
        description=cmd_info['description'],
        technical=cmd_info['detailed_description'],
        example=format_example(cmd_info.get('example', cmd_info['usage'])),
        extra_note=extra_notes.get(command_name, ''),
    )


def build_sections(categories, all_commands: dict, extra_notes: dict[str, str]) -> list[str]:
    """Returns a title plus one formatted block per public command in each category, because the panel is grouped by category, and staff-only commands stay out of this public text."""
    sections = []
    for title, command_names in categories:
        sections.append(title)
        for command_name in command_names:
            cmd_info = all_commands.get(command_name)
            if cmd_info and not cmd_info.get('moderator_only', False) and not cmd_info.get('owner_only', False):
                sections.append(format_command(command_name, cmd_info, extra_notes))
    return sections


def flush_oversized(messages: list[str], text: str) -> str:
    """Splits an oversized block on blank lines and returns the leftover tail, because a category can be longer than one Discord message."""
    if len(text) <= MESSAGE_MAX_LEN:
        return text
    current = ''
    for part in text.split('\n\n'):
        candidate = part if not current else f'{current}\n\n{part}'
        if len(candidate) <= MESSAGE_MAX_LEN:
            current = candidate
        else:
            if current:
                messages.append(current)
            current = _split_part(messages, part)
    return current


def _split_part(messages: list[str], part: str) -> str:
    """Breaks that part into message-sized pieces and returns the leftover tail, because one paragraph can still be longer than a message after the blank-line split."""
    if len(part) <= MESSAGE_MAX_LEN:
        return part
    current = ''
    for line in part.split('\n'):
        candidate = line if not current else f'{current}\n{line}'
        if len(candidate) <= MESSAGE_MAX_LEN:
            current = candidate
        else:
            if current:
                messages.append(current)
            while len(line) > MESSAGE_MAX_LEN:
                messages.append(line[:MESSAGE_MAX_LEN])
                line = line[MESSAGE_MAX_LEN:]
            current = line
    return current


def chunk_sections(sections: list[str]) -> list[str]:
    """Packs the sections into strings that each fit in one message, because discord rejects a message past the length limit, so the panel is sent in pieces."""
    messages, current = [], ''
    for section in sections:
        candidate = section if not current else f'{current}\n\n{section}'
        if len(candidate) <= MESSAGE_MAX_LEN:
            current = candidate
        else:
            if current:
                messages.append(current)
                current = ''
            current = flush_oversized(messages, section)
    if current:
        messages.append(current)
    return messages
