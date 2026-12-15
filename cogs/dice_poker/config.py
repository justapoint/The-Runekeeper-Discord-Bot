# Holds those numbers and the empty sentences you fill in, because poker bets, names, and button labels are balance and wording, so they stay out of the game loop.

# What to do: replace every "" with your own sentence.
# Why it is empty: this copy ships without the author's wording, so you write yours.
# Why the bot still runs: a blank sentence is skipped, so that reply stays quiet.
# A list of "" is random variants. Copy a line to add one. Delete a line to remove one.
# Keep {curly} names exactly. The bot fills them. A renamed placeholder comes out blank.

# How many dice a poker hand rolls. 5 is a standard hand.
DICE_COUNT = 5

# Faces on each die. 6 is a normal die.
DICE_SIDES = 6

# Smallest poker bet, in coins.
MIN_BET = 1

# Largest poker bet, in coins.
MAX_BET = 5000

# On a win the player receives bet times this number. 2 returns the stake plus the same amount again.
PAYOUT_MULTIPLIER = 2

# Seconds before an untouched poker hand expires.
VIEW_TIMEOUT_SECONDS = 60

# Seconds before the same person can start another poker hand.
COOLDOWN_SECONDS = 20

# English slash and prefix name for poker. Change it only if you also want people to type a new word.
COMMAND_NAME = 'poker'

# Second slash name. It can be any word you want people to type. Discord slash names have their own character rules.
SLASH_NAME_RU = 'покер'

# Names of the dice-poker opponent.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# The bot picks one non-empty name per hand. Copy a line to add a name.
OPPONENT_NAMES = (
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
    "",
    "",
    "",
    "",
    "",
)
