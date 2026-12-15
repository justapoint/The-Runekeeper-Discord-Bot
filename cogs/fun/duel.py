# This is the duel command mixin. Matching, resolving, and paying out live in the files beside it, because a duel is several steps, and the command file only wires them.

from __future__ import annotations

from dataclasses import dataclass

import discord
from discord.ext import commands
from utils.items import duel_win_chances
from utils.keyboard_layout import command_aliases
from utils.messages import (
    DUEL_ERROR_GUILD_ONLY, DUEL_ERROR_NO_ROLE, DUEL_ERROR_TAVERN_NO_OPPONENT,
    ERROR_COMMAND_ON_COOLDOWN,
)
from utils.settings import COMMAND_USAGE_HINT_DELAY, DUEL_RESULT_DELETE_AFTER
from utils.temp_messages import send_deleting_message, send_temp_message

from .views import DuelVictimView

DUEL_NAME_MAX_LEN = 16
DUEL_NPC_ID = -1


@dataclass(frozen=True)
class DuelOpponent:
    id: int
    display_name: str
    is_npc: bool = False
    is_boss: bool = False
    member: discord.Member | None = None

    @classmethod
    def from_member(cls, member: discord.Member, *, is_boss: bool = False) -> 'DuelOpponent':
        """Builds an opponent record from that member, because a duel opponent is usually a member of the server."""
        return cls(
            id=member.id,
            display_name=member.display_name or str(member),
            is_npc=False,
            is_boss=is_boss,
            member=member,
        )

    @classmethod
    def make_npc(cls, name: str, *, is_boss: bool = False) -> 'DuelOpponent':
        """Builds an NPC opponent with that display name, because some opponents are names without a Discord account."""
        return cls(
            id=DUEL_NPC_ID,
            display_name=name,
            is_npc=True,
            is_boss=is_boss,
            member=None,
        )


class DuelCommandsMixin:
    @commands.command(name='duel', aliases=command_aliases('duel', 'd', 'due', 'дуэль', exclude='duel'))
    async def duel_command(self, ctx: commands.Context):
        """Runs a duel for the author, because members start a duel with the prefix command."""
        await self._run_duel(ctx, ctx.author)

    async def _duel_slash(self, interaction: discord.Interaction):
        """Runs a duel for the slash user, because duels are also a slash command."""
        await self._run_duel(interaction, interaction.user)


class DuelOrchestrateMixin:
    async def _run_duel(
        self, target, challenger: discord.abc.User, *,
        skip_cooldown: bool = False,
        forced_opponent: discord.Member | None = None,
    ) -> bool:
        """Checks the server, the duelist role, and the cooldown, then offers opponents or starts the fight, because prefix, slash, and a rematch all open a duel through one path."""
        guild = getattr(target, 'guild', None)
        if guild is None:
            self._reset_cooldown(target)
            await send_temp_message(
                target, DUEL_ERROR_GUILD_ONLY, delay=COMMAND_USAGE_HINT_DELAY,
            )
            return False
        if not isinstance(challenger, discord.Member):
            cached = guild.get_member(challenger.id)
            if cached is not None:
                challenger = cached
        if not self._member_has_duelist_role(challenger):
            self._reset_cooldown(target)
            await send_temp_message(target, DUEL_ERROR_NO_ROLE, delay=COMMAND_USAGE_HINT_DELAY)
            return False
        if not skip_cooldown:
            remaining = self._check_duel_cooldown(challenger.id)
            if remaining is not None:
                self._reset_cooldown(target)
                await send_temp_message(
                    target, ERROR_COMMAND_ON_COOLDOWN.format(seconds=remaining),
                )
                return False
        if forced_opponent is None:
            options = await self._build_duel_select_options(guild, challenger)
            if not options:
                self._reset_cooldown(target)
                await send_temp_message(
                    target, DUEL_ERROR_TAVERN_NO_OPPONENT, delay=COMMAND_USAGE_HINT_DELAY,
                )
                return False
            self._start_duel_cooldown(challenger.id)
            view = DuelVictimView(self, challenger.id, options)
            await send_deleting_message(
                target,
                "",
                view=view,
                delay=DUEL_RESULT_DELETE_AFTER,
                reply=True,
            )
            return True
        opponent = DuelOpponent.from_member(forced_opponent)
        self._start_duel_cooldown(challenger.id)
        raw_c, raw_o, final_c, final_o, c_bonuses, o_bonuses = await self._resolve_duel_rolls(
            challenger.id, opponent,
        )
        chance_c, chance_o = duel_win_chances(c_bonuses, o_bonuses)
        result_text = self._build_duel_score_line(
            challenger, opponent, raw_c, raw_o, final_c, final_o, chance_c, chance_o,
            opponent_bonuses=o_bonuses,
        )
        return await self._settle_duel(
            target, challenger, opponent, raw_c=raw_c, raw_o=raw_o, final_c=final_c,
            final_o=final_o, c_bonuses=c_bonuses, o_bonuses=o_bonuses,
            chance_c=chance_c, chance_o=chance_o, result_text=result_text,
        )


from .duel_match import DuelMatchMixin
from .duel_resolve import DuelResolveMixin
from .duel_settle import DuelSettleMixin


class DuelMixin(
    DuelOrchestrateMixin,
    DuelSettleMixin,
    DuelCommandsMixin,
    DuelMatchMixin,
    DuelResolveMixin,
):
    """Duel commands, matchmaking, rolls, payouts and settlement."""
