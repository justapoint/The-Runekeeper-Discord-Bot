# Tracks open challenges, acceptance, and the stake, because two members have to agree and stake before any dice are rolled, and that waiting state is its own job.

from __future__ import annotations

import time

import aiomysql
import discord
from ids import ROLE_INTERESTS_DUELIST_ID
from utils.danger_level import merge_danger_duel_bonuses
from utils.database import db
from utils.economy_gates import has_duelist_role
from utils.items import duel_win_chances, resolve_duel_inventories
from utils.random_utils import sample
from utils.settings import (
    DUEL_BOSS_MAX_CHANCE,
    DUEL_COOLDOWN,
    DUEL_SELECT_MAX,
)

from .duel import DUEL_NAME_MAX_LEN


class DuelMatchMixin:
    @staticmethod
    async def _duel_bonuses_with_danger(
        challenger_counts: dict[str, int],
        opponent_counts: dict[str, int],
        challenger_id: int | None = None,
        opponent_id: int | None = None,
        challenger_danger: int | None = None,
        opponent_danger: int | None = None,
    ):
        """Returns the challenger and opponent bonuses with danger folded in, because item bonuses and danger level both change the odds."""
        c_b, o_b = resolve_duel_inventories(challenger_counts, opponent_counts)
        if challenger_danger is None and challenger_id is not None:
            try:
                challenger_danger = await db.get_danger_level(challenger_id)
            except Exception:
                challenger_danger = 1
        if opponent_danger is None and opponent_id is not None:
            try:
                opponent_danger = await db.get_danger_level(opponent_id)
            except Exception:
                opponent_danger = 1
        return (
            merge_danger_duel_bonuses(c_b, challenger_danger or 1),
            merge_danger_duel_bonuses(o_b, opponent_danger or 1),
        )

    def _check_duel_cooldown(self, user_id: int) -> float | None:
        """Returns the seconds still left, or None when the member may duel, because a new duel waits until the last one has cooled down."""
        remaining = self._duel_cooldowns.get(user_id, 0.0) - time.monotonic()
        return remaining if remaining > 0 else None

    def _start_duel_cooldown(self, user_id: int) -> None:
        """Stores the cooldown end time for that user, because finishing the setup of a duel starts the wait before the next one."""
        self._duel_cooldowns[user_id] = time.monotonic() + DUEL_COOLDOWN

    @staticmethod
    def _duel_short_name(name: str) -> str:
        """Returns the name cut to the duel name limit, because opponent names have to fit a select menu."""
        cleaned = (name or '').strip() or ""
        return cleaned[:DUEL_NAME_MAX_LEN] if len(cleaned) > DUEL_NAME_MAX_LEN else cleaned

    @staticmethod
    def _style_duel_name(name: str) -> str:
        """Returns the name in bold, because names in the duel text are emphasized."""
        return f'**{name}**'

    @staticmethod
    def _member_has_duelist_role(member: discord.abc.User) -> bool:
        """Returns whether this member has the duelist role, because only duelists may start a duel."""
        return has_duelist_role(member)

    def _duelist_candidates(self, guild: discord.Guild, challenger_id: int) -> list[discord.Member]:
        """Returns those members, leaving out the challenger and bots, because the opponent list is other duelists on this server."""
        role = guild.get_role(ROLE_INTERESTS_DUELIST_ID)
        if role is None:
            return []
        return [member for member in role.members if member.id != challenger_id and not member.bot]

    async def _score_duel_candidates(
        self,
        challenger_counts: dict[str, int],
        candidates: list[discord.Member],
        *,
        challenger_id: int,
        challenger_danger: int,
    ) -> list[tuple[discord.Member, int]]:
        """Returns each candidate paired with that chance, because the menu shows each opponent with the challenger's chance to win."""
        scored: list[tuple[discord.Member, int]] = []
        for member in candidates:
            try:
                opponent_counts = await db.get_user_item_counts(member.id)
            except Exception:
                opponent_counts = {}
            c_bonuses, o_bonuses = await self._duel_bonuses_with_danger(
                challenger_counts,
                opponent_counts,
                challenger_id=challenger_id,
                opponent_id=member.id,
                challenger_danger=challenger_danger,
            )
            chance_c, _chance_o = duel_win_chances(c_bonuses, o_bonuses)
            scored.append((member, chance_c))
        return scored

    async def _build_duel_select_options(
        self,
        guild: discord.Guild,
        challenger: discord.abc.User,
    ) -> list[discord.SelectOption]:
        """Returns select options with a short name and the win chance, because the challenger picks an opponent from a menu."""
        try:
            challenger_counts = await db.get_user_item_counts(challenger.id)
        except aiomysql.Error:
            challenger_counts = {}
        try:
            challenger_danger = await db.get_danger_level(challenger.id)
        except aiomysql.Error:
            challenger_danger = 1
        candidates = self._duelist_candidates(guild, challenger.id)
        if len(candidates) > DUEL_SELECT_MAX:
            candidates = sample(candidates, DUEL_SELECT_MAX)
        scored = await self._score_duel_candidates(
            challenger_counts,
            candidates,
            challenger_id=challenger.id,
            challenger_danger=challenger_danger,
        )
        options: list[discord.SelectOption] = []
        used_labels: set[str] = set()
        for member, chance in scored:
            base = (member.display_name or str(member))[:90]
            label = f'{base} · {chance}%'
            if label in used_labels:
                label = f'{base} · {chance}% · {member.id}'[:100]
            used_labels.add(label)
            options.append(discord.SelectOption(
                label=label,
                value=str(member.id),
            ))
        return options

    async def _member_is_boss_opponent(
        self,
        challenger_counts: dict[str, int],
        member: discord.Member,
        *,
        challenger_id: int,
        challenger_danger: int,
    ) -> bool:
        """Returns True when the challenger's win chance is at or below the boss line, because a fight the challenger is very unlikely to win is called a boss."""
        try:
            opponent_counts = await db.get_user_item_counts(member.id)
        except Exception:
            opponent_counts = {}
        c_b, o_b = await self._duel_bonuses_with_danger(
            challenger_counts,
            opponent_counts,
            challenger_id=challenger_id,
            opponent_id=member.id,
            challenger_danger=challenger_danger,
        )
        chance_c, _ = duel_win_chances(c_b, o_b)
        return chance_c <= DUEL_BOSS_MAX_CHANCE

