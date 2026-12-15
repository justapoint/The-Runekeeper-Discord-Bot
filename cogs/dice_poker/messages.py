# Formats the hand lines and sends the result messages, because poker replies are a lot of text, so the game loop stays readable with that text kept here.

# What to do: replace every "" with your own sentence.
# Why it is empty: this copy ships without the author's wording, so you write yours.
# Why the bot still runs: a blank sentence is skipped, so that reply stays quiet.
# A list of "" is random variants. Copy a line to add one. Delete a line to remove one.
# Keep {curly} names exactly. The bot fills them. A renamed placeholder comes out blank.

from __future__ import annotations

import discord

from utils.settings import POKER_RESULT_DELETE_AFTER

from .logic import format_dice, hand_rank

# Names of poker hands, from the weakest key 0 to the strongest key 8.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# Keep the keys 0 through 8. The number is the hand rank the code computes. The quotes are the name you show.
HAND_NAMES = {
    0: "",
    1: "",
    2: "",
    3: "",
    4: "",
    5: "",
    6: "",
    7: "",
    8: "",
}

# Poker reply when the command is outside the economy channels.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ERROR_WRONG_CHANNEL = ""

# Poker reply when it is used outside a server.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ERROR_GUILD_ONLY = ""

# Poker reply when the bet is outside the min and max in cogs/dice_poker/config.py.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ERROR_INVALID_BET = (
    ""
    ""
)

# Poker reply when the player cannot afford the bet.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ERROR_NOT_ENOUGH = ""

# Poker reply when the bet cannot be charged.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ERROR_SPEND = ""

# Poker reply when this player already has a hand open.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ERROR_ALREADY_PLAYING = ""

# Poker reply when someone else presses the hand buttons.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ERROR_NOT_OWNER = ""

# Poker reply when the hand is already finished.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ERROR_ALREADY_RESOLVED = ""

# Poker reply when the reroll choice cannot be read.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ERROR_INVALID_REROLL = (
    ""
    ""
)

# Poker reply when the payout cannot be saved.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ERROR_PAYOUT = ""

# Button label to reroll every die.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
BUTTON_REROLL_ALL = ""

# Button label to reroll only some dice.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
BUTTON_REROLL_SOME = ""

# Button label to keep the dice and finish.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
BUTTON_KEEP = ""

# Title of the reroll popup.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MODAL_TITLE = ""

# Label on the reroll input.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MODAL_LABEL = ""

# Grey example inside the reroll input.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MODAL_PLACEHOLDER = ""

# Opening hand message when a bet was placed. Keep {player}, {player_dice}, and {player_hand}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GAME_START = (
    ""
    '{player}: {player_dice} - **{player_hand}** '
    ""
    ""
    ""
)

# Opening hand message for a free hand. Keep the same {curly} names.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GAME_START_FREE = (
    ""
    '{player}: {player_dice} - **{player_hand}** '
    ""
    ""
    ""
    ""
)

# Result when the player wins a paid hand.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GAME_RESULT_WIN = (
    '{player}: {player_dice} - **{player_hand}** '
    ""
    ""
)

# Result when the player wins a free hand.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GAME_RESULT_WIN_FREE = (
    '{player}: {player_dice} - **{player_hand}** '
    ""
    ""
)

# Result when the player loses a paid hand.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GAME_RESULT_LOSS = (
    '{player}: {player_dice} - **{player_hand}** '
    ""
    ""
)

# Result when the player loses a free hand.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GAME_RESULT_LOSS_FREE = (
    '{player}: {player_dice} - **{player_hand}** '
    ""
    ""
)

# Result when the hand times out. Keep {outcome}. It is one of the TIMEOUT_OUTCOME lines.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GAME_TIMEOUT_NOTE = (
    '{player}: {player_dice} - **{player_hand}** '
    ""
    ""
    '{outcome}'
)

# Outcome word when a timed-out paid hand still wins.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
TIMEOUT_OUTCOME_WIN = ""

# Outcome word when a timed-out free hand still wins.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
TIMEOUT_OUTCOME_WIN_FREE = ""

# Outcome word when a timed-out paid hand loses.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
TIMEOUT_OUTCOME_LOSS = ""

# Outcome word when a timed-out free hand loses.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
TIMEOUT_OUTCOME_LOSS_FREE = ""


def _hand_line(
    player_dice: list[int],
    bot_dice: list[int],
    opponent: str,
    player: str,
) -> dict[str, str]:
    """Returns that dictionary for the result template, because win and loss sentences share the same names, dice, and hand titles."""
    return {
        'player': player,
        'player_dice': format_dice(player_dice),
        'bot_dice': format_dice(bot_dice),
        'player_hand': HAND_NAMES[hand_rank(player_dice)],
        'bot_hand': HAND_NAMES[hand_rank(bot_dice)],
        'opponent': opponent,
    }


async def _delete_message_silent(message: discord.Message | None) -> None:
    """Deletes the message and stays quiet when Discord refuses, because the stake message should leave when the result is posted."""
    if message is None:
        return
    try:
        await message.delete()
    except (discord.Forbidden, discord.HTTPException, discord.NotFound):
        pass


async def _send_deleting_result(
    channel: discord.abc.Messageable,
    text: str,
) -> None:
    """Sends the text and lets Discord delete it after the result delay, because the result stays only for a short time."""
    try:
        await channel.send(
            text,
            delete_after=POKER_RESULT_DELETE_AFTER,
            allowed_mentions=discord.AllowedMentions(everyone=False, users=True, roles=False),
        )
    except Exception:
        pass
