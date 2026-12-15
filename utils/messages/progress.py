# Holds those sentences, plus the one status picture's color and lines, because level-up, rank, and status lines are wording, so they stay out of the xp and image code.

# What to do: replace every "" with your own sentence.
# Why it is empty: this copy ships without the author's wording, so you write yours.
# Why the bot still runs: a blank sentence is skipped, so that reply stays quiet.
# A list of "" is random variants. Copy a line to add one. Delete a line to remove one.
# Keep {curly} names exactly. The bot fills them. A renamed placeholder comes out blank.

# Reply when danger level-up is used outside a server.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELUP_GUILD_ONLY = ""

# Reply when danger level-up is used outside the level channel.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELUP_WRONG_CHANNEL = ""

# Confirm button on the danger level-up prompt. A blank label hides the button.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELUP_BUTTON_CONFIRM = ""

# Cancel button on the danger level-up prompt.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELUP_BUTTON_CANCEL = ""

# Title of the confirm popup.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELUP_MODAL_TITLE = ""

# Label on the confirm input.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELUP_MODAL_LABEL = ""

# Grey example inside the confirm input.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELUP_MODAL_PLACEHOLDER = ""

# The math question label.
# Keep {a} and {b}. The bot picks two numbers so a person confirms the click.
LEVELUP_MODAL_MATH_LABEL = '{a} × {b} ='

# Reply when someone else presses the level-up button.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELUP_ERROR_OWNER = ""

# Reply when the level-up prompt timed out.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELUP_ERROR_EXPIRED = ""

# Reply when the person cancelled level-up.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELUP_ERROR_CANCELLED = ""

# Reply when the math answer is wrong.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELUP_ERROR_MATH = ""

# Reply when the person cannot afford the next danger level.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELUP_ERROR_POOR = (
    ""
    ""
)

# Reply when saving the new danger level fails.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELUP_ERROR_FAILED = ""

# The confirm message before coins are spent.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# Keep every {curly} name. They are the cost, the current tier, and the next tier.
LEVELUP_CONFIRM_PROMPT = (
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
)

# Message after a danger level-up succeeds.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELUP_SUCCESS = (
    ""
    ""
    ""
    ""
)

# One reward item line.
# Keep {emoji} and {name}.
LEVELUP_REWARD_ITEM = '{emoji} **{name}**'

# Line used when the level-up granted no items.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELUP_REWARDS_EMPTY = ""

# Button that opens the danger level-up flow.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELUP_BUTTON_RAISE = ""

# Mail sent when someone can afford the next danger level.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# Posted in the level channel. Keep the {curly} names for the cost and the tier.
LEVELUP_READY_MAIL = (
    ""
    ""
    ""
)

# Seconds before the success message deletes itself.
# This is a number, not a sentence.
LEVELUP_SUCCESS_DELETE_AFTER = 30

# Reply when the profile card is requested outside a server.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_GUILD_ONLY = ""

# Reply when the profile card is requested in the wrong channel.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_WRONG_CHANNEL = ""

# Profile card title. Keep {user}. It becomes the member mention.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_TITLE = '{user}'

# How the message count is drawn. Keep {total}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_MESSAGES = '**{total}**'

# Level line when a danger tier exists. Keep {level} and {danger_roman}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_LEVEL = '**{level}** · **{danger_roman}**'

# Level line when there is no danger tier. Keep {level}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_LEVEL_PLAIN = '**{level}**'

# Total xp line. Keep {xp}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_TOTAL_XP = '**{xp}**'

# Join date. Keep {timestamp}. Discord renders it as a date.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_JOINED = '<t:{timestamp}:D>'

# Time on the server. Keep {duration}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_ON_SERVER = '**{duration}**'

# Voice and text ratio line.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_RATIO = ""

# Favorite word line. Keep {word} and {count}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_FAVORITE_WORD = '**{word}** ({count})'

# Favorite word when the person has no counted words yet.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_FAVORITE_WORD_FALLBACK = ""

# Join line when the join date is missing.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_JOINED_UNKNOWN = ""

# Gender line. Keep {gender}. The words come from utils/profile_settings.py.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_GENDER = '**{gender}**'

# Field name above the message count.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_FIELD_MESSAGES = ""

# Field name above the level.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_FIELD_LEVEL = ""

# Field name above total xp.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_FIELD_TOTAL_XP = ""

# Field name above the join date, one per profile gender.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# Keys must stay male, female, and unknown.
STATS_FIELD_JOINED = {
    'male': "",
    'female': "",
    'unknown': "",
}

# Field name above time on the server.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_FIELD_ON_SERVER = ""

# Field name above the voice and text ratio.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_FIELD_RATIO = ""

# Field name above the favorite word.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_FIELD_FAVORITE_WORD = ""

# Field name above the gender.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_FIELD_GENDER = ""

# Field name above duel wins.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_FIELD_DUEL_WINS = ""

# Duel win count. Keep {wins}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_DUEL_WINS = '**{wins}**'

# Field name above boss duel wins.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_FIELD_DUEL_BOSS_WINS = ""

# Boss win count. Keep {wins}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_DUEL_BOSS_WINS = '**{wins}**'

# Field name above times this person was fought.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_FIELD_DUEL_DEFENSES = ""

# Defense count. Keep {count}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_DUEL_DEFENSES = '**{count}**'

# Field name above the coin balance.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_FIELD_COINS = ""

# Coin balance. Keep {coins}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_COINS = '**{coins}**'

# Coin line when item value is included too.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_COINS_WITH_ITEMS = ""

# Field name above the best item.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_FIELD_TOP_ITEM = ""

# Best item line. Keep any {curly} names.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_TOP_ITEM = ""

# Best item line when the inventory is empty.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_TOP_ITEM_EMPTY = ""

# Field name above duel item bonuses.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_FIELD_DUEL_BONUSES = ""

# Duel bonus numbers. Keep the {curly} names.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_DUEL_BONUSES = (
    '**+{self_bonus}/-{opponent_penalty}** · '
    '🚫**{nullify_charges}**'
)

# How those bonuses change coin earnings. Keep the {curly} names.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_DUEL_BONUSES_EARN = (
    '**+{self_bonus}/-{opponent_penalty}** · '
    '🚫**{nullify_charges}** · '
    '📈**+{earn_percent}%**'
)

# Field name above the cost of the next danger level.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_FIELD_DANGER_NEXT = ""

# Next danger cost. Keep {left} and {cost_k}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATS_EMBED_DANGER_NEXT = '🪙 **{left}** ({cost_k})'

# Reply when !status is used outside a server.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATUS_GUILD_ONLY = ""

# Title of the status card.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATUS_EMBED_TITLE = ""

# Field name above coins earned while idle.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATUS_FIELD_EARNED = ""

# Field name above the idle loss line.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATUS_FIELD_MONSTERS = ""

# Field name above coins from duels.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATUS_FIELD_PVP = ""

# Field name above the rival name.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATUS_FIELD_RIVAL = ""

# Idle coins earned. Keep {amount}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATUS_EMBED_COINS = '**{amount}** 🪙'

# Idle coins lost. Keep {amount}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATUS_EMBED_LOSS = '**{amount}** 🦴'

# Duel coins on the status card. Keep {amount}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATUS_EMBED_PVP = '**{amount}** ⚔️'

# Rival name line. Keep {name}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATUS_EMBED_RIVAL = '{name}'

# Rival line when there is no rival yet.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATUS_EMBED_RIVAL_NONE = ""

# Small line at the bottom of the status card.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
STATUS_FOOTER = ""

# Color of the status card for each picture.
# Keys must match the filenames in assets/status. Values are colors written as 0xRRGGBB.
STATUS_LOCATION_COLORS = {
    'jungle.png': 0x2F5C3A,
}

# Captions for each status picture.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# The key is the filename. The bot picks one caption at random. Copy a line to add a caption.
STATUS_LOCATION_LINES = {
    'jungle.png': (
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
    ),
}
