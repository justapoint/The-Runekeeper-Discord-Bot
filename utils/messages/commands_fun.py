# Holds those sentences. Fill the quotes. A blank sentence is skipped, because replies for ball, dice, memes, and duels are wording, so they stay out of the game math.

# What to do: replace every "" with your own sentence.
# Why it is empty: this copy ships without the author's wording, so you write yours.
# Why the bot still runs: a blank sentence is skipped, so that reply stays quiet.
# A list of "" is random variants. Copy a line to add one. Delete a line to remove one.
# Keep {curly} names exactly. The bot fills them. A renamed placeholder comes out blank.

from utils.economy_gates import DUELIST_ROLE_REQUIRED

# Yes answers for !ball.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# The bot picks one line at random. male, female, and unknown follow the gender saved on the profile.
BALL_ANSWER_YES_VARIANTS = {
    'male': [
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
    ],
    'female': [
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
    ],
    'unknown': [
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
    ],
}

# No answers for !ball.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# Same gender keys as the yes list. The bot picks one line at random.
BALL_ANSWER_NO_VARIANTS = {
    'male': [
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
    ],
    'female': [
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
    ],
    'unknown': [
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
    ],
}

# Reply when !ball is used with no question.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
BALL_ERROR_NO_QUESTION = ""

# Reply when a fun command is used outside the channel where it is allowed.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
FUN_MAIN_CHAT_FORBIDDEN = ""

# Reply when !choose is given no options.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CHOOSE_ERROR_EMPTY = ""

# Reply when !choose is given only one option. The command needs at least two.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CHOOSE_ERROR_SINGLE = ""

# Lines wrapped around the option !choose picked.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# One line is chosen at random for the profile gender. The picked option is inserted by the command.
CHOOSE_RESULT_VARIANTS = {
    'male': [
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
    ],
    'female': [
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
    ],
    'unknown': [
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
    ],
}

# Shown when someone duels without the duelist role.
# This points at the shared duelist sentence. Change that shared sentence, not this name.
DUEL_ERROR_NO_ROLE = DUELIST_ROLE_REQUIRED

# Reply when !duel is used in DMs. Duels need a server.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
DUEL_ERROR_GUILD_ONLY = ""

# Reply when no fair opponent is online in the server.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
DUEL_ERROR_TAVERN_NO_OPPONENT = (
    ""
)

# Grey hint inside the opponent dropdown.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
DUEL_SELECT_PLACEHOLDER = ""

# Extra line when the duel roll is a critical success.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
DUEL_CRIT_SUCCESS = ""

# Extra line when the duel roll is a critical fail.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
DUEL_CRIT_FAIL = ""

# The score row of a duel.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# Keep {c_pct}, {challenger}, {c_score}, {o_score}, {opponent}, {opponent_bonuses}, and {o_pct}. Put your words around them.
DUEL_SCORE_LINE = (
    '{c_pct}% {challenger} {c_score} ⚔️ {o_score} {opponent}{opponent_bonuses} {o_pct}%'
)

# Line that says the fight was against another member.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
DUEL_OUTCOME_PVP = ""

# Line shown while the duel result is still being decided.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
DUEL_OUTCOME_PENDING = ""

# Label of the rematch button.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
DUEL_REMATCH_BUTTON = ""

# Reply when someone else presses a rematch button.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
DUEL_REMATCH_NOT_YOURS = ""

# Reply when the rematch opponent has left.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
DUEL_REMATCH_OPPONENT_GONE = ""

# Reply when !meme has no template name.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MEME_ERROR_NO_NAME = (
    ""
    ""
)

# Reply when the meme name is not one of the templates.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MEME_ERROR_UNKNOWN = ""

# Reply when the meme picture is missing or cannot be drawn.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MEME_ERROR_RENDER = ""

# Lines for a natural max roll, such as 20 on a d20.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# One line is chosen at random for the profile gender.
ROLL_CRIT_SUCCESS_VARIANTS = {
    'male': [
        "",
        "",
        "",
        "",
        "",
    ],
    'female': [
        "",
        "",
        "",
        "",
        "",
    ],
    'unknown': [
        "",
        "",
        "",
        "",
        "",
    ],
}

# Lines for a natural 1.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# One line is chosen at random for the profile gender.
ROLL_CRIT_FAIL_VARIANTS = {
    'male': [
        "",
        "",
        "",
        "",
        "",
    ],
    'female': [
        "",
        "",
        "",
        "",
        "",
    ],
    'unknown': [
        "",
        "",
        "",
        "",
        "",
    ],
}

# Reply when !roll has no dice expression.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLL_ERROR_NO_DICE = ""

# Reply when the dice expression cannot be read.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLL_ERROR_INVALID_DICE = ""

# The normal dice result sentence.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# Keep any {curly} names already in the line. They are the roll numbers.
ROLL_RESULT = ""
