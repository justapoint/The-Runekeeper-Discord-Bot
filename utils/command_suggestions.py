# Parses the prefix and ranks command names by similarity, because a mistyped command should offer the nearest real command, including the other keyboard layout.

"""Hints for mistyped prefix commands: fuzzy match, prefix, and keyboard layout."""

from __future__ import annotations
import re
from copy import copy
from difflib import SequenceMatcher
import discord
from discord.ext import commands
from config import COMMAND_PREFIX
from utils.commands_registry import ALL_COMMANDS, can_use_command
from utils.keyboard_layout import en_to_ru, filter_layout_aliases, ru_to_en
_PREFIX_COMMAND_RE = re.compile(f'^{re.escape(COMMAND_PREFIX)}(\\s*)(\\S+)(.*)$', re.DOTALL)
MAX_SUGGESTIONS = 5
MIN_PREFIX_LEN = 2
# A weak match next to a clear one, such as ran beside rank, stays hidden.
_NEAR_BEST = 0.12

def parse_prefix_command(content: str) -> tuple[str, str, str] | None:
    """Returns spaces after the prefix, the name, and the arguments, or None."""
    if not content.startswith(COMMAND_PREFIX):
        return None
    rest = content[len(COMMAND_PREFIX):]
    if not rest.strip():
        return ('', '', '')
    match = _PREFIX_COMMAND_RE.match(content)
    if not match:
        return None
    return (match.group(1), match.group(2), match.group(3))

def _cutoff_for(length: int) -> float:
    if length <= 2:
        return 0.99
    if length == 3:
        return 0.68
    return 0.58

def _score(typed: str, candidate: str) -> float:
    """Similarity score. A prefix such as stat for stats ranks above a plain fuzzy match."""
    if not typed or not candidate:
        return 0.0
    if typed == candidate:
        return 1.0
    if len(typed) >= MIN_PREFIX_LEN and candidate.startswith(typed):
        return 0.9 + 0.1 * (len(typed) / len(candidate))
    if len(candidate) >= MIN_PREFIX_LEN and typed.startswith(candidate):
        return 0.82 + 0.08 * (len(candidate) / len(typed))
    return SequenceMatcher(None, typed, candidate).ratio()

def _input_variants(typed: str) -> list[str]:
    """The typed text plus the same keys read on the other keyboard layout."""
    lowered = typed.lower()
    variants = [lowered]
    for converted in (ru_to_en(lowered), en_to_ru(lowered)):
        if converted and converted not in variants:
            variants.append(converted)
    return variants

def build_command_name_map(bot: commands.Bot) -> dict[str, commands.Command]:
    """Maps every prefix-command name and alias to its Command."""
    mapping: dict[str, commands.Command] = {}
    for cmd in bot.commands:
        if cmd.hidden:
            continue
        for name in (cmd.name, *cmd.aliases):
            key = name.lower()
            mapping.setdefault(key, cmd)
    return mapping

def _may_suggest(member: discord.Member | discord.User, cmd: commands.Command) -> bool:
    if cmd.name in ALL_COMMANDS:
        return can_use_command(member, cmd.name)
    return True

def _human_names(cmd: commands.Command) -> list[str]:
    """The name and the aliases people type. Layout folds stay out of this list."""
    names: list[str] = []
    seen: set[str] = set()
    for raw in (cmd.name, *filter_layout_aliases(cmd.name, list(cmd.aliases))):
        text = (raw or '').strip()
        key = text.lower()
        if not text or key in seen:
            continue
        seen.add(key)
        names.append(text)
    return names

def _folds(text: str) -> list[str]:
    lowered = text.lower()
    found: list[str] = []
    for converted in (en_to_ru(lowered), ru_to_en(lowered)):
        key = (converted or '').lower()
        if key and key != lowered and key not in found:
            found.append(key)
    return found

def _prefix_score(typed: str, candidate: str) -> float | None:
    if typed == candidate:
        return 1.0
    if len(typed) >= MIN_PREFIX_LEN and candidate.startswith(typed):
        return 0.9 + 0.1 * (len(typed) / len(candidate))
    if len(candidate) >= MIN_PREFIX_LEN and typed.startswith(candidate):
        return 0.82 + 0.08 * (len(candidate) / len(typed))
    return None

def _match_score(typed: str, variants: list[str], human: str) -> tuple[float, bool]:
    """Fuzzy-matches the typed text against the name people see. A layout fold counts only as an exact match or a prefix."""
    target = human.lower()
    best = _score(typed, target)
    strong = _prefix_score(typed, target) is not None
    for variant in variants:
        direct = _prefix_score(variant, target)
        if direct is not None:
            best = max(best, direct)
            strong = True
        for folded in _folds(human):
            folded_score = _prefix_score(variant, folded)
            if folded_score is not None:
                best = max(best, folded_score)
                strong = True
    return best, strong

def _display_for_exact(cmd: commands.Command, variant: str) -> str:
    humans = _human_names(cmd)
    for human in humans:
        if human.lower() == variant or variant in _folds(human):
            return human
    return humans[0] if humans else cmd.name

def suggest_commands(bot: commands.Bot, typed_name: str, *, member: discord.Member | discord.User | None=None, limit: int=MAX_SUGGESTIONS) -> list[str]:
    """Similar command names, best first. Covers a short prefix such as ran for rank, a typo such as rang, and the other keyboard layout. The hint uses the name the person almost typed."""
    typed = (typed_name or '').strip()
    if not typed or limit <= 0:
        return []
    mapping = build_command_name_map(bot)
    if not mapping:
        return []
    variants = _input_variants(typed)
    for variant in variants:
        cmd = mapping.get(variant)
        if cmd is None:
            continue
        if member is not None and (not _may_suggest(member, cmd)):
            continue
        return [_display_for_exact(cmd, variant)]
    best_by_cmd: dict[int, tuple[float, str]] = {}
    cutoff = _cutoff_for(len(typed.lower()))
    seen_cmds: set[int] = set()
    for cmd in mapping.values():
        cmd_key = id(cmd)
        if cmd_key in seen_cmds:
            continue
        seen_cmds.add(cmd_key)
        if member is not None and (not _may_suggest(member, cmd)):
            continue
        for human in _human_names(cmd):
            ratio, strong = _match_score(typed.lower(), variants, human)
            if not strong and ratio < cutoff:
                continue
            prev = best_by_cmd.get(cmd_key)
            if prev is None or ratio > prev[0] + 1e-09:
                best_by_cmd[cmd_key] = (ratio, human)
            elif abs(ratio - prev[0]) <= 1e-09 and abs(len(human) - len(typed)) < abs(len(prev[1]) - len(typed)):
                best_by_cmd[cmd_key] = (ratio, human)
    if not best_by_cmd:
        return []
    ranked = sorted(best_by_cmd.values(), key=lambda item: (-item[0], len(item[1]), item[1].lower()))
    top = ranked[0][0]
    close = [name for score, name in ranked if top - score <= _NEAR_BEST]
    return close[:limit]

def build_corrected_content(original_content: str, suggested_name: str) -> str | None:
    parsed = parse_prefix_command(original_content)
    if parsed is None:
        return None
    spaces, _name, args = parsed
    if not _name and (not args.strip()):
        return f'{COMMAND_PREFIX}{suggested_name}'
    return f'{COMMAND_PREFIX}{spaces}{suggested_name}{args}'

async def invoke_corrected_command(bot: commands.Bot, original: discord.Message, suggested_name: str) -> bool:
    """Runs the command under the corrected name on a copy of the original message."""
    corrected = build_corrected_content(original.content, suggested_name)
    if corrected is None:
        return False
    msg = copy(original)
    msg.content = corrected
    ctx = await bot.get_context(msg)
    if ctx.command is None:
        return False
    await bot.invoke(ctx)
    return True
