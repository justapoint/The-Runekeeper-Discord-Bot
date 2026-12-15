# Implements !ball, !choose, and !roll, because ball, choose, and roll share one cog but are different commands, so their code stays together and out of duels.

from __future__ import annotations

import discord
from discord.ext import commands

from ids import CHANNEL_TEXT_ID
from utils.database import db
from utils.keyboard_layout import command_aliases, folded_variants
from utils.messages import (
    BALL_ANSWER_NO_VARIANTS,
    BALL_ANSWER_YES_VARIANTS,
    BALL_ERROR_NO_QUESTION,
    CHOOSE_ERROR_EMPTY,
    CHOOSE_ERROR_SINGLE,
    CHOOSE_RESULT_VARIANTS,
    FUN_MAIN_CHAT_FORBIDDEN,
    ROLL_CRIT_FAIL_VARIANTS,
    ROLL_CRIT_SUCCESS_VARIANTS,
    ROLL_ERROR_INVALID_DICE,
    ROLL_ERROR_NO_DICE,
    ROLL_RESULT,
)
from utils.profile_settings import (
    APPEAL_GENDER_UNKNOWN,
    USER_SETTING_APPEAL_GENDER,
    normalize_appeal_gender,
)
from utils.random_utils import choice, randint
from utils.settings import COMMAND_COOLDOWN, COMMAND_USAGE_HINT_DELAY, FUN_RESULT_DELETE_AFTER
from utils.temp_messages import send_deleting_message, send_temp_message

from .casual_meme import MemeMixin


class CasualCommonMixin:
    @staticmethod
    def _reset_cooldown(target):
        """Clears the cooldown when the target is a prefix context, because a rejected fun command should not burn the member's cooldown."""
        if isinstance(target, commands.Context) and target.command is not None:
            target.command.reset_cooldown(target)

    @staticmethod
    def _is_main_text_channel(target) -> bool:
        """Returns True when the target channel is the main text channel, because fun commands are kept out of the main chat."""
        if not CHANNEL_TEXT_ID:
            return False
        channel = getattr(target, 'channel', None)
        channel_id = getattr(channel, 'id', None)
        return channel_id is not None and int(channel_id) == int(CHANNEL_TEXT_ID)

    async def _reject_if_main_chat(self, target) -> bool:
        """Sends that refusal and returns True when the command should stop, because a fun command in the main chat gets a short refusal and no result."""
        if not self._is_main_text_channel(target):
            return False
        self._reset_cooldown(target)
        await send_temp_message(target, FUN_MAIN_CHAT_FORBIDDEN)
        return True

    async def _get_appeal_gender(self, user_id: int) -> str:
        """Returns that gender, or unknown when nothing is stored, because ball and choose answers use the member's saved form of address."""
        appeal_gender = await db.get_user_setting(
            user_id,
            USER_SETTING_APPEAL_GENDER,
            default=APPEAL_GENDER_UNKNOWN,
        )
        return normalize_appeal_gender(appeal_gender)


class BallMixin:
    async def _build_ball_answer(self, user: discord.abc.User) -> str:
        """Picks one of those sentences, because the magic ball answers yes or no in the member's form of address."""
        appeal_gender = await self._get_appeal_gender(user.id)
        is_yes = choice((True, False))
        if is_yes:
            variants = BALL_ANSWER_YES_VARIANTS.get(
                appeal_gender,
                BALL_ANSWER_YES_VARIANTS[APPEAL_GENDER_UNKNOWN],
            )
        else:
            variants = BALL_ANSWER_NO_VARIANTS.get(
                appeal_gender,
                BALL_ANSWER_NO_VARIANTS[APPEAL_GENDER_UNKNOWN],
            )
        return choice(variants).format(user=user.name)

    async def _execute_ball(self, target, user: discord.abc.User):
        """Sends the answer and deletes it after the fun delay, because prefix and slash share the same ball reply."""
        if await self._reject_if_main_chat(target):
            return
        answer = await self._build_ball_answer(user)
        await send_deleting_message(
            target,
            f'🎱 {answer}',
            delay=FUN_RESULT_DELETE_AFTER,
            reply=True,
        )

    @commands.command(name='ball', aliases=command_aliases('ball', 'b', 'bl8', 'шар', exclude='ball'))
    @commands.cooldown(1, COMMAND_COOLDOWN, commands.BucketType.user)
    async def ball_command(self, ctx, *, question: str = None):
        """Refuses an empty question and otherwise answers in the channel, because members ask the ball with a prefix question."""
        if await self._reject_if_main_chat(ctx):
            return
        if not question:
            self._reset_cooldown(ctx)
            await send_temp_message(
                ctx,
                BALL_ERROR_NO_QUESTION,
                delay=COMMAND_USAGE_HINT_DELAY,
            )
            return
        await self._execute_ball(ctx, ctx.author)

    async def _ball_slash(self, interaction: discord.Interaction, вопрос: str):
        """Refuses an empty question and otherwise answers the slash user, because the ball is also a slash command."""
        if await self._reject_if_main_chat(interaction):
            return
        if not (вопрос or '').strip():
            await send_temp_message(
                interaction,
                BALL_ERROR_NO_QUESTION,
                delay=COMMAND_USAGE_HINT_DELAY,
            )
            return
        await self._execute_ball(interaction, interaction.user)


class ChooseMixin:
    @staticmethod
    def _parse_unique_choices(options: str) -> list[str]:
        """Returns the unique options in order, because a choose list is comma-separated, and repeats should not be drawn twice."""
        unique_choices = []
        seen = set()
        for option in options.split(','):
            cleaned = option.strip()
            if not cleaned:
                continue
            key = cleaned.casefold()
            if key in seen:
                continue
            seen.add(key)
            unique_choices.append(cleaned)
        return unique_choices

    async def _build_choose_answer(self, user: discord.abc.User, chosen: str) -> str:
        """Returns that sentence, because the chosen option is announced in the member's form of address."""
        appeal_gender = await self._get_appeal_gender(user.id)
        variants = CHOOSE_RESULT_VARIANTS.get(
            appeal_gender,
            CHOOSE_RESULT_VARIANTS[APPEAL_GENDER_UNKNOWN],
        )
        return choice(variants).format(user=user.name, choice=chosen)

    async def _execute_choose(self, target, user: discord.abc.User, options: str):
        """Refuses an empty list or a single option, otherwise picks one and sends it, because prefix and slash share the same pick."""
        if await self._reject_if_main_chat(target):
            return
        choices = self._parse_unique_choices(options)
        if not choices:
            self._reset_cooldown(target)
            await send_temp_message(
                target,
                CHOOSE_ERROR_EMPTY,
                delay=COMMAND_USAGE_HINT_DELAY,
            )
            return
        if len(choices) == 1:
            self._reset_cooldown(target)
            await send_temp_message(
                target,
                CHOOSE_ERROR_SINGLE,
                delay=COMMAND_USAGE_HINT_DELAY,
            )
            return

        chosen = choice(choices)
        answer = await self._build_choose_answer(user, chosen)
        await send_deleting_message(
            target,
            f'🎲 {answer}',
            delay=FUN_RESULT_DELETE_AFTER,
            reply=True,
        )

    @commands.command(name='choose', aliases=command_aliases('choose', 'chs', 'выбрать', 'выбор', exclude='choose'))
    @commands.cooldown(1, COMMAND_COOLDOWN, commands.BucketType.user)
    async def choose_command(self, ctx, *, options: str):
        """Runs that pick for the author, because members ask the bot to pick from a comma-separated list."""
        if await self._reject_if_main_chat(ctx):
            return
        if not options or not options.strip():
            self._reset_cooldown(ctx)
            await send_temp_message(
                ctx,
                CHOOSE_ERROR_EMPTY,
                delay=COMMAND_USAGE_HINT_DELAY,
            )
            return
        await self._execute_choose(ctx, ctx.author, options)

    async def _choose_slash(self, interaction: discord.Interaction, варианты: str):
        """Runs that pick for the slash user, because choose is also a slash command."""
        if await self._reject_if_main_chat(interaction):
            return
        if not варианты or not варианты.strip():
            await send_temp_message(
                interaction,
                CHOOSE_ERROR_EMPTY,
                delay=COMMAND_USAGE_HINT_DELAY,
            )
            return
        await self._execute_choose(interaction, interaction.user, варианты)


class RollCoreMixin:
    def _parse_dice_sides(self, dice_input: str | None) -> tuple[int | None, bool]:
        """Returns the side count when it is a standard die, and whether the member used Cyrillic, because a roll is written as d20 or the Cyrillic letters for the same die."""
        raw = (dice_input or '').strip().lower().replace(' ', '')
        for candidate in folded_variants(raw) or [raw]:
            use_cyrillic = candidate.startswith('к') or candidate.startswith('д')
            normalized = candidate.replace('к', 'd').replace('д', 'd')
            if not normalized.startswith('d'):
                continue
            sides_text = normalized[1:]
            if not sides_text.isdigit():
                continue
            sides = int(sides_text)
            if sides not in self._standard_dnd_dice:
                continue
            return sides, use_cyrillic
        use_cyrillic = raw.startswith('к') or raw.startswith('д')
        return None, use_cyrillic

    @staticmethod
    def _format_dice_label(sides: int, use_cyrillic: bool) -> str:
        """Returns d20 or the Cyrillic form for that side count, because the result repeats the die the member typed."""
        prefix = 'к' if use_cyrillic else 'd'
        return f'{prefix}{sides}'

    def _build_roll_result_text(
        self,
        user_mention: str,
        dice_label: str,
        sides: int,
        result: int,
        appeal_gender: str,
    ) -> str:
        """Returns the result sentence for this roll and the saved form of address, because a natural 20 and a natural 1 use their own sentences."""
        context = {
            'user': user_mention,
            'dice': dice_label,
            'result': result,
        }
        if sides == 20 and result == 20:
            variants = ROLL_CRIT_SUCCESS_VARIANTS.get(
                appeal_gender,
                ROLL_CRIT_SUCCESS_VARIANTS[APPEAL_GENDER_UNKNOWN],
            )
            return choice(variants).format(**context)
        if sides == 20 and result == 1:
            variants = ROLL_CRIT_FAIL_VARIANTS.get(
                appeal_gender,
                ROLL_CRIT_FAIL_VARIANTS[APPEAL_GENDER_UNKNOWN],
            )
            return choice(variants).format(**context)
        return ROLL_RESULT.format(**context)

    async def _send_roll_result(self, target, result_text: str):
        """Sends the result on the interaction or as a reply, because a roll reply is a normal message, not a disappearing hint."""
        if isinstance(target, discord.Interaction):
            if target.response.is_done():
                await target.followup.send(result_text)
            else:
                await target.response.send_message(result_text)
            return
        await target.reply(result_text)

    async def _execute_roll(self, target, user: discord.abc.User, dice_input: str):
        """Parses the die, rolls it, and sends the result, because prefix and slash share the same die roll."""
        if await self._reject_if_main_chat(target):
            return
        sides, use_cyrillic = self._parse_dice_sides(dice_input)
        if not sides:
            self._reset_cooldown(target)
            await send_temp_message(
                target,
                ROLL_ERROR_INVALID_DICE,
                delay=COMMAND_USAGE_HINT_DELAY,
            )
            return

        result = randint(1, sides)
        appeal_gender = await self._get_appeal_gender(user.id)
        dice_label = self._format_dice_label(sides, use_cyrillic)
        result_text = self._build_roll_result_text(
            user.mention,
            dice_label,
            sides,
            result,
            appeal_gender,
        )
        await self._send_roll_result(target, result_text)


class RollCommandsMixin(RollCoreMixin):
    @commands.command(name='roll', aliases=command_aliases('roll', 'r', 'rll', 'кинь', exclude='roll'))
    @commands.cooldown(1, COMMAND_COOLDOWN, commands.BucketType.user)
    async def roll_command(self, ctx, *, dice: str = None):
        """Refuses a missing die and otherwise rolls for the author, because members roll a die with the prefix command."""
        if await self._reject_if_main_chat(ctx):
            return
        if not dice or not dice.strip():
            self._reset_cooldown(ctx)
            await send_temp_message(
                ctx,
                ROLL_ERROR_NO_DICE,
                delay=COMMAND_USAGE_HINT_DELAY,
            )
            return
        await self._execute_roll(ctx, ctx.author, dice)

    async def _roll_slash(self, interaction: discord.Interaction, кубик: str):
        """Refuses a missing die and otherwise rolls for the slash user, because roll is also a slash command."""
        if await self._reject_if_main_chat(interaction):
            return
        if not кубик or not кубик.strip():
            await send_temp_message(
                interaction,
                ROLL_ERROR_NO_DICE,
                delay=COMMAND_USAGE_HINT_DELAY,
            )
            return
        await self._execute_roll(interaction, interaction.user, кубик)


class CasualMixin(BallMixin, ChooseMixin, RollCommandsMixin, MemeMixin, CasualCommonMixin):
    """Ball, choose, roll and meme commands."""
